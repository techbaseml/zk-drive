"""Build both ZK DRIVE macOS packages from verified prior releases, preserving signed nested frameworks."""
from hashlib import sha256
from pathlib import Path
from struct import unpack
from subprocess import run
from tempfile import TemporaryDirectory
import argparse
import json
import plistlib
import shutil
from macverify import verify_app

BASE=Path(__file__).resolve().parent
SIGNER_NAME='apple-codesign-0.29.0-x86_64-unknown-linux-musl'
SIGNER_SHA='dbe85cedd8ee4217b64e9a0e4c2aef92ab8bcaaa41f20bde99781ff02e600002'
MAC_SOURCE={
    'arm64':('apple-silicon-arm64','2ae1efc1e818b00d8b4f1c8a5c67c820ba4827110ff6c7474ec0dc4f3d6d773d'),
    'x64':('intel-x64','d7ecdddc668d193564e85b30950e07a937c7550ade6b73a13a629405e588fbcb')
}
ASARS={'app.asar':'89689cc56ba2d0fda568f20bd53b4783f648926bad8759fe03b2c485cc71e3d2',
       'game.asar':'a285c77934e6438409398ce3cfac12d961eda42f9a109364cc8eecde86991b07'}
OLD='62.0.19'
NEW='62.0.20'


def sha(path):
    with path.open('rb') as f:
        h=sha256()
        for block in iter(lambda:f.read(1<<20),b''):
            h.update(block)
        return h.hexdigest()


def integrity(path,expected_version):
    with path.open('rb') as f:
        m,size,buf,hdr_size=unpack('<4I',f.read(16))
        assert m==4 and size==buf+4 and 0<=buf-hdr_size-4<=3
        header=f.read(hdr_size)
        data=json.loads(header)
        if path.name=='app.asar':
            pkg=data['files']['package.json']
            f.seek(8+size+int(pkg['offset']))
            package=f.read(pkg['size'])
            assert json.loads(package)['version']==expected_version
            assert sha256(package).hexdigest()==pkg['integrity']['hash']
    return {'algorithm':'SHA256','hash':sha256(header).hexdigest()}


def build(arch,assets,destination,signer,trial):
    suffix,digest=MAC_SOURCE[arch]
    src=BASE/f'ZK-DRIVE-{OLD}-macOS-{suffix}.zip'
    assert sha(src)==digest, src
    with TemporaryDirectory(dir=BASE) as tmp:
        tmp=Path(tmp)
        app=tmp/'ZK DRIVE.app'
        run(['unzip','-q',src],cwd=tmp,check=True)
        contents=app/'Contents'
        info=contents/'Info.plist'
        metadata=plistlib.loads(info.read_bytes())
        for k in ('CFBundleVersion','CFBundleShortVersionString'):
            assert metadata[k]==OLD
            metadata[k]=NEW
        metadata['ElectronAsarIntegrity']={}
        for name,source_digest in ASARS.items():
            dest=contents/'Resources'/name
            assert sha(dest)==source_digest
            shutil.copyfile(assets/name,dest)
            metadata['ElectronAsarIntegrity']['Resources/'+name]=integrity(dest,OLD if trial else NEW)
        info.write_bytes(plistlib.dumps(metadata,sort_keys=False))
        run([signer,'sign','--shallow',app],cwd=tmp,check=True)
        filename=('TRIAL-' if trial else '')+src.name.replace(OLD,NEW)
        result=tmp/filename
        shutil.copyfile(src,result)
        changed=[contents/'MacOS/Electron',info,contents/'_CodeSignature/CodeResources',
                 *(contents/'Resources'/a for a in ASARS)]
        run(['zip','-q','-X','-y',result,*(f.relative_to(tmp) for f in changed)],cwd=tmp,check=True)
        final=tmp/'unpacked'
        run(['unzip','-q',result,'-d',final],check=True)
        final_app=final/app.name
        verify_app(final_app,arch)
        assert (final_app/'Contents/Info.plist').read_bytes()==info.read_bytes()
        for name in ASARS:
            assert sha(final_app/'Contents/Resources'/name)==sha(assets/name)
        print(filename,sha(result),flush=True)
        shutil.move(result,destination/filename)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('assets',type=Path,help='directory with app.asar and game.asar')
    parser.add_argument('destination',type=Path)
    parser.add_argument('--trial',action='store_true',help='verify signing using the old ASARs in a TRIAL zip')
    args=parser.parse_args()
    args.destination.mkdir(exist_ok=True,parents=True)
    archive=BASE/(SIGNER_NAME+'.tar.gz')
    assert sha(archive)==SIGNER_SHA
    with TemporaryDirectory(dir=BASE) as sign_dir:
        run(['tar','-xzf',archive],cwd=sign_dir,check=True)
        signer=Path(sign_dir)/SIGNER_NAME/'rcodesign'
        for arch in MAC_SOURCE:
            build(arch,args.assets,args.destination,signer,args.trial)
