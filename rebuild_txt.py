# -*- coding: utf-8 -*-
"""从 works/chuxueji/p*.html 重建 txt/chuxueji.txt（2026-12-14 修正版）。
修正：div.text 边界用深度计数截取，排除其后 class="note" 段落。"""
import re, html, glob

PAGES = sorted(glob.glob('works/chuxueji/p*.html'),
               key=lambda f: (int(re.search(r'p(\d+)', f).group(1)),
                              re.search(r'p\d+([a-z]?)\.html', f).group(1)))

def extract_text_div(h):
    i = h.find('<div class="text">')
    assert i >= 0
    j = i + len('<div class="text">')
    depth = 1
    while depth:
        m = re.search(r'<div\b|</div>', h[j:])
        if not m:
            raise RuntimeError('unbalanced div')
        j += m.end()
        depth += 1 if m.group(0).startswith('<div') else -1
    return h[i + len('<div class="text">'):j - len('</div>')]

def para_text(p_html):
    t = re.sub(r'<[^>]+>', '', p_html)
    t = html.unescape(t)
    t = t.replace('\u3000', ' ')
    return t.strip()

def page_paras(path):
    h = open(path, encoding='utf-8').read()
    seg = extract_text_div(h)
    h1 = re.search(r'<h1>(.*?)</h1>', h).group(1).replace('\u3000', ' ')
    paras = [para_text(m) for m in re.findall(r'<p[^>]*>(.*?)</p>', seg, re.S)]
    return h1, [p for p in paras if p]

EQ = '=' * 72
lines = ['《初學集》', '作者：錢謙益',
         '來源：jyummy.github.io 定稿頁面（線上直改母本，2026-12-14 自頁面重生成）',
         '整理日期：2026-12-14', '', '']
lines += [EQ, '目錄', EQ, '']
titles = []
for p in PAGES:
    h1, _ = page_paras(p)
    titles.append(h1)
    lines.append('- ' + h1)
lines.append('')
for p in PAGES:
    h1, paras = page_paras(p)
    lines += [EQ, h1, EQ]
    lines += paras
    lines.append('')
out = '\n'.join(lines).rstrip('\n') + '\n'
open('txt/chuxueji.txt', 'w', encoding='utf-8').write(out)
print('pages:', len(PAGES), 'toc lines:', len(titles), 'bytes:', len(out.encode()))
