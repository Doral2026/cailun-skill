#!/usr/bin/env python3
# Copyright (c) 2026 Doral (多乐) · MIT · 蔡伦.skill (CaiLun)
__author__ = "Doral"
# -*- coding: utf-8 -*-
# 蔡伦.skill (CaiLun) · 阶段7 导出对齐材料（双模式 + 超长视频自动分片防截断）
"""阶段7：导出给总结/解析子智能体阅读的对齐材料。

用法：
    python3 scripts/07_dump.py --root <工作区> [--mode auto|lecture|qa] [--chunk-items 25] [--chunk-chars 28000] [关键词 ...]

特性：
- 单视频超过 --chunk-items（默认 25 节/题）或 --chunk-chars（默认 28000 字）时，
  除完整 _dump/{视频名}.txt 外，自动拆出 _dump/{视频名}.p1.txt / .p2.txt …，
  彻底避免 3~4 小时超长录像撑爆上下文，直接对应 08_merge_answers.py 的 p1 p2 合并。
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import (
    add_root, add_mode, root_of, ts_dir, out_dir,
    align_dir, dump_dir, parse_dir,
    lecture_dir, lecture_align_dir, lecture_dump_dir,
    format_ts, rec_of,
)


def norm_qno(v):
    if v is None:
        return None
    s = str(v).strip()
    m = re.search(r'\d+', s)
    return m.group(0) if m else s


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
                       (r.get('题干') or '').strip(), r.get('备注') or '')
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


def write_asr_ref(asrd: Path, video: str, segs, video_end: float) -> Path:
    asrd.mkdir(parents=True, exist_ok=True)
    asr_path = asrd / f'{video}.txt'
    with open(asr_path, 'w', encoding='utf-8') as f:
        f.write(f'视频：{video}\n总时长：{video_end:.1f}s  片段数：{len(segs)}\n')
        for s0 in segs:
            f.write(f'[{s0["s"]:.1f}-{s0["e"]:.1f}] {s0["t"]}\n')
    return asr_path


def write_with_auto_split(out_dir_p: Path, video: str, header_lines, item_blocks, chunk_items: int, chunk_chars: int):
    """写出完整 dump，并在超长时自动拆成 .p1.txt / .p2.txt …"""
    full_text = '\n'.join(header_lines) + '\n' + '\n'.join(item_blocks)
    (out_dir_p / f'{video}.txt').write_text(full_text, encoding='utf-8')

    if len(item_blocks) <= chunk_items and len(full_text) <= chunk_chars:
        return 1

    # 按块数和字数双阈值自动切分
    parts, cur, cur_len = [], [], 0
    for blk in item_blocks:
        if cur and (len(cur) >= chunk_items or cur_len + len(blk) > chunk_chars):
            parts.append(cur)
            cur, cur_len = [], 0
        cur.append(blk)
        cur_len += len(blk)
    if cur:
        parts.append(cur)

    if len(parts) > 1:
        for idx, p_blks in enumerate(parts, 1):
            p_head = list(header_lines) + [f'【自动分片 p{idx}/{len(parts)}，本片含 {len(p_blks)} 项】']
            (out_dir_p / f'{video}.p{idx}.txt').write_text(
                '\n'.join(p_head) + '\n' + '\n'.join(p_blks), encoding='utf-8'
            )
    return len(parts)


def build_lecture_dump(r: Path, video: str, chunk_items: int, chunk_chars: int):
    a = json.loads((lecture_align_dir(r) / f'{video}.json').read_text(encoding='utf-8'))
    secs = a.get('章节') or []
    tp = ts_dir(r) / f'{video}.json'
    segs = sorted(json.loads(tp.read_text(encoding='utf-8')), key=lambda s: s['s']) if tp.exists() else []
    video_end = segs[-1]['e'] if segs else 0
    asr_path = write_asr_ref(lecture_dump_dir(r) / '_asr', video, segs, video_end)

    header = [
        '=' * 78,
        f'视频：{video}',
        f'模式：通用课程/线下分享讲义   总时长：{format_ts(video_end)}   章节/画面块：{len(secs)}',
        f'全片ASR备查：{asr_path}',
        '=' * 78,
    ]
    blocks = []
    for sec in secs:
        sid = sec['节号']
        w = sec.get('窗口') or {}
        b = [
            '',
            '-' * 78,
            f'【第{sid}节】 窗口 {format_ts(w.get("起", 0))} - {format_ts(w.get("止", 0))} ({w.get("起")}-{w.get("止")}s)  类型：{sec.get("画面类型", "")}',
            f'初步画面标题：{sec.get("画面标题", "")}',
            f'关键帧：{sec.get("关键帧", "")}   包含图表：{sec.get("包含图表", False)}',
            '板书/PPT 原文：',
            sec.get('板书与PPT原文') or '（无文字）',
        ]
        if sec.get('备注'):
            b.append(f'画面备注：{sec["备注"]}')
        frag = sec.get('片段') or []
        if not frag:
            b.append('【窗口内无语音】')
        else:
            b.append(f'-- 窗口语音（{len(frag)}段）--')
            b += [f'[{s["s"]:.1f}-{s["e"]:.1f}] {s["t"]}' for s in frag]
        if segs and w.get('起') is not None:
            i0 = next((i for i, s0 in enumerate(segs) if s0['s'] >= (w['起'] or 0)), 0)
            i1 = next((i for i, s0 in enumerate(segs) if s0['s'] >= (w.get('止') or 0)), len(segs))
            before = segs[max(0, i0 - 2):i0]
            after = segs[i1:i1 + 2]
            if before or after:
                b.append('-- 边界上下文 --')
                b += [f'（前）[{s0["s"]:.1f}-{s0["e"]:.1f}] {s0["t"]}' for s0 in before]
                b += [f'（后）[{s0["s"]:.1f}-{s0["e"]:.1f}] {s0["t"]}' for s0 in after]
        blocks.append('\n'.join(b))

    n_parts = write_with_auto_split(lecture_dump_dir(r), video, header, blocks, chunk_items, chunk_chars)
    return len(secs), len(segs), n_parts


def build_qa_dump(r: Path, video: str, chunk_items: int, chunk_chars: int):
    a = json.loads((align_dir(r) / f'{video}.json').read_text(encoding='utf-8'))
    a['题目'] = dedup_qa(a['题目'])
    tp = ts_dir(r) / f'{video}.json'
    segs = sorted(json.loads(tp.read_text(encoding='utf-8')), key=lambda s: s['s']) if tp.exists() else []
    video_end = segs[-1]['e'] if segs else 0
    nums = set(norm_qno(q['题号']) for q in a['题目'])
    opts = best_options(out_dir(r) / f'{video}_questions.json', nums)
    asr_path = write_asr_ref(dump_dir(r) / '_asr', video, segs, video_end)

    header = [
        '=' * 78, f'视频：{video}',
        f'ASR片段数：{len(segs)}   总时长：{video_end:.1f}s   题目数：{len(a["题目"])}',
        f'全片ASR备查：{asr_path}', '=' * 78,
    ]
    blocks = []
    for q in a['题目']:
        n = norm_qno(q['题号'])
        o = opts.get(n)
        tm = q.get('题干') or ''
        A4 = [q.get(k) for k in 'ABCD']
        if o:
            oa, otm, onote = o
            if len(otm) > len(tm):
                tm = otm
            A4 = [oa.get(k) or q.get(k) for k in 'ABCD']
            if onote and not q.get('备注'):
                q['备注'] = onote
        w = q.get('窗口') or {}
        b = [
            '', '-' * 78,
            f'【第{n}题】 窗口 {w.get("起")} - {w.get("止")}s   命中词：{q.get("命中词", [])}',
            f'题干：{tm}',
            f'A：{A4[0]}    B：{A4[1]}',
            f'C：{A4[2]}    D：{A4[3]}',
        ]
        if q.get('备注'):
            b.append(f'画面备注：{q["备注"]}')
        frag = q.get('片段') or []
        if not frag:
            b.append('【窗口内无语音】')
        else:
            b.append(f'-- 窗口语音（{len(frag)}段）--')
            b += [f'[{s["s"]:.1f}-{s["e"]:.1f}] {s["t"]}' for s in frag]
        if segs and w.get('起') is not None:
            i0 = next((i for i, s0 in enumerate(segs) if s0['s'] >= (w['起'] or 0)), 0)
            i1 = next((i for i, s0 in enumerate(segs) if s0['s'] >= (w.get('止') or 0)), len(segs))
            before = segs[max(0, i0 - 2):i0]
            after = segs[i1:i1 + 2]
            if before or after:
                b.append('-- 边界上下文 --')
                b += [f'（前）[{s0["s"]:.1f}-{s0["e"]:.1f}] {s0["t"]}' for s0 in before]
                b += [f'（后）[{s0["s"]:.1f}-{s0["e"]:.1f}] {s0["t"]}' for s0 in after]
        blocks.append('\n'.join(b))

    n_parts = write_with_auto_split(dump_dir(r), video, header, blocks, chunk_items, chunk_chars)
    return len(a['题目']), len(segs), n_parts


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
    ap.add_argument('--chunk-items', type=int, default=25, help='超长自动拆片阈值：每片最多几节/题（默认 25）')
    ap.add_argument('--chunk-chars', type=int, default=28000, help='超长自动拆片阈值：每片最多字符数（默认 28000）')
    ap.add_argument('keywords', nargs='*')
    args = ap.parse_args()

    r = root_of(args)
    ran = False

    if args.mode in ('auto', 'lecture'):
        targets = select_targets(lecture_align_dir(r), lecture_dir(r), '.md', args.keywords)
        if targets:
            ran = True
            lecture_dump_dir(r).mkdir(parents=True, exist_ok=True)
            ts = 0
            for v in targets:
                ns, nseg, np = build_lecture_dump(r, v, args.chunk_items, args.chunk_chars)
                ts += ns
                ptxt = f' [自动拆{np}片 p1~p{np}]' if np > 1 else ''
                print(f'[lecture] {ns:3d}节 {nseg:4d}段  {v[:48]}{ptxt}')
            print(f'共 {len(targets)} 视频，{ts} 节 -> {lecture_dump_dir(r)}')

    if args.mode in ('auto', 'qa'):
        targets = select_targets(align_dir(r), parse_dir(r), '.txt', args.keywords)
        if targets:
            ran = True
            dump_dir(r).mkdir(parents=True, exist_ok=True)
            tq = 0
            for v in targets:
                nq, nseg, np = build_qa_dump(r, v, args.chunk_items, args.chunk_chars)
                tq += nq
                ptxt = f' [自动拆{np}片 p1~p{np}]' if np > 1 else ''
                print(f'[qa] {nq:3d}题 {nseg:4d}段  {v[:48]}{ptxt}')
            print(f'共 {len(targets)} 视频，{tq} 题 -> {dump_dir(r)}')

    if not ran:
        print('没有待导出的视频')


if __name__ == '__main__':
    main()
