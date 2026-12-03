"""Assemble the full h-thao.com public_html: homepage, bao-gia, global-city-ct2 and the new /rung-hong/."""
import os, re, shutil, subprocess
from PIL import Image
SRC = '/home/claude/up2'            # unzipped h-thao.com-public_html.zip
RH = '/home/claude/dist/rung-hong'  # built Rừng Hồng page
OUT = '/home/claude/site2/public_html'
MIN = '/tmp/minb/node_modules/.bin/html-minifier-terser'
shutil.rmtree('/home/claude/site2', ignore_errors=True)
os.makedirs(OUT)
keep_assets = {'baoGia-CCDGJe9n.css', 'baoGia-CLNQ_Sqt.js', 'favicon-DGwM535-.svg', 'rung-hong-eco-retreat-Cz0YWkik.jpg'}
for name in os.listdir(SRC):
    s, d = f'{SRC}/{name}', f'{OUT}/{name}'
    if name in ('rung-hong.html', 'assets-rung-hong', '.DS_Store', 'rung-hong-eco-retreat.jpg'):
        continue
    if name == 'assets':
        os.makedirs(d)
        for f in os.listdir(s):
            if f in keep_assets:
                shutil.copy(f'{s}/{f}', f'{d}/{f}')
        continue
    (shutil.copytree if os.path.isdir(s) else shutil.copy)(s, d)
shutil.copytree(RH, f'{OUT}/rung-hong')

# old address keeps working: /rung-hong.html -> /rung-hong/
open(f'{OUT}/rung-hong.html', 'w').write('''<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Rừng Hồng Eco Retreat · Huỳnh Thảo</title>
<link rel="canonical" href="https://h-thao.com/rung-hong/">
<meta http-equiv="refresh" content="0; url=/rung-hong/">
<script>location.replace('/rung-hong/'+location.hash)</script></head>
<body><a href="/rung-hong/">Mở trang Rừng Hồng Eco Retreat</a></body></html>''')

# homepage links point at the new page
home = open(f'{OUT}/index.html').read()
home = home.replace('href="rung-hong.html"', 'href="rung-hong/"')
open(f'{OUT}/index.html', 'w').write(home)

# photos: recompress JPEGs in place (same names, so no markup changes), cap 1800 px
saved = 0
for root, _, files in os.walk(OUT):
    if '/rung-hong' in root:
        continue
    for f in files:
        if not f.lower().endswith(('.jpg', '.jpeg')):
            continue
        p = f'{root}/{f}'; b = os.path.getsize(p)
        im = Image.open(p); im = im.convert('RGB')
        if im.width > 1800:
            im = im.resize((1800, round(1800 * im.height / im.width)), Image.LANCZOS)
        tmp = p + '.tmp.jpg'
        im.save(tmp, 'JPEG', quality=78, optimize=True, progressive=True)
        if os.path.getsize(tmp) < b * .95:
            os.replace(tmp, p); saved += b - os.path.getsize(p)
        else:
            os.remove(tmp)
print(f'jpeg saved {saved/1e6:.1f} MB')

# minify the two hand-written pages
opts = ['--collapse-whitespace', '--conservative-collapse', '--remove-comments', '--minify-css', 'true', '--minify-js', 'true']
for page in ('index.html', 'global-city-ct2/index.html'):
    p = f'{OUT}/{page}'; b = os.path.getsize(p)
    subprocess.run([MIN, *opts, '-o', p, p], check=True)
    print(page, b, '->', os.path.getsize(p))

open(f'{OUT}/.htaccess', 'w').write('''# Vibe Deploy - SPA Routing Rules
Options -MultiViews
RewriteEngine On
DirectoryIndex index.html

<IfModule mod_deflate.c>
  AddOutputFilterByType DEFLATE text/html text/css text/javascript application/javascript application/json image/svg+xml
</IfModule>

<FilesMatch "\\.(js|css|png|jpg|jpeg|gif|ico|svg|webp|woff|woff2|ttf|eot)$">
    Header set Cache-Control "public, max-age=2592000"
</FilesMatch>
<FilesMatch "\\.html$">
    Header set Cache-Control "no-cache"
</FilesMatch>

RewriteCond %{REQUEST_FILENAME} -f [OR]
RewriteCond %{REQUEST_FILENAME} -d
RewriteRule ^ - [L]

RewriteRule ^ index.html [L]

Header always set X-Content-Type-Options "nosniff"
Header always set X-Frame-Options "SAMEORIGIN"
Header always set Referrer-Policy "strict-origin-when-cross-origin"
''')
