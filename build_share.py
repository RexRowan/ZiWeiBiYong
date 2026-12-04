#!/usr/bin/env python3
"""為《紫微辟雍》每個題目生成分享預覽頁，並給 index.html 加上預設的分享標籤。

用法（在放 index.html 的資料夾裡）：
    python3 build_share.py https://你的網站網址
例：
    python3 build_share.py https://rexrowan.github.io/ZiWeiBiYong
    python3 build_share.py https://你的站點.netlify.app

產出：
    share/<題目id>.html   每篇一個小頁面，帶標題與簡介，打開後自動跳到 index.html#<id>
    index.html            <head> 裡加入（或更新）預設的 og:title / og:description / og:image

預覽圖：同資料夾的 og.png（玄鳥，1200×630），請和 index.html 放在同一層一起提交。

分享時請貼：<網址>/share/<題目id>.html
標題取目錄裡的題名；簡介取該題的釋名，沒有釋名就取正文開頭。
可重複執行，結果一樣。
"""
import html, json, os, re, sys

BASE = (sys.argv[1] if len(sys.argv) > 1 else '').rstrip('/')
if not BASE.startswith('http'):
    sys.exit('請給網站網址，例如：python3 build_share.py https://rexrowan.github.io/ZiWeiBiYong')

SITE = '紫微辟雍'
SITE_DESC = '以文會友，以友輔仁。文辭、小說、詩詞、論說，依文體編次。'
MARK_A, MARK_B = '<!--share:start-->', '<!--share:end-->'

src = open('index.html', encoding='utf8').read()

# 題目：L('題名', 'id')
leaves = re.findall(r"L\('((?:[^'\\]|\\.)*)',\s*'([^']+)'\)", src)
# 釋名：INFO 裡 `    id: '…',`
info = {}
for m in re.finditer(r"^\s{4}([A-Za-z0-9_]+):\s*'((?:[^'\\]|\\.)*)',?\s*$", src, re.M):
    info[m.group(1)] = m.group(2).replace("\\'", "'").replace('\\\\', '\\')
# 正文
st = src.index('var ENTRIES = ') + len('var ENTRIES = ')
entries, _ = json.JSONDecoder().raw_decode(src, st)

def first_text(id_):
    for e in entries.get(id_, []):
        rows = e.get('paras') or e.get('lines') or []
        for r in rows:
            r = re.sub(r'^(\*\*|>>|~~|@@|//|--|::|##|#A)', '', r).strip()
            if len(r) >= 8:
                return r
    return ''

def clip(t, n=90):
    t = ' '.join(t.split())
    return t if len(t) <= n else t[:n - 1] + '…'

def meta(title, desc, url):
    t, d, u = (html.escape(x, quote=True) for x in (title, desc, url))
    return (f'<meta property="og:type" content="article">\n'
            f'<meta property="og:site_name" content="{SITE}">\n'
            f'<meta property="og:title" content="{t}">\n'
            f'<meta property="og:description" content="{d}">\n'
            f'<meta property="og:url" content="{u}">\n'
            f'<meta name="description" content="{d}">\n'
            f'<meta property="og:image" content="{html.escape(BASE)}/og.png">\n'
            f'<meta property="og:image:width" content="1200">\n'
            f'<meta property="og:image:height" content="630">\n'
            f'<meta name="twitter:card" content="summary_large_image">\n'
            f'<meta name="twitter:image" content="{html.escape(BASE)}/og.png">\n'
            f'<meta name="twitter:title" content="{t}">\n'
            f'<meta name="twitter:description" content="{d}">\n')

os.makedirs('share', exist_ok=True)
n = 0
for title, id_ in leaves:
    title = title.replace("\\'", "'")
    desc = clip(info.get(id_) or first_text(id_) or SITE_DESC)
    full_title = f'{title} · {SITE}'
    target = f'{BASE}/index.html#{id_}'
    page = ('<!doctype html>\n<html lang="zh-Hant"><head><meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
            f'<title>{html.escape(full_title)}</title>\n'
            + meta(full_title, desc, f'{BASE}/share/{id_}.html') +
            f'<meta http-equiv="refresh" content="0;url={html.escape(target, quote=True)}">\n'
            f'<script>location.replace({json.dumps(target)});</script>\n'
            '</head><body style="background:#111;color:#E5D3B3;font-family:serif;text-align:center;padding:3rem 1rem">\n'
            f'<p><a style="color:#E5D3B3" href="{html.escape(target, quote=True)}">{html.escape(title)}</a></p>\n'
            '</body></html>\n')
    open(f'share/{id_}.html', 'w', encoding='utf8').write(page)
    n += 1

# index.html：預設標籤
block = MARK_A + '\n' + meta(SITE, SITE_DESC, BASE + '/') + MARK_B
if MARK_A in src:
    src = re.sub(re.escape(MARK_A) + r'.*?' + re.escape(MARK_B), lambda m: block, src, flags=re.S)
else:
    assert '</head>' in src, 'index.html 裡找不到 </head>'
    src = src.replace('</head>', block + '</head>', 1)
open('index.html', 'w', encoding='utf8').write(src)
print(f'已生成 {n} 個分享頁（share/），並更新 index.html 的預設分享標籤。')
