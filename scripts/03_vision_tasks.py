#!/usr/bin/env python3
# Copyright (c) 2026 Doral (多乐) · MIT · 蔡伦.skill (CaiLun)
__author__ = "Doral"
# -*- coding: utf-8 -*-
# 蔡伦.skill (CaiLun) · 阶段3 视觉分片任务（双模式）
"""阶段3：把每个视频的关键帧切成视觉识别分片任务。

用法：
    python3 scripts/03_vision_tasks.py --root <工作区> [--mode lecture|qa] [--size 60] [--start-id 1]

分片任务写 视觉识别任务/task_NNNN.json，含 mode / video / frame_dir / frames，
供子智能体或单 Agent 串行领取（见 references/subagent-prompts.md）。
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import add_root, add_mode, root_of, frames_dir, out_dir, load_times, task_dir, find_videos


def main():
    ap = argparse.ArgumentParser()
    add_root(ap)
    add_mode(ap, default='lecture')
    ap.add_argument('--size', type=int, default=60, help='每片最多帧数')
    ap.add_argument('--start-id', type=int, default=1, help='起始任务号（续号用）')
    args = ap.parse_args()

    mode = 'lecture' if args.mode == 'auto' else args.mode
    r = root_of(args)
    td = task_dir(r)
    td.mkdir(parents=True, exist_ok=True)
    times = load_times(r)

    suffix = '_vision.json' if mode == 'lecture' else '_questions.json'
    done = {p.name[:-len(suffix)] for p in out_dir(r).glob(f'*{suffix}')} if out_dir(r).exists() else set()

    videos = [name for name, _ in find_videos(r) if name not in done]
    # 若工作区只有抽帧缓存没有源视频（例如只拷了中间结果），也兼容从 times.json 发现
    if not videos and times:
        videos = [name for name in sorted(times.keys()) if name not in done]

    print(f"[{mode}] 待视觉识别 {len(videos)} 个视频", flush=True)

    tid = args.start_id
    for name in videos:
        tm = times.get(name) or {}
        fd = frames_dir(r) / name
        files = sorted(((ts, fn) for fn, ts in tm.items() if (fd / fn).exists()))
        if not files:
            print(f"SKIP {name[:48]}（无帧）", flush=True)
            continue
        rel_fdir = str(fd.relative_to(r))
        for i in range(0, len(files), args.size):
            part = files[i:i + args.size]
            task = {
                'task_id': tid,
                'mode': mode,
                'video': name,
                'frame_dir': rel_fdir,
                'frames': [{'file': fn, 'ts': ts} for ts, fn in part],
            }
            (td / f'task_{tid:04d}.json').write_text(
                json.dumps(task, ensure_ascii=False, indent=2), encoding='utf-8')
            tid += 1
        chunks = (len(files) + args.size - 1) // args.size
        print(f"{name[:48]} -> {chunks} 片 ({len(files)} 帧)", flush=True)

    if tid == args.start_id:
        print("\n未生成新分片（全部已完成或无帧）", flush=True)
    else:
        print(f"\n生成 {tid - args.start_id} 个分片（task_{args.start_id:04d} ~ task_{tid-1:04d}）", flush=True)


if __name__ == '__main__':
    main()
