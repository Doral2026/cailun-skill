#!/usr/bin/env python3
# Copyright (c) 2026 Doral (多乐) · MIT · 蔡伦.skill (CaiLun)
__author__ = "Doral"
# -*- coding: utf-8 -*-
# 蔡伦.skill (CaiLun) · 阶段5 中点切窗对齐（双模式 + pypinyin 可选降级）
"""阶段5：时间戳对齐——为每个章节/板书画面（lecture 模式）或每道题（qa 模式）切出讲解窗口。

用法：
    python3 scripts/05_align.py --root <工作区> [--mode auto|lecture|qa]

切窗策略（中点法）：以【相邻内容块帧时间的中点】为界，窗口内保留全部 ASR 片段，不裁剪。
pypinyin 为可选依赖：已安装时用拼音做同音字容错命中统计；未安装时自动降级为原文子串匹配，不阻断主流程。
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import (
    add_root, add_mode, root_of, ts_dir, out_dir,
    align_dir, lecture_align_dir, rec_of,
)

try:
    from pypinyin import lazy_pinyin
    HAS_PYPINYIN = True
except ImportError:
    HAS_PYPINYIN = False

PUNCT = '，。？！；：、""''（）《》—…,.;:?!"\''


def to_pinyin(text: str) -> str:
    if not HAS_PYPINYIN:
        return text.lower().replace(' ', '')
    return ''.join(lazy_pinyin(text)).lower().replace(' ', '')


def num_ts(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def norm_topic(s: str) -> str:
    s = (s or '').strip()
    s = re.sub(r'[\s\-_：:、，。,.]+', '', s).lower()
    return s


def extract_kws_qa(q: dict):
    kws = []
    for k in ('A', 'B', 'C', 'D'):
        v = q.get(k)
        if isinstance(v, str) and len(v.strip()) >= 2:
            kws.append(v.strip())
    cleaned = (q.get('题干') or '')
    for p in PUNCT:
        cleaned = cleaned.replace(p, ' ')
    for frag in cleaned.split(' '):
        frag = frag.strip()
        if len(frag) >= 6:
            kws.append(frag[:20])
    return list(dict.fromkeys(kws))[:12]


def extract_kws_lecture(title: str, board_text: str):
    kws = []
    for src in (title or '', board_text or ''):
        cleaned = src
        for p in PUNCT + '\n\r\t':
            cleaned = cleaned.replace(p, ' ')
        for frag in cleaned.split(' '):
            frag = frag.strip()
            if 2 <= len(frag) <= 18:
                kws.append(frag)
    return list(dict.fromkeys(kws))[:12]


def hits_in_window(window, kws):
    if not kws:
        return []
    kw_pys = [(kw, to_pinyin(kw)) for kw in kws]
    hits = []
    for seg in window:
        t = seg.get('t') or ''
        spy = to_pinyin(t)
        for kw, kpy in kw_pys:
            if (HAS_PYPINYIN and len(kpy) >= 4 and kpy in spy) or kw in t:
                hits.append(kw)
    return list(dict.fromkeys(hits))


def frame_file_of(fr: dict) -> str:
    return fr.get('帧文件') or fr.get('file') or fr.get('文件') or ''


def frame_ts_of(fr: dict):
    return num_ts(fr.get('时间戳') if '时间戳' in fr else fr.get('ts'))


def align_qa(r: Path, qf: Path):
    od, td, ad = out_dir(r), ts_dir(r), align_dir(r)
    ad.mkdir(parents=True, exist_ok=True)
    video = qf.name[:-len('_questions.json')]
    tf = td / f'{video}.json'
    if not tf.exists():
        print(f"SKIP [qa] {video[:48]}（无 ASR）", flush=True)
        return (video, 0, 0, 0)

    d = json.loads(qf.read_text(encoding='utf-8'))
    segs = sorted(json.loads(tf.read_text(encoding='utf-8')), key=lambda s: s['s'])
    video_end = segs[-1]['e'] if segs else 0

    order, by_no = [], {}
    for fr in d.get('帧识别') or []:
        rec = rec_of(fr)
        num = rec.get('题号')
        if not rec.get('是否有题目') or num is None:
            continue
        if num not in by_no:
            by_no[num] = []
            order.append(num)
        by_no[num].append(fr)
    groups = [[n, by_no[n]] for n in order]

    def t_of(g):
        xs = [frame_ts_of(f) for f in g]
        return [x for x in xs if x is not None] or [None]

    def pick_best_frame(frs):
        best_fn, best_score = '', (-1, -1)
        for f in frs:
            rc = rec_of(f)
            filled = sum(1 for k in 'ABCD' if (rc.get(k) or '').strip())
            sc = (filled, len(rc.get('题干') or ''))
            if sc > best_score:
                best_score = sc
                best_fn = frame_file_of(f)
        return best_fn

    out_qs, n_win = [], 0
    for gi, (num, frs) in enumerate(groups):
        q = rec_of(frs[0])
        ts = [x for x in t_of(frs) if x is not None]
        t0, t1 = (min(ts), max(ts)) if ts else (0, 0)
        prev_t1 = max(t_of(groups[gi - 1][1])) if gi > 0 else None
        next_t0 = min(t_of(groups[gi + 1][1])) if gi + 1 < len(groups) else None
        w_start = (prev_t1 + t0) / 2 if prev_t1 is not None else max(0, t0 - 5)
        w_end = (t1 + next_t0) / 2 if next_t0 is not None else min(t1 + 30, video_end)
        window = [s for s in segs if s['e'] > w_start and s['s'] < w_end]
        hits = hits_in_window(window, extract_kws_qa(q)) if window else []
        n_win += 1 if window else 0
        out_qs.append({
            '题号': num,
            '题干': q.get('题干'),
            'A': q.get('A'), 'B': q.get('B'), 'C': q.get('C'), 'D': q.get('D'),
            '关键帧': pick_best_frame(frs),
            '帧起ts': t0, '帧止ts': t1,
            '备注': q.get('备注'),
            '窗口': {'起': round(w_start, 2), '止': round(w_end, 2)},
            '命中词': hits,
            '片段': [{'s': round(s['s'], 2), 'e': round(s['e'], 2), 't': s['t']} for s in window],
        })

    (ad / f'{video}.json').write_text(
        json.dumps({'视频名': video, '模式': 'qa', '题目数': len(out_qs),
                    '有讲解窗口': n_win, '题目': out_qs},
                   ensure_ascii=False, indent=1),
        encoding='utf-8',
    )
    return (video, n_win, len(out_qs), sum(1 for x in out_qs if x['命中词']))


def align_lecture(r: Path, vf: Path):
    td, ad = ts_dir(r), lecture_align_dir(r)
    ad.mkdir(parents=True, exist_ok=True)
    video = vf.name[:-len('_vision.json')]
    tf = td / f'{video}.json'
    if not tf.exists():
        print(f"SKIP [lecture] {video[:48]}（无 ASR）", flush=True)
        return (video, 0, 0, 0)

    d = json.loads(vf.read_text(encoding='utf-8'))
    segs = sorted(json.loads(tf.read_text(encoding='utf-8')), key=lambda s: s['s'])
    video_end = segs[-1]['e'] if segs else 0

    # 过滤掉无板书/无PPT/纯过渡帧；相邻相同主题自动合并为一个内容块
    groups = []
    for fr in d.get('帧识别') or []:
        rec = rec_of(fr)
        has_content = rec.get('有有效画面')
        if has_content is None:
            has_content = bool((rec.get('画面标题') or rec.get('板书与PPT原文') or rec.get('正文') or '').strip())
        if not has_content:
            continue
        title = (rec.get('画面标题') or rec.get('主题') or '').strip()
        tkey = norm_topic(title)
        if groups and tkey and groups[-1]['tkey'] == tkey:
            groups[-1]['frames'].append(fr)
        else:
            groups.append({'tkey': tkey, 'title': title, 'frames': [fr]})

    def t_of(frs):
        xs = [frame_ts_of(f) for f in frs]
        return [x for x in xs if x is not None] or [0.0]

    def pick_best(frs):
        best_fr = frs[len(frs) // 2]
        best_len = -1
        for f in frs:
            rc = rec_of(f)
            txt = (rc.get('板书与PPT原文') or rc.get('正文') or '').strip()
            if len(txt) > best_len:
                best_len = len(txt)
                best_fr = f
        return best_fr

    out_secs, n_win = [], 0
    for gi, grp in enumerate(groups):
        frs = grp['frames']
        best_fr = pick_best(frs)
        rc = rec_of(best_fr)
        title = grp['title'] or (rc.get('画面标题') or f'第 {gi + 1} 节').strip()
        board = (rc.get('板书与PPT原文') or rc.get('正文') or '').strip()
        visual_type = (rc.get('画面类型') or '板书/PPT').strip()
        has_diagram = bool(rc.get('包含图表', False))
        note = (rc.get('备注') or '').strip()

        ts = t_of(frs)
        t0, t1 = min(ts), max(ts)
        prev_t1 = max(t_of(groups[gi - 1]['frames'])) if gi > 0 else None
        next_t0 = min(t_of(groups[gi + 1]['frames'])) if gi + 1 < len(groups) else None
        w_start = (prev_t1 + t0) / 2 if prev_t1 is not None else max(0, t0 - 5)
        w_end = (t1 + next_t0) / 2 if next_t0 is not None else min(t1 + 30, video_end)
        window = [s for s in segs if s['e'] > w_start and s['s'] < w_end]
        hits = hits_in_window(window, extract_kws_lecture(title, board)) if window else []
        n_win += 1 if window else 0

        out_secs.append({
            '节号': gi + 1,
            '画面标题': title,
            '画面类型': visual_type,
            '包含图表': has_diagram,
            '关键帧': frame_file_of(best_fr),
            '全部帧': [frame_file_of(f) for f in frs if frame_file_of(f)],
            '板书与PPT原文': board,
            '备注': note,
            '帧起ts': t0,
            '帧止ts': t1,
            '窗口': {'起': round(w_start, 2), '止': round(w_end, 2)},
            '命中词': hits,
            '片段': [{'s': round(s['s'], 2), 'e': round(s['e'], 2), 't': s['t']} for s in window],
        })

    (ad / f'{video}.json').write_text(
        json.dumps({'视频名': video, '模式': 'lecture', '章节数': len(out_secs),
                    '有讲解窗口': n_win, '章节': out_secs},
                   ensure_ascii=False, indent=1),
        encoding='utf-8',
    )
    return (video, n_win, len(out_secs), sum(1 for x in out_secs if x['命中词']))


def main():
    ap = argparse.ArgumentParser()
    add_root(ap)
    add_mode(ap, default='auto')
    args = ap.parse_args()

    r = root_of(args)
    od = out_dir(r)
    if not HAS_PYPINYIN:
        print('提示：未安装 pypinyin，已自动降级为原文子串匹配（不影响中点切窗对齐）', flush=True)

    lec_files = sorted(od.glob('*_vision.json')) if args.mode in ('auto', 'lecture') else []
    qa_files = sorted(od.glob('*_questions.json')) if args.mode in ('auto', 'qa') else []

    if lec_files:
        stats = [align_lecture(r, vf) for vf in lec_files]
        tot = sum(s[2] for s in stats)
        tot_w = sum(s[1] for s in stats)
        tot_h = sum(s[3] for s in stats)
        print(f"[lecture] 视频 {len(stats)} 个，总章节/画面块 {tot}，有讲解窗口 {tot_w} ({tot_w*100//max(tot,1)}%)，关键词命中 {tot_h}")

    if qa_files:
        stats = [align_qa(r, qf) for qf in qa_files]
        tot = sum(s[2] for s in stats)
        tot_w = sum(s[1] for s in stats)
        tot_h = sum(s[3] for s in stats)
        print(f"[qa] 视频 {len(stats)} 个，总题数 {tot}，有讲解窗口 {tot_w} ({tot_w*100//max(tot,1)}%)，关键词命中 {tot_h}")

    if not lec_files and not qa_files:
        print('未找到视觉识别合并结果（*_vision.json 或 *_questions.json），请先完成阶段 3~4。')


if __name__ == '__main__':
    main()
