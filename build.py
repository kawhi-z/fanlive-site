#!/usr/bin/env python3
"""把 fanlive-ios/docs/legal/*.md 渲染成静态页面。用法：python3 build.py <legal 目录>"""
import html, re, sys
from pathlib import Path
SRC, OUT = Path(sys.argv[1]), Path(__file__).parent
def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'(?<![\w/@.])((?:apple\.com|revenuecat\.com)/[\w\-/.]*[\w/])', r'<a href="https://\1">\1</a>', t)
    return re.sub(r'([\w.]+@[\w.]+\.\w+)', r'<a href="mailto:\1">\1</a>', t)
def render(md):
    out, i, lines = [], 0, md.split('\n')
    while i < len(lines):
        l = lines[i]
        if l.startswith('# '): out.append(f'<h1>{inline(l[2:])}</h1>')
        elif l.startswith('## '): out.append(f'<h2>{inline(l[3:])}</h2>')
        elif l.startswith('_') and l.endswith('_'): out.append(f'<p class="date">{inline(l[1:-1])}</p>')
        elif l.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].startswith('|'): rows.append([c.strip() for c in lines[i].strip('|').split('|')]); i += 1
            head, body = rows[0], rows[2:]
            out.append('<div class="table"><table><thead><tr>' + ''.join(f'<th scope="col">{inline(c)}</th>' for c in head) + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join((f'<th scope="row">{inline(c)}</th>' if n == 0 else f'<td>{inline(c)}</td>') for n, c in enumerate(r)) + '</tr>' for r in body) + '</tbody></table></div>'); continue
        elif l.startswith('- '):
            items = []
            while i < len(lines) and lines[i].startswith('- '): items.append(f'<li>{inline(lines[i][2:])}</li>'); i += 1
            out.append('<ul>' + ''.join(items) + '</ul>'); continue
        elif l.strip(): out.append(f'<p>{inline(l)}</p>')
        i += 1
    return '\n'.join(out)
PAGE = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="icon" href="/assets/icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/icon-180.png">
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
<header class="bar"><a class="brand" href="/"><img src="/assets/icon.svg" alt="" width="32" height="32">FanLive</a>
<nav aria-label="Main"><a href="/support">Support</a><a href="/privacy">Privacy</a><a href="/terms">Terms</a></nav></header>
<main class="{cls}">
{body}
</main>
<footer><p>FanLive is a simulation. Every viewer and crew member is an AI character.</p><p><a href="mailto:zkawhi@163.com">zkawhi@163.com</a></p></footer>
</body>
</html>
'''
def page(name, title, desc, body, cls='doc'): (OUT / f'{name}.html').write_text(PAGE.format(title=title, desc=desc, body=body, cls=cls))
page('privacy', 'FanLive privacy policy', 'What FanLive uses, why, who receives it and how long it is kept.', render((SRC / 'privacy.md').read_text()))
page('terms', 'FanLive terms of use', 'The terms for using FanLive.', render((SRC / 'terms.md').read_text()))
page('support', 'FanLive support', 'Help with FanLive: AI replies, subscriptions, coins, privacy and safety.', (OUT / 'src/support.html').read_text())
page('index', 'FanLive: practice going live with your AI crew', 'Pick a crew of AI characters, choose a topic and practice live streaming. They remember you and give you a note after every stream.', (OUT / 'src/index.html').read_text(), 'home')
page('404', 'Page not found · FanLive', 'Page not found.', '<h1>Page not found</h1><p>The page you wanted isn’t here. <a href="/">Go to the FanLive home page</a>.</p>')
