"""Does every font in a finished package come with its licence text?   python3 licences.py PACKAGE ...   (zip, tar.gz, apk or folder)"""
import os, sys, tarfile, zipfile
NEED = {'latolatin-regular.ttf': 'LatoLatin-OFL-1.1.txt', 'latolatin-bold.ttf': 'LatoLatin-OFL-1.1.txt', 'notosanssymbols2-regular.ttf': 'Noto-OFL-1.1.txt',
        'openmoji-black-glyf.ttf': 'CC-BY-SA-4.0.txt', 'gunmanpixel.ttf': 'LICENSE.txt'}
ALWAYS = ['FONTS.md', 'ProggyClean-MIT.txt', 'LICENSE-imgui.txt', 'LICENSE-tinyfiledialogs.txt', 'LICENSE-SDL2.txt', 'CREDITS.md']

def missing(names):
    names = [n.replace('\\', '/') for n in names]
    have = {n.rsplit('/', 1)[-1] for n in names if '/licenses/' in '/' + n}
    fonts = [n.rsplit('/', 1)[-1] for n in names if n.lower().endswith(('.ttf', '.otf'))]
    bad = [f'{f}: ' + (NEED[f.lower()] if f.lower() in NEED else 'licence not known, add it to licenses/fonts') for f in fonts if NEED.get(f.lower()) not in have]
    return bad + [x for x in ALWAYS if x not in have] + ([] if fonts else ['no fonts found: is this a package?'])

def names(p):
    if os.path.isdir(p): return [os.path.relpath(os.path.join(r, f), p) for r, _, fs in os.walk(p) for f in fs]
    if zipfile.is_zipfile(p): return zipfile.ZipFile(p).namelist()
    return tarfile.open(p).getnames()

if __name__ == '__main__':
    bad = 0
    for p in sys.argv[1:]:
        m = missing(names(p)); bad += bool(m); print(os.path.basename(p), 'ok' if not m else 'MISSING ' + '; '.join(m))
    sys.exit(bool(bad))
