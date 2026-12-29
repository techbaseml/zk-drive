"""Build ZK DRIVE Windows Setup from the checked v62.0.19 installer payload."""
import hashlib, json, os, struct, subprocess, sys, shutil, tempfile, zlib
from pathlib import Path
base = Path(__file__).resolve().parent
old, ver = '62.0.19','62.0.20'
exe = 'ZK-DRIVE-{}-win-x64-Setup.exe'
asar = Path(os.environ.get('ASAR_BIN',base.parent/'meridian/node_modules/.bin/asar'))
sevenzip = base/'tools/usr/lib/7zip/7z'
makensis = base/'tools/usr/bin/makensis'
def run(*args, **kwargs):
    subprocess.run(args, check=True, **kwargs)
def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()
def manifest(folder):
    return {p.relative_to(folder):sha(p) for p in folder.rglob('*') if p.is_file()}
def read_header(path):
    b=path.read_bytes()
    assert struct.unpack('<I',b[-4:])[0]==zlib.crc32(memoryview(b)[512:-4])
    start=b.find(b'NullsoftInst')-8
    assert len(b)-start==struct.unpack_from('<I',b,start+24)[0]
    return zlib.decompress(b[start+32:],-15)
def normalized_header(installer):
    # NSIS 3.11 Unicode, verified v62.0.19 layout. Ignore payload references,
    # section size, file timestamps and the two intended version substitutions.
    data=bytearray(read_header(installer))
    assert len(data)==27166
    sections,ns,entries,count=struct.unpack_from('<4I',data,12)
    assert (sections,ns,entries,count)==(684,1,2756,540)
    struct.pack_into('<I',data,sections+20,0)
    for pos in range(entries,entries+count*28,28):
        opcode=struct.unpack_from('<I',data,pos)[0]
        if opcode==20:  # File offset, timestamp
            struct.pack_into('<III',data,pos+12,0,0,0)
        if opcode==62:  # WriteUninstaller offset
            struct.pack_into('<I',data,pos+8,0)
    return data.replace(ver.encode('utf-16le'),old.encode('utf-16le'))
def build(game):
    original=base/exe.format(old)
    assert sha(original)=='e98f3cac48c793266ecbab26f7b37bc4d2c3efb73d3e7b4a6840a587295431fe'
    assert game.is_file()
    assert sha(game)!='a285c77934e6438409398ce3cfac12d961eda42f9a109364cc8eecde86991b07', 'Refusing to release unchanged game data'
    assert asar.is_file(), 'Set ASAR_BIN to the @electron/asar v3.4.1 command'

    with tempfile.TemporaryDirectory(dir=base) as td:
        tmp=Path(td)
        payload=tmp/'payload'
        app=tmp/'app'
        run(sevenzip, 'x','-y','-o'+str(payload), original)
        orig=manifest(payload)
        shutil.move(payload/'$PLUGINSDIR', tmp/'plugins')
        assert sha(payload/'resources/game.asar')=='a285c77934e6438409398ce3cfac12d961eda42f9a109364cc8eecde86991b07'
        assert sha(payload/'resources/app.asar')=='6125985d2e1844fd3937bd34c3841139f02bd716b8a748530ad3d415580089ee'
        shutil.copyfile(game,payload/'resources/game.asar')
        run(asar,'extract',payload/'resources/app.asar',app)
        pkg=app/'package.json'
        assert json.loads(pkg.read_text())['version']==old
        pkg.write_text(pkg.read_text().replace(old,ver))
        run(asar,'pack',app,payload/'resources/app.asar')
        (payload/'install-version.txt').write_text(ver+'\n')
        shutil.copyfile(base/'setup.nsi',tmp/'setup.nsi')
        with (tmp/'uninstall-files.nsh').open('w') as ns:
            for p in sorted(manifest(payload)):
                assert all(c.isalnum() or c in ' ._-/ ' for c in str(p))
                ns.write('  Delete "$INSTDIR\\'+'\\'.join(p.parts)+'"\n')
        run(makensis,'-V3','-DVERSION='+ver,'setup.nsi',cwd=tmp,env={**os.environ,'NSISDIR':str(base/'tools/usr/share/nsis')})
        new=tmp/exe.format(ver)
        assert ver.encode('utf-16le') in read_header(new)
        assert old.encode('utf-16le') not in read_header(new)
        assert normalized_header(new)==normalized_header(original), 'Installer logic changed'
        print('Verified installer instructions and UI strings')
        out=tmp/'output'
        run(sevenzip, 'x','-y','-o'+str(out),new)
        current=manifest(out)
        assert orig.keys()==current.keys(),set(orig)^set(current)
        assert all(current[p]==h for p,h in manifest(payload).items())
        changed={str(p) for p in orig if orig[p]!=current[p]}
        assert changed=={'resources/app.asar','resources/game.asar','install-version.txt'}, changed
        run(asar,'extract',out/'resources/app.asar',tmp/'check-app')
        assert manifest(app)==manifest(tmp/'check-app')
        print('Verified',len(current),'files including',len(manifest(app)),'app files. Changed:', changed)
        print('App:',sha(out/'resources/app.asar'),'game:',sha(out/'resources/game.asar'))
        print('Setup:',sha(new),new.name)
        shutil.copyfile(out/'resources/app.asar',base/'new-app.asar')
        new.replace(base/new.name)
if __name__ == '__main__':
    build(Path(sys.argv[1]).resolve())
