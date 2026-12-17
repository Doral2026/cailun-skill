#!/usr/bin/env python3
# Copyright (c) 2026 Doral · MIT · github.com/Doral2026/Doral-video-lecture-to-qa
__author__ = "Doral"
# -*- coding: utf-8 -*-
# Doral / 多乐 · 阶段3 视觉分片任务
"""阶段3：把每个视频的关键帧切成"视觉识别分片任务"。

用法：
    python3 03_vision_tasks.py --root <工作区> [--size 60] [--start-id 1]

分片任务写 视觉识别任务/task_NNNN.json，供子智能体领取（见 references/subagent-prompts.md）。
已有 {视频名}_questions.json 的视频直接跳过——重跑不会重复消耗视觉调用。
"""
import argparse, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import (add_root, root_of, ts_dir, frames_dir, out_dir,
                    load_times, task_dir)


def main():
    ap = argparse.ArgumentParser()
    add_root(ap)
    ap.add_argument('--size', type=int, default=60, help='每片最多帧数')
    ap.add_argument('--start-id', type=int, default=1, help='起始任务号（续号用）')
    args = ap.parse_args()

    r = root_of(args)
    td = task_dir(r); td.mkdir(parents=True, exist_ok=True)
    times = load_times(r)

    # 已完成的视频跳过
    done = {p.name[:-len('_questions.json')]
            for p in out_dir(r).glob('*_questions.json')}
    videos = [v.stem for v in sorted(r.glob('*.mp4')) if v.stem not in done]
    print(f"待视觉识别 {len(videos)} 个视频", flush=True)

    tid = args.start_id
    for name in videos:
        tm = times.get(name) or {}
        # 只取真实存在的帧，按时间戳排序
        fd = frames_dir(r) / name
        files = sorted(((ts, fn) for fn, ts in tm.items() if (fd / fn).exists()))
        if not files:
            print(f"SKIP {name[:48]}（无帧）", flush=True)
            continue
        for i in range(0, len(files), args.size):
            part = files[i:i + args.size]
            task = {
                'task_id': tid,
                'video': name,
                'frames': [{'文件': fn, '时间戳': ts} for ts, fn in part],
            }
            (td / f'task_{tid:04d}.json').write_text(
                json.dumps(task, ensure_ascii=False, indent=2), encoding='utf-8')
            tid += 1
        print(f"{name[:48]} -> {(len(files) + args.size - 1)//args.size} 片", flush=True)

    print(f"\n生成 {tid - args.start_id} 个分片（task_{args.start_id:04d} ~ task_{tid-1:04d}）",
          flush=True)


if __name__ == '__main__':
    main()
