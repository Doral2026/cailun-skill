#!/usr/bin/env python3
# Copyright (c) 2026 Doral · MIT · github.com/Doral2026/Doral-video-lecture-to-qa
__author__ = "Doral"
# -*- coding: utf-8 -*-
# Doral / 多乐 · 阶段7 导出对齐材料（Doral dump）
"""阶段7：导出给解析子智能体的对齐材料。

用法：
    python3 07_dump.py --root <工作区> [关键词 ...]

每个视频产出一份 _dump/{视频名}.txt，含：每题窗口、命中词、题干选项、
窗口语音全文，以及窗口前后各 2 段【边界上下文】——用于人工/模型判断
"这句讲解到底属于哪道题"（跨窗口串讲是常事）。
另附全片 ASR 备查文件 _dump/_asr/{视频名}.txt。

注意：dump 只给证据，不给答案暗示。答案判定规则见 references/pipeline.md。
"""
import argparse, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import (add_root, root_of, ts_dir, out_dir, align_dir,
                    dump_dir, parse_dir)

PUNCT = '，。？！；：、""''（）《》—…,.;:?!"\''


def norm_qno(v):
    if v is None:
        return None
    s = str(v).strip()
    m = re.search(r'\d+', s)
    return m.group(0) if m else s


def _rec(fr):
    return fr.get('识别结果') or fr


def best_options(qfile, nums):
    try:
        d = json.loads(Path(qfile).read_text(encoding='utf-8'))
    except Exception:
        return {}
    best = {}
    for fr in d.get('帧识别', []):
        r = _rec(fr)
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


def dedup(qs):
    best, order = {}, []
    for q in qs:
        n = norm_qno(q.get('题号'))
        score = sum(len(s.get('t') or '') for s in (q.get('片段') or []))
        if n not in best:
            best[n] = (score, q); order.append(n)
        elif score > best[n][0]:
            best[n] = (score, q)
    return [best[n][1] for n in order]


def _build(r, video):
    a = json.loads((align_dir(r) / f'{video}.json').read_text(encoding='utf-8'))
    a['题目'] = dedup(a['题目'])
    tp = ts_dir(r) / f'{video}.json'
    segs = sorted(json.loads(tp.read_text(encoding='utf-8')), key=lambda s: s['s']) if tp.exists() else []
    video_end = segs[-1]['e'] if segs else 0

    nums = set(norm_qno(q['题号']) for q in a['题目'])
    opts = best_options(out_dir(r) / f'{video}_questions.json', nums)

    asrd = dump_dir(r) / '_asr'; asrd.mkdir(parents=True, exist_ok=True)
    asr_path = asrd / f'{video}.txt'
    with open(asr_path, 'w', encoding='utf-8') as f:
        f.write(f'视频：{video}\n总时长：{video_end:.1f}s  片段数：{len(segs)}\n')
        for s0 in segs:
            f.write(f'[{s0["s"]:.1f}-{s0["e"]:.1f}] {s0["t"]}\n')

    L = ['=' * 78, f'视频：{video}',
         f'ASR片段数：{len(segs)}   总时长：{video_end:.1f}s   题目数：{len(a["题目"])}',
         f'全片ASR备查：{asr_path}', '=' * 78]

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
        L += ['', '-' * 78,
              f'【第{n}题】 窗口 {w.get("起")} - {w.get("止")}s   命中词：{q.get("命中词", [])}',
              f'题干：{tm}',
              f'A：{A4[0]}    B：{A4[1]}',
              f'C：{A4[2]}    D：{A4[3]}']
        if q.get('备注'):
            L.append(f'画面备注：{q["备注"]}')
        frag = q.get('片段') or []
        if not frag:
            L.append('【窗口内无语音】')
        else:
            L.append(f'-- 窗口语音（{len(frag)}段）--')
            L += [f'[{s["s"]:.1f}-{s["e"]:.1f}] {s["t"]}' for s in frag]
        # 边界上下文：判断跨窗口串讲
        if segs and w.get('起') is not None:
            i0 = next((i for i, s0 in enumerate(segs) if s0['s'] >= (w['起'] or 0)), 0)
            i1 = next((i for i, s0 in enumerate(segs) if s0['s'] >= (w.get('止') or 0)), len(segs))
            before = segs[max(0, i0 - 2):i0]
            after = segs[i1:i1 + 2]
            if before or after:
                L.append('-- 边界上下文 --')
                L += [f'（前）[{s0["s"]:.1f}-{s0["e"]:.1f}] {s0["t"]}' for s0 in before]
                L += [f'（后）[{s0["s"]:.1f}-{s0["e"]:.1f}] {s0["t"]}' for s0 in after]

    out = dump_dir(r) / f'{video}.txt'
    out.write_text('\n'.join(L), encoding='utf-8')
    return out, len(a['题目']), len(segs)


def pending(r):
    done = {p.stem for p in parse_dir(r).glob('*.txt')}
    return [p.stem for p in sorted(align_dir(r).glob('*.json')) if p.stem not in done]


def main():
    ap = argparse.ArgumentParser()
    add_root(ap)
    ap.add_argument('keywords', nargs='*')
    args = ap.parse_args()

    r = root_of(args)
    dump_dir(r).mkdir(parents=True, exist_ok=True)

    targets = pending(r)
    if args.keywords:
        targets = [v for v in targets if any(k in v for k in args.keywords)]
        if not targets:
            allv = [p.stem for p in sorted(align_dir(r).glob('*.json'))]
            for k in args.keywords:
                targets += [v for v in allv if k in v and v not in targets]
    if not targets:
        print('没有待导出的视频')
        return

    tq = ts_ = 0
    for v in targets:
        _, nq, ns = _build(r, v)
        tq += nq; ts_ += ns
        print(f'{nq:3d}题 {ns:4d}段  {v[:48]}')
    print(f'\n共 {len(targets)} 个视频，{tq} 题 -> {dump_dir(r)}')


if __name__ == '__main__':
    main()
