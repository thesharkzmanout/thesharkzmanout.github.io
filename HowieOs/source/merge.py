"""Merge the remix overlay into the small live layer, preserving upstream tar metadata."""
import sys
import tarfile
from pathlib import Path

root = Path(sys.argv[1])
files = {p.relative_to(root).as_posix(): p for p in root.rglob('*') if p.is_file()}
with tarfile.open(fileobj=sys.stdin.buffer, mode='r|') as src, tarfile.open(fileobj=sys.stdout.buffer,mode='w|',format=tarfile.PAX_FORMAT) as dst:
    for member in src:
        if member.name.removeprefix('./') not in files:
            dst.addfile(member, src.extractfile(member) if member.isfile() else None)
    for name, path in sorted(files.items()):
        info = dst.gettarinfo(str(path), arcname=name)
        info.uid = info.gid = 0
        info.uname = info.gname = 'root'
        with path.open('rb') as data:
            dst.addfile(info,data)
