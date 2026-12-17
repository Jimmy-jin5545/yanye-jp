import os, sys, zipfile, time
sys.stdout.reconfigure(encoding='utf-8')

PROJ = os.path.dirname(os.path.abspath(__file__))
base = os.path.join(PROJ, 'build', 'base.apk')
dex = os.path.join(PROJ, 'build', 'dex', 'classes.dex')
assets = os.path.join(PROJ, 'assets')
out = os.path.join(PROJ, 'build', 'unsigned.apk')

t0 = time.time()
with zipfile.ZipFile(base) as zin, zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as zout:
    for it in zin.infolist():
        if it.filename == 'classes.dex':
            continue
        zout.writestr(it, zin.read(it))

    zout.write(os.path.join(assets, 'index.html'), 'assets/index.html',
               compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)

    datadir = os.path.join(assets, 'data')
    if os.path.isdir(datadir):
        for nm in sorted(os.listdir(datadir)):
            if nm.endswith('.js'):
                zout.write(os.path.join(datadir, nm), 'assets/data/' + nm,
                           compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)

    vdir = os.path.join(assets, 'v')
    names = sorted(os.listdir(vdir))
    n = 0
    for nm in names:
        if not nm.lower().endswith('.mp3'):
            continue
        zout.write(os.path.join(vdir, nm), 'assets/v/' + nm,
                   compress_type=zipfile.ZIP_DEFLATED, compresslevel=1)
        n += 1
        if n % 4000 == 0:
            print(f'  {n} mp3  {time.time()-t0:.0f}s', flush=True)

    zout.write(dex, 'classes.dex', compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)

print(f'mp3 {n}  total {time.time()-t0:.0f}s  size {os.path.getsize(out)/1048576:.1f} MB')
