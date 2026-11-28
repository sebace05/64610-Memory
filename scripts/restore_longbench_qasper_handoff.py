"""Verify and restore the selected Qasper evidence without overwriting files."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import zipfile

MANIFEST = 'handoff/longbench-qasper-transfer-manifest.json'
BASELINE = 'artifacts/longbench-qasper-memory-a10-v1/attempt-20261125T172648Z'
ARCHIVE = 'handoff/longbench-qasper-20261127-evidence.zip'


def digest(content):
    return hashlib.sha256(content).hexdigest()


def target_path(root, name):
    path=PurePosixPath(name)
    if not name or path.is_absolute() or '..' in path.parts or '\\' in name:
        raise ValueError('unsafe archive path: '+name)
    target=root.joinpath(*path.parts)
    if not target.resolve().is_relative_to(root.resolve()) or target.is_symlink():
        raise ValueError('unsafe destination: '+name)
    return target


def verified_entries(bundle, inventory, root):
    names=bundle.namelist()
    if len(names)!=len(set(names)) or set(names)!=set(inventory):
        raise ValueError('archive inventory differs')
    for name,identity in inventory.items():
        target=target_path(root,name)
        content=bundle.read(name)
        if digest(content)!=identity['sha256'] or len(content)!=identity['bytes']:
            raise ValueError('archive bytes differ: '+name)
        if target.exists() and (not target.is_file() or digest(target.read_bytes())!=identity['sha256']):
            raise ValueError('existing content conflicts: '+str(target))


def write_entries(bundle, inventory, root):
    count=0
    for name in inventory:
        target=target_path(root,name)
        if target.exists():continue
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open('xb') as stream:stream.write(bundle.read(name))
        count+=1
    return count


def restore(archive,root,*,verify_only=False,with_raw=False):
    archive,root=Path(archive),Path(root)
    expected=Path(str(archive)+'.sha256').read_text().split()[0]
    if len(expected)!=64 or digest(archive.read_bytes())!=expected:
        raise ValueError('handoff archive checksum differs')
    with zipfile.ZipFile(archive) as outer:
        names=outer.namelist()
        if len(names)!=len(set(names)) or MANIFEST not in names:
            raise ValueError('transfer manifest missing or duplicate members')
        manifest=json.loads(outer.read(MANIFEST))
        inventory=manifest['files']
        if set(names)!=set(inventory)|{MANIFEST}:
            raise ValueError('transfer inventory differs')
        if any(not name.startswith('artifacts/') for name in inventory):
            raise ValueError('only artifact restoration is allowed')
        # Validate every selected file and every conflict before writing anything.
        payload={name:identity for name,identity in inventory.items()}
        manifest_identity=dict(sha256=digest(outer.read(MANIFEST)),bytes=len(outer.read(MANIFEST)))
        verified_entries(outer,{**payload,MANIFEST:manifest_identity},root)
        raw_name=BASELINE+'/final-evidence-v1.zip'
        raw_inventory=None
        if with_raw:
            import io
            with zipfile.ZipFile(io.BytesIO(outer.read(raw_name))) as raw:
                raw_manifest='final-collection-v1/inventory.json'
                raw_inventory=json.loads(raw.read(raw_manifest))
                raw_inventory[raw_manifest]=dict(sha256=digest(raw.read(raw_manifest)),bytes=len(raw.read(raw_manifest)))
                raw_root=root/BASELINE/'final-evidence-v1'
                verified_entries(raw,raw_inventory,raw_root)
        if verify_only:return dict(verified=True,files=len(inventory),raw_files=len(raw_inventory or {}),written=0)
        written=write_entries(outer,payload,root)
        if with_raw:
            with zipfile.ZipFile(root/raw_name) as raw:
                written+=write_entries(raw,raw_inventory,root/BASELINE/'final-evidence-v1')
        return dict(verified=True,files=len(inventory),raw_files=len(raw_inventory or {}),written=written)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive',type=Path)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    parser.add_argument('--verify-only',action='store_true')
    parser.add_argument('--with-raw',action='store_true')
    args=parser.parse_args()
    archive=args.archive if args.archive is not None else args.root/ARCHIVE
    print(json.dumps(restore(archive,args.root,verify_only=args.verify_only,with_raw=args.with_raw)))


if __name__=='__main__':main()
