"""Build a deploy-ready, speed-optimised copy of the Rừng Hồng page.

usage: python3 build.py <out_dir>
- copies only the images the pages reference
- recompresses photos (max 1600 px wide, WebP q74) and converts the
  floor-plan drawings in img/v from JPG to WebP
- minifies index.html and sa-ban.html (inline CSS + JS) and i18n.js
"""
import os, re, shutil, subprocess, sys
from PIL import Image

SRC = '/home/claude/merge'
OUT = sys.argv[1]
MIN = '/tmp/minb/node_modules/.bin/html-minifier-terser'
TERSER = '/tmp/minb/node_modules/.bin/terser'

shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT + '/img/v')
os.makedirs(OUT + '/js')

idx = open(f'{SRC}/index.html').read()
sab = open(f'{SRC}/sa-ban.html').read()
both = idx + sab

# drawings: jpg -> webp, and point sa-ban at the new names
sab = re.sub(r'(v/[\w.-]+?)\.jpg', r'\1.webp', sab)
for f in sorted(os.listdir(f'{SRC}/img/v')):
    if not f.endswith('.jpg'):
        continue
    im = Image.open(f'{SRC}/img/v/{f}').convert('RGB')
    im.save(f'{OUT}/img/v/{f[:-4]}.webp', 'WEBP', quality=80, method=6)

# photos: only the ones referenced, capped at 1600 px
before = after = 0
for f in sorted(os.listdir(f'{SRC}/img')):
    if not f.endswith('.webp') or f[:-5] not in both:
        continue
    src, dst = f'{SRC}/img/{f}', f'{OUT}/img/{f}'
    before += os.path.getsize(src)
    im = Image.open(src)
    if im.width > 1600:
        im = im.resize((1600, round(1600 * im.height / im.width)), Image.LANCZOS)
    im.save(dst, 'WEBP', quality=74, method=6)
    if os.path.getsize(dst) >= os.path.getsize(src):
        shutil.copy(src, dst)
    after += os.path.getsize(dst)
print(f'photos {before/1e6:.1f} MB -> {after/1e6:.1f} MB')

for f in os.listdir(f'{SRC}/js'):
    shutil.copy(f'{SRC}/js/{f}', f'{OUT}/js/{f}')

import hashlib
ver = hashlib.md5(open(f'{SRC}/i18n.js','rb').read()).hexdigest()[:8]
idx = idx.replace('src="i18n.js"', f'src="i18n.js?v={ver}"')
sab = sab.replace('src="i18n.js"', f'src="i18n.js?v={ver}"')
open('/tmp/_idx.html', 'w').write(idx)
open('/tmp/_sab.html', 'w').write(sab)
opts = ['--collapse-whitespace', '--conservative-collapse', '--remove-comments',
        '--minify-css', 'true', '--minify-js', '{"compress":{"passes":1},"mangle":true}',
        '--decode-entities', '--remove-redundant-attributes']
for a, b in (('/tmp/_idx.html', 'index.html'), ('/tmp/_sab.html', 'sa-ban.html')):
    subprocess.run([MIN, *opts, '-o', f'{OUT}/{b}', a], check=True)
subprocess.run([TERSER, f'{SRC}/i18n.js', '-c', '-m', '-o', f'{OUT}/i18n.js'], check=True)
for f in ('index.html', 'sa-ban.html', 'i18n.js'):
    print(f, os.path.getsize(f'{SRC}/{f}'), '->', os.path.getsize(f'{OUT}/{f}'))
