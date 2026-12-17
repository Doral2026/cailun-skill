#!/usr/bin/env python3
# Copyright (c) 2026 Doral · MIT · github.com/Doral2026/Doral-video-lecture-to-qa
__author__ = "Doral"
# -*- coding: utf-8 -*-
# Doral / 多乐 · 阶段6 生成待填骨架（多乐占位符约定）
"""阶段6：生成待填骨架。

用法：
    python3 06_skeleton.py --root <工作区> [关键词 ...]

题干/选项/老师原话全部由脚本填好（原话逐字取 ASR 窗口，只做空白归一），
只把答案与思路总结留成 @@N_ANS@@ / @@N_SUM@@ 占位符，交给子智能体填写。
这是本项目最重要的设计决策：让 LLM 只写需要理解力的部分，
既省 token，又杜绝"模型自己编造老师原话"的幻觉。详见 references/pipeline.md。

输出 转写结果/老师风格解析/_骨架/{视频名}.txt
"""
import argparse, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import (add_root, root_of, out_dir, align_dir, skel_dir)


def norm_qno(v):
    if v is None:
        return None
    s = str(v).strip()
    m = re.search(r'\d+', s)
    return m.group(0) if m else s


def short_title(video):
    """成品标题：去掉 '- 00x -' 之类分辨率后缀，保留系列名。"""
    base = video.split(' - 00')[0].strip()
    tail = video[len(base):].split(' - ')[-1].strip() if ' - 00' in video else ''
    head = base.split('，')[0].strip()
    if len(head) < 12 and tail:
        return head + ' ' + tail
    return head


def _rec(fr):
    """视觉识别两种历史结构（含 / 不含 识别结果 外层）统一成内层 dict。"""
    return fr.get('识别结果') or fr


def best_options(qfile, nums):
    """同一题号可能在多帧里被识别到，取"选项最齐、题干最长"的那份。"""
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
                       (r.get('题干') or '').strip())
    return {k: v[1:] for k, v in best.items()}


def dedup(qs):
    """同一题号只保留一条：优先保留窗口语音最长的（讲解最完整）。"""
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


def pending(r):
    done = {p.stem for p in parse_out(r).glob('*.txt')}
    return [p.stem for p in sorted(align_dir(r).glob('*.json')) if p.stem not in done]


def parse_out(r):
    from common import parse_dir
    return parse_dir(r)


def main():
    ap = argparse.ArgumentParser()
    add_root(ap)
    ap.add_argument('keywords', nargs='*', help='只处理标题含这些关键词的视频')
    args = ap.parse_args()

    r = root_of(args)
    skel_dir(r).mkdir(parents=True, exist_ok=True)

    targets = pending(r)
    if args.keywords:
        targets = [v for v in targets if any(k in v for k in args.keywords)]
        if not targets:      # 允许对已存在的成品强制重建
            allv = [p.stem for p in sorted(align_dir(r).glob('*.json'))]
            for k in args.keywords:
                targets += [v for v in allv if k in v and v not in targets]
    if not targets:
        print('没有待生成的视频（对齐已完成且成品都已存在）')
        return

    tq = tw = 0
    for v in targets:
        _, nq, nw = _build(r, v)
        tq += nq; tw += nw
        print(f'{nq:3d}题 有讲解{nw:3d}  {v[:48]}')
    print(f'\n共 {len(targets)} 视频，{tq} 题（有讲解 {tw}，静音 {tq - tw}）')


if __name__ == '__main__':
    main()
