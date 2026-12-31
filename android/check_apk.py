"""What is in a finished app: entry points, signature, 16 KB pages, no pieces of the ROM, no personal paths.   python3 check_apk.py ROM APK ..."""
import sys,zipfile,subprocess,os,re,glob
rom=open(sys.argv[1],'rb').read(); T=os.environ['ANDROID_HOME']; BT=sorted(glob.glob(T+'/build-tools/*'))[-1]; NM=glob.glob(T+'/ndk/27.*/toolchains/llvm/prebuilt/*/bin/')[0]; bad=0
step=4096; seen={rom[i:i+32] for i in range(0,len(rom)-32,step) if len(set(rom[i:i+32]))>12}
for a in sys.argv[2:]:
    z=zipfile.ZipFile(a); hits=[]; paths=set()
    for n in z.namelist():
        d=z.read(n); paths|={(n,m.decode()) for m in re.findall(rb'(?:/home/|/mnt/[a-z]/|C:\\\\Users)[\w./-]{0,40}',d)}
        hits+=[n for s in seen if s in d]
        if n.endswith('libmain.so'): open('/tmp/libmain_chk.so','wb').write(d)
    sy=subprocess.run([NM+'llvm-nm','-D','--defined-only','/tmp/libmain_chk.so'],capture_output=True,text=True).stdout; need=['SDL_main','JNI_OnLoad','Java_org_libsdl_app_SDLActivity_nativeRunMain','Java_io_github_ucraneo83_quintet_Game_nativeState','Java_io_github_ucraneo83_quintet_Game_nativeButtons','Java_io_github_ucraneo83_quintet_Game_nativePicked']; miss=[x for x in need if not re.search(r'\b%s\b'%x,sy)]
    al={l.split()[-1] for l in subprocess.run([NM+'llvm-readelf','-lW','/tmp/libmain_chk.so'],capture_output=True,text=True).stdout.split('\n') if l.strip().startswith('LOAD')}
    lib=re.findall(r'NEEDED.*\[(.*)\]',subprocess.run([NM+'llvm-readelf','-dW','/tmp/libmain_chk.so'],capture_output=True,text=True).stdout)
    sig=subprocess.run([BT+'/apksigner','verify',a],capture_output=True,text=True).returncode; b=subprocess.run([BT+'/aapt2','dump','badging',a],capture_output=True,text=True).stdout
    m=re.search(r"targetSdkVersion:'(\d+)'",b); old=not m or int(m.group(1))<34          # phones refuse to install apps made for older systems
    ok=not old and not hits and not paths and not miss and sig==0 and al=={'0x4000'}; bad+=not ok
    print(os.path.basename(a),os.path.getsize(a),'bytes |',len(z.namelist()),'files | ROM pieces',len(hits),'| paths',sorted(paths)[:4],'| missing entries',miss,'| signature','ok' if sig==0 else 'BAD','| pages',al,'| made for an old Android' if old else '','| needs',lib,'->','ok' if ok else 'WRONG'); print('  ',' '.join(re.findall(r"^(?:package:.*?versionName='[^']*'|sdkVersion:\S+|targetSdkVersion:\S+|uses-permission: name='\S+'|native-code: \S+|application-label:\S+.*)",b,re.M)))
    print('  ',sorted({n.split('/')[0]+'/'+(n.split('/')[1] if '/' in n else '') for n in z.namelist()}))
sys.exit(bad)
