from pathlib import Path
import os, platform, subprocess, zipfile, tarfile, tempfile, shutil, struct, plistlib

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'out'
OUT.mkdir(exist_ok=True)
GAME = 'https://zkdrivegame.sanjaykrishnacvra.chatgpt.site/game'
system = platform.system()
arch = {'AMD64':'amd64','x86_64':'amd64','arm64':'arm64','aarch64':'arm64'}[platform.machine()]
label = {'amd64':'x64','arm64':'arm64'}[arch]
README = '''ZK DRIVE | Meridian Life — v53 online launcher
Open the included launcher to launch the live website in your default browser.
An up-to-date WebGL-capable browser, GPU driver and internet are necessary.
Browser fallback: ''' + GAME + '''
This is not an offline native game. Cloud saves are available after sign-in.
No game assets or native browser engine are included.
Linux: xdg-open and a desktop browser required.
macOS: the app is not notarized; use the website if macOS blocks it. Do not disable security.
'''
def run(*args, **kw):
    return subprocess.run(args, check=True, **kw)
def build(target, processor, path, windows=False):
    env = dict(os.environ, GOOS=target, GOARCH=processor, CGO_ENABLED='0')
    flags = '-s -w -H windowsgui' if windows else '-s -w'
    run('go','build','-trimpath','-buildvcs=false','-ldflags',flags,'-o',str(path),'.',env=env)
    b=path.read_bytes()
    assert GAME.encode() in b
def verify_zip(path):
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        assert all(not x.startswith('/') and '..' not in x.split('/') for x in z.namelist())
with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp)
    if system == 'Windows':
        exe = work / 'ZK-DRIVE-Windows-x64.exe'
        build('windows','amd64',exe,True)
        b=exe.read_bytes(); off=struct.unpack_from('<I',b,60)[0]
        assert b[:2]==b'MZ' and b[off:off+4]==b'PE\0\0' and struct.unpack_from('<H',b,off+4)[0]==0x8664
        assert struct.unpack_from('<H',b,off+24+68)[0]==2
        for version in ['10','11']:
            path=OUT / f'ZK-DRIVE-v53-Windows-{version}-x64.zip'
            with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
                z.write(exe,exe.name)
                z.write(ROOT/'Windows-Readme.txt','Readme.txt')
                for license in (ROOT/'licenses').glob('*.txt'): z.write(license,'Third-party/'+license.name)
            verify_zip(path)
    elif system == 'Linux':
        for processor in ['amd64','arm64']:
            label={'amd64':'x64','arm64':'arm64'}[processor]
            pkg=work / processor; pkg.mkdir()
            binary=pkg / 'zk-drive'
            build('linux',processor,binary)
            b=binary.read_bytes()
            assert b[:4]==b'\x7fELF' and struct.unpack_from('<H',b,18)[0]=={'amd64':62,'arm64':183}[processor]
            if processor==arch:
                assert subprocess.check_output([str(binary),'--check'],text=True).strip()==GAME
                fake=pkg/'test-path'; fake.mkdir()
                stub=fake/'xdg-open'; stub.write_text('#!/bin/sh\nprintf "%s" "$1"\n'); stub.chmod(0o755)
                assert subprocess.check_output([str(binary)],text=True,env=dict(os.environ,PATH=str(fake))).strip()==GAME
            (pkg/'README.txt').write_text(README)
            shutil.copyfile(ROOT/'licenses/Go-BSD.txt',pkg/'Go-BSD.txt')
            path=OUT/f'ZK-DRIVE-v53-Linux-{label}.tar.gz'
            with tarfile.open(path,'w:gz') as t:
                for name in ['zk-drive','README.txt','Go-BSD.txt']: t.add(pkg/name,arcname=name)
            with tarfile.open(path) as t: assert t.getmember('zk-drive').mode & 0o111
            deb=work/f'deb-{processor}'
            (deb/'DEBIAN').mkdir(parents=True)
            (deb/'DEBIAN/control').write_text(f'Package: zk-drive\nVersion: 53.0\nSection: games\nPriority: optional\nArchitecture: {processor}\nMaintainer: TechBaseML\nDepends: xdg-utils\nDescription: ZK DRIVE Meridian Life online browser launcher\n')
            (deb/'usr/bin').mkdir(parents=True)
            shutil.copy2(binary,deb/'usr/bin/zk-drive')
            (deb/'usr/share/applications').mkdir(parents=True)
            (deb/'usr/share/applications/zk-drive.desktop').write_text('[Desktop Entry]\nName=ZK DRIVE\nComment=Meridian Life online\nExec=zk-drive\nIcon=zk-drive\nTerminal=false\nType=Application\nCategories=Game;\n')
            (deb/'usr/share/icons/hicolor/scalable/apps').mkdir(parents=True)
            shutil.copyfile(ROOT.parent/'art/icon.svg',deb/'usr/share/icons/hicolor/scalable/apps/zk-drive.svg')
            (deb/'usr/share/doc/zk-drive').mkdir(parents=True)
            shutil.copyfile(ROOT/'licenses/Go-BSD.txt',deb/'usr/share/doc/zk-drive/copyright')
            path=OUT/f'ZK-DRIVE-v53-Ubuntu-{label}.deb'
            run('dpkg-deb','--root-owner-group','--build',str(deb),str(path))
            assert subprocess.check_output(['dpkg-deb','-f',str(path),'Architecture'],text=True).strip()==processor
    elif system == 'Darwin':
        app=work/'ZK DRIVE.app'
        macos=app/'Contents/MacOS'; macos.mkdir(parents=True)
        binary=macos/'zk-drive'
        build('darwin',arch,binary)
        with (app/'Contents/Info.plist').open('wb') as f:
            plistlib.dump({'CFBundleExecutable':'zk-drive','CFBundleIdentifier':'com.techbaseml.zkdrive','CFBundleName':'ZK DRIVE','CFBundlePackageType':'APPL','CFBundleShortVersionString':'53.0','CFBundleVersion':'53','LSApplicationCategoryType':'public.app-category.games','LSMinimumSystemVersion':'13.0'},f)
        assert subprocess.check_output([str(binary),'--check'],text=True).strip()==GAME
        (work/'README.txt').write_text(README)
        shutil.copyfile(ROOT/'licenses/Go-BSD.txt',work/'Go-BSD.txt')
        run('codesign','--force','--sign','-',str(app))
        run('codesign','--verify','--strict',str(app))
        path=OUT/f'ZK-DRIVE-v53-macOS-{label}.zip'
        run('ditto','-c','-k','--sequesterRsrc','--keepParent',str(app),str(path))
        with zipfile.ZipFile(path,'a',zipfile.ZIP_DEFLATED) as z:
            z.write(work/'README.txt','README.txt'); z.write(work/'Go-BSD.txt','Go-BSD.txt')
        verify_zip(path)
    else:
        raise SystemExit(f'Unsupported build system: {system}')
print('Verified package files:', [x.name for x in OUT.iterdir()])
