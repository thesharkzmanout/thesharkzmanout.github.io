"""Keep the new base's package records and apply the original live-layer delta."""
from pathlib import Path
import sys

def parse(path):
    result = {}
    for block in Path(path).read_text().strip().split('\n\n'):
        fields = dict(line.split(': ',1) for line in block.splitlines() if ': ' in line and not line.startswith(' '))
        if 'Package' in fields:
            result[(fields['Package'], fields.get('Architecture','all'))] = block
    return result
base = parse(sys.argv[1])
live = parse(sys.argv[2])
added = set()
removed = set()
for line in Path(sys.argv[3]).read_text().splitlines():
    if line.startswith('+') and not line.startswith('+++'): added.add(line[1:].split('\t')[0])
    if line.startswith('-') and not line.startswith('---'): removed.add(line[1:].split('\t')[0])
for key in list(base):
    name, arch = key
    if name in removed or name+':'+arch in removed: del base[key]
for key, block in live.items():
    name, arch = key
    if (name in added or name+':'+arch in added) and key not in base: base[key] = block
Path(sys.argv[4]).write_text('\n\n'.join(base[key] for key in sorted(base))+'\n')
