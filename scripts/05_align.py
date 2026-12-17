#!/usr/bin/env python3
# Copyright (c) 2026 Doral · MIT · github.com/Doral2026/Doral-video-lecture-to-qa
__author__ = "Doral"
# -*- coding: utf-8 -*-
# Doral / 多乐 · 阶段5 Doral 中点切窗对齐
"""阶段5：时间戳对齐——为每道题切出"老师讲解窗口"。

用法：
    python3 05_align.py --root <工作区>     # 需 pypinyin，用 /opt/homebrew/bin/python3

切窗策略（v8，项目验证版）：【相邻题目帧时间的中点】为界。
不要用"ASR 关键词密度峰值"定位窗口——老师讲题时语音与屏幕题目常常错位，
密度定位会把窗口切碎或整体漂移；中点切窗稳定且与人工听感一致。
窗口内保留全部片段，不做裁剪（宁可多一句废话，不可切断讲解）。

输出 转写结果/老师风格解析/_对齐/{视频名}.json
"""
import argparse, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import add_root, root_of, ts_dir, out_dir, align_dir

try:
    from pypinyin import lazy_pinyin
except ImportError:
    sys.exit("需要 pypinyin。若默认 python3 无此包，改用 /opt/homebrew/bin/python3 运行本脚本")

PUNCT = '，。？！；：、""''（）《》—…,.;:?!"\''


def to_pinyin(text):
    return ''.join(lazy_pinyin(text)).lower().replace(' ', '')


def num_ts(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def extract_kws(q):
    """关键词只用于【验证】窗口是否合理（命中数），不参与切窗。"""
    kws = []
    for k in ('A', 'B', 'C', 'D'):
        v = q.get(k)
        if isinstance(v, str) and len(v) >= 2:
            kws.append(v.strip())
    cleaned = (q.get('题干') or '')
    for p in PUNCT:
        cleaned = cleaned.replace(p, ' ')
    for frag in cleaned.split(' '):
        frag = frag.strip()
        if len(frag) >= 6:
            kws.append(frag[:20])
    seen, out = set(), []
    for k in kws:
        if k not in seen:
            seen.add(k); out.append(k)
    return out[:12]


def hits_in_window(window, kws):
    if not kws:
        return []
    kw_pys = [(kw, to_pinyin(kw)) for kw in kws]
    hits = []
    for seg in window:
        spy = to_pinyin(seg['t'])
        for kw, kpy in kw_pys:
            if (len(kpy) >= 4 and kpy in spy) or kw in seg['t']:
                hits.append(kw)
    return list(dict.fromkeys(hits))


def main():
    ap = argparse.ArgumentParser()
    add_root(ap)
    args = ap.parse_args()

    r = root_of(args)
    od, td, ad = out_dir(r), ts_dir(r), align_dir(r)
    ad.mkdir(parents=True, exist_ok=True)

    stats = []
    for qf in sorted(od.glob('*_questions.json')):
        video = qf.name[:-len('_questions.json')]
        tf = td / f'{video}.json'
        if not tf.exists():
            stats.append((video, 0, 0, 0))
            print(f"SKIP {video[:48]}（无 ASR）", flush=True)
            continue

        d = json.loads(qf.read_text(encoding='utf-8'))
        segs = sorted(json.loads(tf.read_text(encoding='utf-8')), key=lambda s: s['s'])
        video_end = segs[-1]['e'] if segs else 0

        # 按题号全局归并：录屏滚动会让同一题的帧被其它题隔开（Q21,Q22,Q21,Q22…），
        # 只合并相邻同题号会切出重复题号、窗口互相穿插。保持首次出现顺序输出。
        order, by_no = [], {}
        for fr in d.get('帧识别') or []:
            rec = fr.get('识别结果') or {}
            num = rec.get('题号')
            if not rec.get('是否有题目') or num is None:
                continue
            if num not in by_no:
                by_no[num] = []; order.append(num)
            by_no[num].append(fr)
        groups = [[n, by_no[n]] for n in order]

        def t_of(g):
            xs = [num_ts(f.get('时间戳')) for f in g]
            return [x for x in xs if x is not None] or [None]

        out_qs, n_win = [], 0
        for gi, (num, frs) in enumerate(groups):
            q = frs[0].get('识别结果') or {}
            ts = [x for x in t_of(frs) if x is not None]
            t0, t1 = (min(ts), max(ts)) if ts else (0, 0)
            prev_t1 = max(t_of(groups[gi - 1][1])) if gi > 0 else None
            next_t0 = min(t_of(groups[gi + 1][1])) if gi + 1 < len(groups) else None
            w_start = (prev_t1 + t0) / 2 if prev_t1 is not None else max(0, t0 - 5)
            w_end = (t1 + next_t0) / 2 if next_t0 is not None else min(t1 + 30, video_end)
            window = [s for s in segs if s['e'] > w_start and s['s'] < w_end]
            hits = hits_in_window(window, extract_kws(q)) if window else []
            n_win += 1 if window else 0
            out_qs.append({
                '题号': num,
                '题干': q.get('题干'),
                'A': q.get('A'), 'B': q.get('B'), 'C': q.get('C'), 'D': q.get('D'),
                '帧起ts': t0, '帧止ts': t1,
                '备注': q.get('备注'),
                '窗口': {'起': round(w_start, 2), '止': round(w_end, 2)},
                '命中词': hits,
                '片段': [{'s': round(s['s'], 2), 'e': round(s['e'], 2), 't': s['t']} for s in window],
            })

        (ad / f'{video}.json').write_text(
            json.dumps({'视频名': video, '题目数': len(out_qs),
                        '有讲解窗口': n_win, '题目': out_qs},
                       ensure_ascii=False, indent=1), encoding='utf-8')
        stats.append((video, n_win, len(out_qs), sum(1 for x in out_qs if x['命中词'])))

    tot_q = sum(s[2] for s in stats)
    tot_win = sum(s[1] for s in stats)
    tot_hit = sum(s[3] for s in stats)
    print(f"视频数 {len(stats)}, 总题数 {tot_q}, "
          f"有讲解窗口 {tot_win} ({tot_win*100//max(tot_q,1)}%), "
          f"有关键词命中 {tot_hit} ({tot_hit*100//max(tot_q,1)}%)")
    empty = [s[0] for s in stats if s[1] == 0]
    if empty:
        print(f"全片无任何 ASR 片段的视频 {len(empty)} 个（这些不做成品）：")
        for v in empty[:15]:
            print('  ', v[:50])


if __name__ == '__main__':
    main()
