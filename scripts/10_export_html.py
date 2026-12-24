#!/usr/bin/env python3
# Copyright (c) 2026 Doral (多乐) · MIT · 蔡伦.skill (CaiLun)
__author__ = "Doral"
# -*- coding: utf-8 -*-
# 蔡伦.skill (CaiLun) · 阶段10 导出离线带图 HTML 电子书 + 全课跨集搜词总览
"""阶段10（零依赖）：把课程讲义 Markdown 导出为普通人双击浏览器即可阅读的离线 HTML 电子书，
并自动生成支持「跨集搜板书/要点/原话并一键精准跳转章节」的 00_全课速通总览.html。

用法：
    python3 scripts/10_export_html.py --root <工作区> [--mode auto|lecture|qa] [--embed-images]
"""
import argparse
import base64
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import add_root, add_mode, root_of, lecture_dir, parse_dir

CSS = """
:root {
  --bg: #f4f7fa;
  --card: #ffffff;
  --ink: #102a43;
  --muted: #486581;
  --accent: #1C547A;
  --accent-dark: #123B59;
  --line: #d9e2ec;
  --soft: #eef4f8;
}
* { box-sizing: border-box; }
body {
  margin: 0; font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", sans-serif;
  background: var(--bg); color: var(--ink); line-height: 1.75;
}
.layout { display: flex; min-height: 100vh; }
.sidebar {
  width: 270px; flex-shrink: 0; background: var(--card); border-right: 1px solid var(--line);
  padding: 20px 16px; position: sticky; top: 0; height: 100vh; overflow-y: auto;
}
.sidebar h2 { font-size: 15px; margin: 0 0 12px; color: var(--accent-dark); }
.sidebar a {
  display: block; padding: 6px 8px; margin: 2px 0; border-radius: 6px;
  color: var(--muted); text-decoration: none; font-size: 13px; line-height: 1.45;
}
.sidebar a:hover { background: var(--soft); color: var(--accent-dark); }
.main { flex: 1; max-width: 900px; margin: 0 auto; padding: 28px 32px 80px; }
.topbar {
  display: flex; gap: 10px; flex-wrap: wrap; align-items: center;
  background: var(--card); border: 1px solid var(--line); border-radius: 10px;
  padding: 12px 16px; margin-bottom: 22px; position: sticky; top: 12px; z-index: 10;
  box-shadow: 0 4px 14px rgba(18,59,89,0.06);
}
.topbar input {
  flex: 1; min-width: 180px; padding: 8px 12px; border: 1px solid var(--line);
  border-radius: 8px; font-size: 14px; outline: none;
}
.topbar input:focus { border-color: var(--accent); }
.btn {
  padding: 8px 12px; border: 1px solid var(--line); border-radius: 8px;
  background: var(--soft); color: var(--accent-dark); cursor: pointer; font-size: 13px;
}
.btn:hover { background: var(--accent); color: #fff; border-color: var(--accent); }
h1 { font-size: 26px; margin: 0 0 8px; color: var(--accent-dark); }
.meta { color: var(--muted); font-size: 13px; margin-bottom: 20px; }
.tldr {
  background: linear-gradient(135deg, #eef4f8 0%, #f9fbfd 100%);
  border-left: 4px solid var(--accent); border-radius: 8px; padding: 16px 20px; margin-bottom: 26px;
}
.tldr h2 { margin-top: 0; font-size: 17px; color: var(--accent-dark); }
.sec-card {
  background: var(--card); border: 1px solid var(--line); border-radius: 12px;
  padding: 22px 24px; margin-bottom: 20px; box-shadow: 0 2px 8px rgba(16,42,67,0.04);
}
.sec-card h2 { margin-top: 0; font-size: 19px; color: var(--accent-dark); }
.sec-card h3 { font-size: 15px; color: var(--accent); margin: 16px 0 8px; }
.ts {
  display: inline-block; font-size: 12px; font-weight: 500; padding: 2px 8px;
  background: var(--soft); color: var(--accent); border-radius: 999px; margin-left: 8px;
}
.frame-img {
  width: 100%; max-height: 460px; object-fit: contain; background: #0f172a;
  border-radius: 8px; cursor: zoom-in; border: 1px solid var(--line); margin: 10px 0;
}
.board-box {
  background: #f8fafc; border: 1px dashed #bcccdc; border-radius: 8px;
  padding: 12px 16px; white-space: pre-wrap; font-size: 14px;
}
details {
  margin-top: 12px; background: #f8fafc; border: 1px solid var(--line);
  border-radius: 8px; padding: 10px 14px;
}
summary { cursor: pointer; font-weight: 600; color: var(--accent-dark); font-size: 14px; }
.speech { margin-top: 10px; font-size: 14px; color: #334e68; white-space: pre-wrap; }
.hit-box {
  background: var(--card); border: 1px solid var(--accent); border-radius: 10px;
  padding: 14px 18px; margin-bottom: 20px;
}
.hit-item {
  display: block; padding: 8px 10px; border-radius: 8px; text-decoration: none;
  color: var(--ink); border-bottom: 1px solid var(--soft);
}
.hit-item:hover { background: var(--soft); }
.hit-meta { font-size: 13px; font-weight: 600; color: var(--accent-dark); }
.hit-snip { font-size: 13px; color: var(--muted); margin-top: 2px; }
.lightbox {
  display: none; position: fixed; inset: 0; background: rgba(10, 25, 41, 0.88);
  z-index: 999; align-items: center; justify-content: center; padding: 24px; cursor: zoom-out;
}
.lightbox.open { display: flex; }
.lightbox img { max-width: 96vw; max-height: 94vh; border-radius: 8px; box-shadow: 0 12px 40px rgba(0,0,0,0.45); }
.hidden { display: none !important; }
table { width: 100%; border-collapse: collapse; background: var(--card); border-radius: 10px; overflow: hidden; }
th, td { border: 1px solid var(--line); padding: 10px 12px; text-align: left; font-size: 14px; }
th { background: var(--soft); color: var(--accent-dark); }
@media (max-width: 860px) {
  .layout { flex-direction: column; }
  .sidebar { width: 100%; height: auto; position: static; border-right: none; border-bottom: 1px solid var(--line); }
  .main { padding: 18px 16px 60px; }
}
@media print {
  .sidebar, .topbar, #globalHits { display: none !important; }
  .main { max-width: 100%; padding: 0; }
  .sec-card { break-inside: avoid; box-shadow: none; }
}
"""

JS = """
const lb = document.getElementById('lightbox');
const lbImg = document.getElementById('lightbox-img');
document.querySelectorAll('.frame-img').forEach(img => {
  img.addEventListener('click', () => { lbImg.src = img.src; lb.classList.add('open'); });
});
lb.addEventListener('click', () => lb.classList.remove('open'));
document.addEventListener('keydown', e => { if (e.key === 'Escape') lb.classList.remove('open'); });

const q = document.getElementById('searchBox');
if (q) {
  q.addEventListener('input', () => {
    const kw = q.value.trim().toLowerCase();
    document.querySelectorAll('.sec-card').forEach(card => {
      card.classList.toggle('hidden', kw && !card.innerText.toLowerCase().includes(kw));
    });
  });
}
function toggleSpeech(open) {
  document.querySelectorAll('details').forEach(d => d.open = open);
}
"""

INDEX_SEARCH_JS = """
const box = document.getElementById('globalSearch');
const hitsEl = document.getElementById('globalHits');
if (box && hitsEl && typeof COURSE_INDEX !== 'undefined') {
  box.addEventListener('input', () => {
    const kw = box.value.trim().toLowerCase();
    if (!kw) {
      hitsEl.classList.add('hidden');
      hitsEl.innerHTML = '';
      document.querySelectorAll('.sec-card').forEach(c => c.classList.remove('hidden'));
      return;
    }
    const matches = COURSE_INDEX.filter(it => it.hay.includes(kw)).slice(0, 30);
    if (!matches.length) {
      hitsEl.innerHTML = '<div class="meta" style="margin:0">未在各集章节、板书或要点中找到匹配项。</div>';
    } else {
      hitsEl.innerHTML = `<div class="meta" style="margin:0 0 8px">全课共定位到 ${matches.length} 处匹配（点击直达对应章节）：</div>` +
        matches.map(m => `<a class="hit-item" href="${m.href}"><div class="hit-meta">${m.lesson} · 第${m.sid}节 ${m.title} <span class="ts">${m.ts}</span></div><div class="hit-snip">${m.snip}</div></a>`).join('');
    }
    hitsEl.classList.remove('hidden');
    document.querySelectorAll('.sec-card').forEach(c => {
      c.classList.toggle('hidden', !c.innerText.toLowerCase().includes(kw));
    });
  });
}
"""


def img_src(md_path: Path, rel_path: str, embed: bool) -> str:
    if not embed:
        return rel_path
    full = (md_path.parent / rel_path).resolve()
    if not full.exists():
        return rel_path
    ext = full.suffix.lower().lstrip('.')
    mime = 'image/jpeg' if ext in ('jpg', 'jpeg') else f'image/{ext or "png"}'
    b64 = base64.b64encode(full.read_bytes()).decode('ascii')
    return f'data:{mime};base64,{b64}'


def md_inline_to_html(text: str) -> str:
    esc = html.escape(text)
    esc = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', esc)
    esc = re.sub(r'`([^`]+)`', r'<code>\1</code>', esc)
    return esc


def md_list_to_html(text: str) -> str:
    lines = [ln.strip() for ln in text.strip().splitlines() if ln.strip()]
    if all(ln.startswith(('- ', '* ')) for ln in lines) and lines:
        items = ''.join(f'<li>{md_inline_to_html(ln[2:])}</li>' for ln in lines)
        return f'<ul>{items}</ul>'
    return '<br>'.join(md_inline_to_html(ln) for ln in lines)


def parse_lecture_md(md_path: Path):
    raw = md_path.read_text(encoding='utf-8')
    title_m = re.search(r'^# (.+)$', raw, flags=re.M)
    title = title_m.group(1).strip() if title_m else md_path.stem

    tldr_m = re.search(r'## 一句话速览.*?\n\n(.*?)\n\n## 目录', raw, flags=re.S)
    tldr = tldr_m.group(1).strip() if tldr_m else ''

    parts = re.split(r'(?=<a id="section-\d+"></a>)', raw)
    sections = []
    for part in parts[1:]:
        sid_m = re.search(r'id="section-(\d+)"', part)
        h2_m = re.search(r'^## (\d+)\.\s+(.+?)(?:\s+`([^`]+)`)?$', part, flags=re.M)
        img_m = re.search(r'!\[([^\]]*)\]\(([^)]+)\)', part)
        board_m = re.search(r'### 板书 / PPT 原文\n\n(.*?)\n\n### 核心要点提炼', part, flags=re.S)
        sum_m = re.search(r'### 核心要点提炼\n\n(.*?)\n\n<details>', part, flags=re.S)
        sp_m = re.search(r'<summary>.*?</summary>\n\n(.*?)\n\n</details>', part, flags=re.S)
        sections.append({
            'id': sid_m.group(1) if sid_m else str(len(sections) + 1),
            'title': h2_m.group(2).strip() if h2_m else f'第 {len(sections) + 1} 节',
            'ts': h2_m.group(3).strip() if (h2_m and h2_m.group(3)) else '',
            'img': img_m.group(2).strip() if img_m else '',
            'board': board_m.group(1).strip() if board_m else '',
            'sum': sum_m.group(1).strip() if sum_m else '',
            'speech': sp_m.group(1).strip() if sp_m else '',
        })
    return title, tldr, sections


def render_lecture_html(md_path: Path, embed: bool, has_index: bool):
    title, tldr, sections = parse_lecture_md(md_path)
    nav_links = ['<a href="00_全课速通总览.html">← 返回全课总览</a>'] if has_index else []
    for s in sections:
        ts_b = f' ({s["ts"]})' if s['ts'] else ''
        nav_links.append(f'<a href="#section-{s["id"]}">{s["id"]}. {html.escape(s["title"])}{html.escape(ts_b)}</a>')

    cards = []
    for s in sections:
        ts_html = f'<span class="ts">{html.escape(s["ts"])}</span>' if s['ts'] else ''
        img_html = ''
        if s['img']:
            src = img_src(md_path, s['img'], embed)
            img_html = f'<img class="frame-img" src="{src}" alt="{html.escape(s["title"])}" title="点击放大查看黑板/PPT 原图" />'
        board_html = f'<h3>板书 / PPT 原文</h3><div class="board-box">{html.escape(s["board"])}</div>' if s['board'] else ''
        sum_html = f'<h3>核心要点提炼</h3><div>{md_list_to_html(s["sum"])}</div>'
        sp_html = (
            f'<details><summary>展开老师逐字原话</summary>'
            f'<div class="speech">{html.escape(s["speech"])}</div></details>'
        )
        cards.append(
            f'<article class="sec-card" id="section-{s["id"]}">'
            f'<h2>{s["id"]}. {html.escape(s["title"])}{ts_html}</h2>'
            f'{img_html}{board_html}{sum_html}{sp_html}</article>'
        )

    doc = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{html.escape(title)}</title>
<style>{CSS}</style>
</head>
<body>
<div class="layout">
  <aside class="sidebar">
    <h2>目录（共 {len(sections)} 节）</h2>
    {''.join(nav_links)}
  </aside>
  <main class="main">
    <div class="topbar">
      <input id="searchBox" type="search" placeholder="搜索本课关键词（板书 / 要点 / 老师原话）..." />
      <button class="btn" onclick="toggleSpeech(true)">展开全部原话</button>
      <button class="btn" onclick="toggleSpeech(false)">折叠原话</button>
      <button class="btn" onclick="window.print()">打印 / 存 PDF</button>
    </div>
    <h1>{html.escape(title)}</h1>
    <div class="meta">由 蔡伦.skill (CaiLun) 生成 · 点击任意黑板/PPT 图片可放大看清细节</div>
    <section class="tldr"><h2>一句话速览</h2>{md_list_to_html(tldr)}</section>
    {''.join(cards)}
  </main>
</div>
<div id="lightbox" class="lightbox"><img id="lightbox-img" src="" alt="放大预览" /></div>
<script>{JS}</script>
</body>
</html>"""
    out_html = md_path.with_suffix('.html')
    out_html.write_text(doc, encoding='utf-8')
    return title, tldr, sections, out_html


def build_course_index(out_root: Path, entries):
    """生成 00_全课速通总览.md 与带跨集章节/板书精准搜索跳转的 00_全课速通总览.html。"""
    md_lines = [
        '# 00 · 全课速通总览',
        '',
        f'> 共收录 {len(entries)} 节课，由 蔡伦.skill (CaiLun) 自动汇总。先扫总览，再点进想细看的单集讲义。',
        '',
        '| 序号 | 课程名 | 章节数 | 讲义文件 |',
        '|---:|---|---:|---|',
    ]
    rows_html = []
    summaries_html = []
    search_index = []

    for idx, (stem, title, tldr, sections, html_p) in enumerate(entries, 1):
        md_lines.append(f'| {idx} | {title} | {len(sections)} | [{stem}.md](./{stem}.md) |')
        rows_html.append(
            f'<tr><td>{idx}</td><td><a href="{html.escape(html_p.name)}">{html.escape(title)}</a></td>'
            f'<td>{len(sections)} 节</td><td><a href="{html.escape(html_p.name)}">打开阅读 →</a></td></tr>'
        )
        summaries_html.append(
            f'<article class="sec-card"><h2>{idx}. <a href="{html.escape(html_p.name)}" style="color:inherit;text-decoration:none">{html.escape(title)}</a></h2>'
            f'<div>{md_list_to_html(tldr)}</div></article>'
        )
        for s in sections:
            snip_src = (s['sum'] or s['board'] or s['speech']).replace('\n', ' ')
            search_index.append({
                'lesson': title,
                'sid': s['id'],
                'title': s['title'],
                'ts': s['ts'],
                'href': f"{html_p.name}#section-{s['id']}",
                'snip': snip_src[:110] + ('…' if len(snip_src) > 110 else ''),
                'hay': f"{title} {s['title']} {s['board']} {s['sum']} {s['speech']}".lower(),
            })

    md_lines += ['', '## 各集核心速览', '']
    for idx, (_stem, title, tldr, _sections, _hp) in enumerate(entries, 1):
        md_lines += [f'### {idx}. {title}', '', tldr, '']

    (out_root / '00_全课速通总览.md').write_text('\n'.join(md_lines), encoding='utf-8')

    idx_json = json.dumps(search_index, ensure_ascii=False).replace('</', '<\\/')
    index_html = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>全课速通总览 · 蔡伦.skill</title>
<style>{CSS}</style>
</head>
<body>
<main class="main" style="max-width:960px">
  <div class="topbar">
    <input id="globalSearch" type="search" placeholder="全课跨集搜索关键词（板书 / 要点 / 老师原话，点击直达对应章节）..." />
    <button class="btn" onclick="window.print()">打印 / 存 PDF</button>
  </div>
  <div id="globalHits" class="hit-box hidden"></div>
  <h1>全课速通总览（共 {len(entries)} 节）</h1>
  <div class="meta">由 蔡伦.skill (CaiLun) 汇总 · 已索引全课 {len(search_index)} 个章节的板书、要点与原话，输入关键词即可跨集定位</div>
  <table style="margin-bottom:24px">
    <thead><tr><th>#</th><th>课程名称</th><th>章节数</th><th>入口</th></tr></thead>
    <tbody>{''.join(rows_html)}</tbody>
  </table>
  {''.join(summaries_html)}
</main>
<script>const COURSE_INDEX = {idx_json};{INDEX_SEARCH_JS}</script>
</body>
</html>"""
    (out_root / '00_全课速通总览.html').write_text(index_html, encoding='utf-8')


def main():
    ap = argparse.ArgumentParser()
    add_root(ap)
    add_mode(ap, default='auto')
    ap.add_argument('--embed-images', action='store_true', help='将图片 base64 内嵌为单文件 HTML（方便微信/手机传阅）')
    args = ap.parse_args()

    r = root_of(args)
    exported = 0

    if args.mode in ('auto', 'lecture') and lecture_dir(r).exists():
        mds = sorted(p for p in lecture_dir(r).glob('*.md') if not p.name.startswith('00_'))
        if mds:
            has_index = len(mds) > 1
            entries = []
            for p in mds:
                title, tldr, sections, hp = render_lecture_html(p, args.embed_images, has_index)
                entries.append((p.stem, title, tldr, sections, hp))
                exported += 1
                print(f'[lecture] 导出 {hp.name} ({len(sections)} 节)')
            if has_index:
                build_course_index(lecture_dir(r), entries)
                print(f'[lecture] 生成全课跨集搜词总览：00_全课速通总览.md + 00_全课速通总览.html（共 {len(entries)} 集）')

    if args.mode in ('auto', 'qa') and parse_dir(r).exists():
        mds = sorted(p for p in parse_dir(r).glob('*.md') if not p.name.startswith('00_'))
        for p in mds:
            raw = p.read_text(encoding='utf-8')
            body_html = html.escape(raw)
            body_html = re.sub(
                r'!\[([^\]]*)\]\(([^)]+)\)',
                lambda m: f'<img class="frame-img" src="{img_src(p, m.group(2), args.embed_images)}" alt="{m.group(1)}" />',
                body_html,
            )
            doc = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>{html.escape(p.stem)}</title><style>{CSS}</style></head>
<body><main class="main"><h1>{html.escape(p.stem)}</h1><div class="sec-card" style="white-space:pre-wrap">{body_html}</div></main>
<div id="lightbox" class="lightbox"><img id="lightbox-img" src="" alt="" /></div><script>{JS}</script></body></html>"""
            out_h = p.with_suffix('.html')
            out_h.write_text(doc, encoding='utf-8')
            exported += 1
            print(f'[qa] 导出 {out_h.name}')

    if exported == 0:
        print('未找到可导出的 Markdown 讲义（请先完成阶段 8）')


if __name__ == '__main__':
    main()
