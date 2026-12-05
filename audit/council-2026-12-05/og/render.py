import sys, io, urllib.parse
from playwright.sync_api import sync_playwright
from PIL import Image
T='file:///home/claude/council/og/template.html'
JOBS=[
 ('fa','ویدیوهایی که دیده می‌شوند، [[چت‌باتی که فارسی می‌فهمد.]]','/home/claude/romo7-site/assets/og-fa.png'),
 ('en','Short clips that get watched. [[Persian AI that works.]]','/home/claude/romo7-site/assets/og-en.png'),
]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg=b.new_page(viewport={'width':1200,'height':630})
    for lang,h1,out in JOBS:
        pg.goto(T+'?'+urllib.parse.urlencode({'lang':lang,'h1':h1,'small':'romo7.tech'}))
        pg.evaluate('document.fonts.ready')
        pg.wait_for_timeout(300)
        print(lang, pg.evaluate("[...document.fonts].filter(f=>f.status=='loaded').map(f=>f.family).join(',')"))
        im=Image.open(io.BytesIO(pg.screenshot())).convert('RGB')
        im.quantize(colors=64,method=Image.MEDIANCUT,dither=Image.Dither.NONE).save(out,optimize=True)
        im.resize((400,210),Image.LANCZOS).save(f'/home/claude/council/og/thumb-{lang}.png')
    b.close()
