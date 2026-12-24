#!/usr/bin/env python3
# Copyright (c) 2026 Doral (多乐) · MIT · 蔡伦.skill (CaiLun)
__author__ = "Doral"
# -*- coding: utf-8 -*-
# 蔡伦.skill (CaiLun) · 阶段6 生成待填骨架（双模式：带图 Markdown 讲义 + 逐题解析）
"""阶段6：生成待填骨架。

用法：
    python3 scripts/06_skeleton.py --root <工作区> [--mode auto|lecture|qa] [关键词 ...]

核心设计：脚本先把板书/PPT 原文、关键帧配图、老师逐字原话全部填进骨架，
只把需要理解归纳的占位符（@@DOC_TLDR@@ / @@S{n}_SUM@@ 或 @@{n}_ANS@@ / @@{n}_SUM@@）交给模型填写。
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import (
    add_root, add_mode, root_of, out_dir, align_dir, skel_dir, parse_dir,
    lecture_dir, lecture_align_dir, lecture_skel_dir, format_ts, rec_of,
)


def norm_qno(v):
    if v is None:
        return None
    s = str(v).strip()
    m = re.search(r'\d+', s)
    return m.group(0) if m else s


def short_title(video: str) -> str:
    base = video.split(' - 00')[0].strip()
    tail = video[len(base):].split(' - ')[-1].strip() if ' - 00' in video else ''
    head = base.split('，')[0].strip()
    if len(head) < 12 and tail:
        return head + ' ' + tail
    return head


def best_options(qfile: Path, nums):
    try:
        d = json.loads(qfile.read_text(encoding='utf-8'))
    except Exception:
        return {}
    best = {}
    for fr in d.get('帧识别', []):
        r = rec_of(fr)
        if not r.get('是否有题目'):
            continue
        n = norm_qno(r.get('题号'))
        if n not in nums:
            continue
        filled = sum(1 for k in 'ABCD' if (r.get(k) or '').strip())
        score = (filled, len(r.get('题干') or ''))
        if n not in best or score > best[n][0]:
            best[n] = (score,
                       {k: (r.get(k) or '').strip() for k in 'ABCD'},
                       (r.get('题干') or '').strip())
    return {k: v[1:] for k, v in best.items()}


def dedup_qa(qs):
    best, order = {}, []
    for q in qs:
        n = norm_qno(q.get('题号'))
        score = sum(len(s.get('t') or '') for s in (q.get('片段') or []))
        if n not in best:
            best[n] = (score, q)
            order.append(n)
        elif score > best[n][0]:
            best[n] = (score, q)
    return [best[n][1] for n in order]


def build_qa(r: Path, video: str):
    a = json.loads((align_dir(r) / f'{video}.json').read_text(encoding='utf-8'))
    a['题目'] = dedup_qa(a['题目'])
    nums = set(norm_qno(q['题号']) for q in a['题目'])
    opts = best_options(out_dir(r) / f'{video}_questions.json', nums)

    L = [f'===== {short_title(video)} 题目解析 =====', '']
    for q in a['题目']:
        n = norm_qno(q['题号'])
        tm = (q.get('题干') or '').strip()
        A4 = [(q.get(k) or '').strip() for k in 'ABCD']
        o = opts.get(n)
        if o:
            oa, otm = o
            if len(otm) > len(tm):
                tm = otm
            A4 = [oa.get(k) or A4[i] for i, k in enumerate('ABCD')]

        frag = q.get('片段') or []
        said = re.sub(r'\s+', ' ', ' '.join(s['t'].strip() for s in frag)).strip()

        L.append(f'Q{n}  答案：@@{n}_ANS@@')
        L.append(f'题干：{tm}')
        L.append(f'选项：A.{A4[0]}  B.{A4[1]}  C.{A4[2]}  D.{A4[3]}')
        L.append('')
        L.append('【老师原话】')
        L.append(f'“{said}”' if said else '“（本段为静音/做题画面，无语音讲解）”')
        L.append('')
        L.append('【思路总结】')
        L.append(f'@@{n}_SUM@@')
        L.append('')

    out = skel_dir(r) / f'{video}.txt'
    out.write_text('\n'.join(L), encoding='utf-8')
    return out, len(a['题目']), sum(1 for q in a['题目'] if q.get('片段'))


def build_lecture(r: Path, video: str):
    a = json.loads((lecture_align_dir(r) / f'{video}.json').read_text(encoding='utf-8'))
    secs = a.get('章节') or []

    L = [
        f'# {short_title(video)} · 课程速读讲义',
        '',
        '> 由 蔡伦.skill (CaiLun) 自动对齐语音与板书/PPT 关键帧生成，原话 100% 保真。',
        '',
        '## 一句话速览（3 分钟掌握核心）',
        '',
        '@@DOC_TLDR@@',
        '',
        '## 目录',
        '',
    ]
    for sec in secs:
        sid = sec['节号']
        w = sec.get('窗口') or {}
        ts_label = f"{format_ts(w.get('起', 0))} - {format_ts(w.get('止', 0))}"
        title = (sec.get('画面标题') or f'第 {sid} 节').strip()
        L.append(f'- [{sid}. {title}（{ts_label}）](#section-{sid})')
    L.append('')

    for sec in secs:
        sid = sec['节号']
        w = sec.get('窗口') or {}
        ts_label = f"{format_ts(w.get('起', 0))} - {format_ts(w.get('止', 0))}"
        title = (sec.get('画面标题') or f'第 {sid} 节').strip()
        kf = (sec.get('关键帧') or '').strip()
        board = (sec.get('板书与PPT原文') or '').strip()
        frag = sec.get('片段') or []
        said = re.sub(r'\s+', ' ', ' '.join(s['t'].strip() for s in frag)).strip()

        L.append(f'<a id="section-{sid}"></a>')
        L.append(f'## {sid}. @@S{sid}_TITLE@@ `{ts_label}`')
        L.append('')
        if kf:
            # 最终成品位于 转写结果/课程讲义/{video}.md，关键帧位于 转写结果/frames/{video}/{kf}
            L.append(f'![{title}](../frames/{video}/{kf})')
            L.append('')
        if board:
            L.append('### 板书 / PPT 原文')
            L.append('')
            L.append(board)
            L.append('')
        L.append('### 核心要点提炼')
        L.append('')
        L.append(f'@@S{sid}_SUM@@')
        L.append('')
        L.append('<details>')
        L.append('<summary>展开老师逐字原话</summary>')
        L.append('')
        L.append(said if said else '（本段无语音讲解）')
        L.append('')
        L.append('</details>')
        L.append('')

    out = lecture_skel_dir(r) / f'{video}.md'
    out.write_text('\n'.join(L), encoding='utf-8')
    return out, len(secs), sum(1 for s in secs if s.get('片段'))


def select_targets(align_root: Path, done_root: Path, done_ext: str, keywords):
    if not align_root.exists():
        return []
    done = {p.stem for p in done_root.glob(f'*{done_ext}')} if done_root.exists() else set()
    targets = [p.stem for p in sorted(align_root.glob('*.json')) if p.stem not in done]
    if keywords:
        targets = [v for v in targets if any(k in v for k in keywords)]
        if not targets:
            allv = [p.stem for p in sorted(align_root.glob('*.json'))]
            for k in keywords:
                targets += [v for v in allv if k in v and v not in targets]
    return targets


def main():
    ap = argparse.ArgumentParser()
    add_root(ap)
    add_mode(ap, default='auto')
    ap.add_argument('keywords', nargs='*', help='只处理标题含这些关键词的视频')
    args = ap.parse_args()

    r = root_of(args)
    ran = False

    if args.mode in ('auto', 'lecture'):
        targets = select_targets(lecture_align_dir(r), lecture_dir(r), '.md', args.keywords)
        if targets:
            ran = True
            lecture_skel_dir(r).mkdir(parents=True, exist_ok=True)
            ts = tw = 0
            for v in targets:
                _, ns, nw = build_lecture(r, v)
                ts += ns
                tw += nw
                print(f'[lecture] {ns:3d}节 有讲解{nw:3d}  {v[:48]}')
            print(f'共 {len(targets)} 视频，{ts} 节（有讲解 {tw}，静音 {ts - tw}）')

    if args.mode in ('auto', 'qa'):
        targets = select_targets(align_dir(r), parse_dir(r), '.txt', args.keywords)
        if targets:
            ran = True
            skel_dir(r).mkdir(parents=True, exist_ok=True)
            tq = tw = 0
            for v in targets:
                _, nq, nw = build_qa(r, v)
                tq += nq
                tw += nw
                print(f'[qa] {nq:3d}题 有讲解{nw:3d}  {v[:48]}')
            print(f'共 {len(targets)} 视频，{tq} 题（有讲解 {tw}，静音 {tq - tw}）')

    if not ran:
        print('没有待生成骨架的视频（对齐未执行，或成品均已存在）')


if __name__ == '__main__':
    main()
