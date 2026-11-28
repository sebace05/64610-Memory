"""Transfer verification fixtures; no network or inference."""
import hashlib
import json
from pathlib import Path
import zipfile

import pytest

from scripts import restore_longbench_qasper_handoff as transfer


def bundle(tmp_path,files,*,identity_files=None):
    archive=tmp_path/'transfer.zip'
    inventory={name:dict(sha256=hashlib.sha256(content).hexdigest(),bytes=len(content))
               for name,content in (identity_files or files).items()}
    with zipfile.ZipFile(archive,'w') as z:
        for name,content in files.items():z.writestr(name,content)
        z.writestr(transfer.MANIFEST,json.dumps(dict(files=inventory)))
    Path(str(archive)+'.sha256').write_text(hashlib.sha256(archive.read_bytes()).hexdigest()+'  transfer.zip\n')
    return archive


def test_restoration_verifies_before_writing_and_preserves_existing_bytes(tmp_path):
    files={'artifacts/first.json':b'first','artifacts/second.json':b'second'}
    archive=bundle(tmp_path,files);root=tmp_path/'checkout'
    assert transfer.restore(archive,root,verify_only=True)['written']==0
    assert not root.exists()
    assert transfer.restore(archive,root)['written']==2
    assert transfer.restore(archive,root)['written']==0
    (root/'artifacts/second.json').write_bytes(b'other')
    (root/'artifacts/first.json').unlink()
    with pytest.raises(ValueError,match='conflicts'):transfer.restore(archive,root)
    assert not (root/'artifacts/first.json').exists()
    assert (root/'artifacts/second.json').read_bytes()==b'other'


@pytest.mark.parametrize('name',['../escape','/absolute','artifacts/../escape','artifacts/back\\escape','README.md'])
def test_restoration_rejects_unsafe_or_nonartifact_paths(tmp_path,name):
    archive=bundle(tmp_path,{name:b'bad'})
    with pytest.raises(ValueError):transfer.restore(archive,tmp_path/'checkout')
    assert not (tmp_path/'checkout').exists()


def test_corrupt_member_hash_refuses_all_writes(tmp_path):
    archive=bundle(tmp_path,{'artifacts/one':b'changed'},identity_files={'artifacts/one':b'original'})
    with pytest.raises(ValueError,match='bytes differ'):transfer.restore(archive,tmp_path/'checkout')
    assert not (tmp_path/'checkout').exists()


def test_raw_trace_inventory_is_verified_and_restored(tmp_path):
    raw=tmp_path/'raw.zip';name='units/w-fixture/events.jsonl';content=b'physical request\n'
    inventory={name:dict(sha256=hashlib.sha256(content).hexdigest(),bytes=len(content))}
    with zipfile.ZipFile(raw,'w') as z:
        z.writestr(name,content)
        z.writestr('final-collection-v1/inventory.json',json.dumps(inventory))
    archive=bundle(tmp_path,{transfer.BASELINE+'/final-evidence-v1.zip':raw.read_bytes()})
    root=tmp_path/'checkout'
    result=transfer.restore(archive,root,with_raw=True)
    assert result['raw_files']==2
    assert (root/transfer.BASELINE/'final-evidence-v1'/name).read_bytes()==content


def test_destination_symlink_cannot_escape_checkout(tmp_path):
    archive=bundle(tmp_path,{'artifacts/one':b'payload'});root=tmp_path/'checkout';root.mkdir()
    outside=tmp_path/'outside';outside.mkdir();(root/'artifacts').symlink_to(outside,target_is_directory=True)
    with pytest.raises(ValueError,match='unsafe destination'):transfer.restore(archive,root)
    assert not (outside/'one').exists()
