"""Package reviewable source, certificates, and actual verification logs."""
from pathlib import Path
import zipfile, hashlib

root = Path(__file__).resolve().parents[1]
dest = root.parent / 'RH_Simple_Zero_Research.zip'
temp = dest.with_suffix('.zip.partial')
excluded_suffixes = ('.olean', '.olean.private', '.olean.server', '.ir', '.ilean', '.ndjson', '.pyc')
excluded_names = {'columns.npz', 'lean_environment.json', 'trace_syscalls.log'}
with zipfile.ZipFile(temp, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
    for path in sorted(root.rglob('*')):
        if not path.is_file() or path.is_symlink():
            continue
        rel = path.relative_to(root)
        if '__pycache__' in rel.parts or path.name in excluded_names:
            continue
        if path.name.endswith(excluded_suffixes):
            continue
        if path.stem.startswith(('LiteSmoke', 'Trace', 'Monitor')):
            continue
        archive.write(path, root.name + '/' + rel.as_posix())
temp.replace(dest)
print({'path': str(dest), 'bytes': dest.stat().st_size,
       'sha256': hashlib.file_digest(dest.open('rb'), 'sha256').hexdigest()})
