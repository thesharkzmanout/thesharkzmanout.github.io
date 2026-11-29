"""Boot the image in a disposable VM and check the desktop and bundled apps."""
import http.server
import json
import os
from pathlib import Path
import re
import select
import shlex
import subprocess
import sys
import tempfile
import threading
import time

image = Path(sys.argv[1]).resolve()
work = Path(tempfile.mkdtemp(prefix='howie-smoke-'))
subprocess.run(['xorriso', '-osirrox', 'on', '-indev', str(image), '-extract',
                '/casper/vmlinuz', str(work/'vmlinuz'), '-extract', '/casper/initrd', str(work/'initrd')], check=True)
class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'HOWIE-NETWORK-OK')
server = http.server.ThreadingHTTPServer(('127.0.0.1', 35411), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
for suffix in ['in','out']:
    os.mkfifo(work/('serial.'+suffix))
serial_in = os.open(work/'serial.in', os.O_RDWR | os.O_NONBLOCK)
serial_out = os.open(work/'serial.out', os.O_RDWR | os.O_NONBLOCK)
with (work/'test-disk.img').open('wb') as disk: disk.truncate(40*1024**3)
args = ['qemu-system-x86_64', '-machine', 'q35', '-accel', 'tcg,thread=multi',
        '-cpu', 'IvyBridge,-tsc-deadline', '-smp', '2', '-m', '4096', '-vga', 'std',
        '-drive', 'file='+str(work/'test-disk.img')+',format=raw,if=virtio',
        '-display', 'none', '-nic', 'user,model=e1000,ipv6=off', '-cdrom', str(image),
        '-kernel', str(work/'vmlinuz'), '-initrd', str(work/'initrd'),
        '-append', 'boot=casper systemd.debug_shell=ttyS0 systemd.mask=serial-getty@ttyS0.service',
        '-chardev', 'pipe,id=serial,path='+str(work/'serial'), '-serial', 'chardev:serial',
        '-qmp', 'stdio', '-no-reboot']
vm = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
pending = bytearray()
transcript = bytearray()

def until(marker, timeout=600):
    deadline = time.monotonic()+timeout
    while marker not in pending:
        if vm.poll() is not None:
            raise RuntimeError('The test VM stopped.')
        if time.monotonic()>deadline:
            raise TimeoutError('Guest timed out. '+pending[-1600:].decode(errors='replace'))
        if select.select([serial_out],[],[],1)[0]:
            data=os.read(serial_out,65536)
            pending.extend(data)
            transcript.extend(data)
    offset=pending.index(marker)+len(marker)
    result=bytes(pending[:offset])
    del pending[:offset]
    return result.decode(errors='replace')

def run(command, timeout=120):
    tag='HOWIE_DONE_'+str(time.monotonic_ns())
    payload=(command+"; status=$?; printf '\\n%s:%s\\n' "+tag+" \"$status\"\n").encode()
    while payload:
        select.select([],[serial_in],[],10)
        amount=os.write(serial_in,payload[:700])
        payload=payload[amount:]
        time.sleep(.03)
    output=until((tag+':').encode(),timeout)
    code=until(b'\n',30).strip()
    if code!='0':
        raise RuntimeError('Guest command failed. '+output[-2500:]+' status='+code)
    return output

def qmp(command, **arguments):
    vm.stdin.write((json.dumps({'execute':command,'arguments':arguments})+'\n').encode())
    vm.stdin.flush()
    while True:
        item=json.loads(vm.stdout.readline())
        if 'error' in item:raise RuntimeError(item)
        if 'return' in item:return item['return']

try:
    vm.stdout.readline()
    qmp('qmp_capabilities')
    until(b'root@')
    run('stty -echo; export SYSTEMD_PAGER=cat PAGER=cat TERM=dumb')
    run('timeout 600 sh -c "until pgrep -x lxqt-panel; do sleep 3; done"', 650)
    print(run('apt-get check'))
    print(run('command -v unsquashfs; unsquashfs -version'))
    print(run('uname -m; systemctl is-active NetworkManager sddm; ip -4 -br addr'))
    print(run('curl -fsS --max-time 20 http://10.0.2.2:35411/check'))
    print(run('dpkg-query -W lmms ardour hydrogen fluid-soundfont-gm wine64 wine32:i386 steam-installer'))
    print(run('wine --version; test -f /opt/howieos/compatibilitytools.d/GE-Proton11-14-x86_64/compatibilitytool.vdf'))
    print(run("PYTHONPATH=/opt/howieos python3 -c 'from brain import HowieBrain; b=HowieBrain(); assert b.answer(\"Who is Barry?\")[\"source\"] == \"barry-the-bear\"; print(\"Howie brain OK\")'"))
    # Use the authenticated desktop environment of the normal live-session user.
    program = r'''import os,subprocess,time
from pathlib import Path
pid=int(subprocess.check_output(['pgrep','-x','lxqt-session']).split()[0])
env=dict(item.split('=',1) for item in Path('/proc/%s/environ'%pid).read_bytes().decode().split('\0') if '=' in item)
base=['runuser','-u','lubuntu','--','env']+[k+'='+env[k] for k in ['DISPLAY','XAUTHORITY','DBUS_SESSION_BUS_ADDRESS','XDG_RUNTIME_DIR'] if k in env]
processes=[]
for command in [['python3','/opt/howieos/howie.py','wiki'],['lmms']]:
    log=open('/tmp/howie-'+Path(command[0]).name+'.log','w')
    processes.append(subprocess.Popen(base+command,stdout=log,stderr=log))
time.sleep(20)
for process in processes:
    if process.poll() is not None:raise RuntimeError('A desktop application exited during startup')
print('Howie Wiki and LMMS windows running', flush=True)
installer_log=open('/tmp/howie-installer.log','w')
installer=subprocess.Popen(base+['sudo','-E','/usr/bin/calamares-launch-normal'],stdout=installer_log,stderr=installer_log)
print('Waiting for the Calamares installer', flush=True)
for attempt in range(60):
    time.sleep(2)
    if subprocess.run(['pgrep','-x','calamares'],stdout=subprocess.DEVNULL).returncode==0:break
    if installer.poll() is not None:raise RuntimeError('Installer exited: '+Path('/tmp/howie-installer.log').read_text()[-4000:])
else:raise RuntimeError('Installer failed to open: '+Path('/tmp/howie-installer.log').read_text()[-4000:])
print('Calamares installer process running', flush=True)
subprocess.run(['pkill','-x','calamares'])
'''
    import base64
    encoded=base64.b64encode(program.encode()).decode()
    print(run('python3 -u -c '+shlex.quote('import base64;exec(base64.b64decode('+repr(encoded)+'))'),360))
    print(run("free -m; pgrep -a -f 'howie.py|lmms'; test -f /usr/share/sounds/sf2/FluidR3_GM.sf2"))
    screenshot=image.with_suffix('.smoke.ppm')
    qmp('screendump', filename=str(screenshot))
    print('PASS • Live desktop, DHCP, HTTP, packages, Howie lookup, Wiki GUI and LMMS GUI')
finally:
    # Save the actual desktop even when a check fails, before terminating the VM.
    try:qmp('screendump', filename=str(image.with_suffix('.smoke.ppm')))
    except Exception as error:print('Screenshot unavailable:', error)
    image.with_suffix('.smoke.log').write_bytes(transcript)
    vm.terminate()
    try:vm.wait(timeout=15)
    except subprocess.TimeoutExpired:vm.kill()
    server.shutdown()
