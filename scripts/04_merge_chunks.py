#!/usr/bin/env python3
# Copyright (c) 2026 Doral (多乐) · MIT · 蔡伦.skill (CaiLun)
__author__ = "Doral"
# -*- coding: utf-8 -*-
# 蔡伦.skill (CaiLun) · 阶段4 合并视觉分片（双模式）
"""阶段4：把视觉分片结果合并成 {视频名}_vision.json（课程模式）或 {视频名}_questions.json（讲题模式）。

用法：
    python3 scripts/04_merge_chunks.py --root <工作区> [--mode auto|lecture|qa]

校验规则（必须严格）：每个分片的回写条数 == 该分片声明的帧数。
任一分片缺条/多条/文件缺失，该视频判失败且不产出合并文件。
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import add_root, add_mode, root_of, out_dir, task_dir


def main():
    ap = argparse.ArgumentParser()
    add_root(ap)
    add_mode(ap, default='auto')
    args = ap.parse_args()

    r = root_of(args)
    td, od = task_dir(r), out_dir(r)
    od.mkdir(parents=True, exist_ok=True)

    groups = {}
    modes = {}
    for tf in sorted(td.glob('task_*.json')):
        m = re.search(r'task_(\d+)\.json$', tf.name)
        if not m:
            continue
        tid = int(m.group(1))
        t = json.loads(tf.read_text(encoding='utf-8'))
        video = t.get('video')
        if not video:
            continue
        groups.setdefault(video, []).append((tid, t))
        if t.get('mode'):
            modes[video] = t['mode']

    print(f"共 {len(groups)} 个视频，{sum(len(v) for v in groups.values())} 个分片", flush=True)

    ok, fail = 0, []
    for video, items in groups.items():
        items.sort(key=lambda x: x[0])
        vmode = modes.get(video, 'qa') if args.mode == 'auto' else args.mode
        frames_all, expected_total, error = [], 0, None
        for tid, t in items:
            cf = od / f'_chunk_{tid:04d}.json'
            if not cf.exists():
                cf = od / f'_chunk_{tid}.json'
            expected_total += len(t.get('frames') or [])
            try:
                d = json.loads(cf.read_text(encoding='utf-8'))
                recs = d.get('帧识别') if isinstance(d, dict) else None
                if recs is None and isinstance(d, list):
                    recs = d
                frames_all.extend(recs or [])
            except Exception as e:
                error = f'task_{tid}: {e}'
                break
        if error or len(frames_all) != expected_total:
            fail.append(f'{video}: error={error} got={len(frames_all)} expect={expected_total}')
            continue
        suffix = '_vision.json' if vmode == 'lecture' else '_questions.json'
        (od / f'{video}{suffix}').write_text(
            json.dumps({'视频名': video, '模式': vmode, '帧识别': frames_all},
                       ensure_ascii=False, indent=2),
            encoding='utf-8',
        )
        ok += 1
        print(f"OK [{vmode}] {video[:48]}: {len(frames_all)} 帧", flush=True)

    print(f"\n合并完成 {ok}/{len(groups)}", flush=True)
    for f in fail:
        print("  失败:", f)
    if fail:
        sys.exit(1)


if __name__ == '__main__':
    main()
