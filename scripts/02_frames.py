#!/usr/bin/env python3
# Copyright (c) 2026 Doral (多乐) · MIT · 蔡伦.skill (CaiLun)
__author__ = "Doral"
# -*- coding: utf-8 -*-
# 蔡伦.skill (CaiLun) · 阶段2 抽帧去重（防走动遮挡碎片 + 靠后完整板书选帧 + 单集试点）
"""阶段2：ffmpeg 抽帧 + dhash 哈希去重。

用法：
    python3 scripts/02_frames.py --root <工作区> [--fps 0.25] [--threshold 28] [--min-stay 2] [--only <视频名>]

优化特性：
- 跨平台短临时目录（兼容 macOS / Linux / Windows，绕过 ffmpeg 长路径报错）
- 真实 JPEG 落盘（qNNNN.jpg）
- 线下黑板防走动遮挡：--min-stay 默认 2（仅闪过 1 帧的老师走动遮挡自动忽略；若整片无停留组则自动退回不过滤）
- 靠后 70% 位置选帧：老师通常先写黑板再讲完，取停留区间 70% 处的帧板书更完整
- 支持 --only <视频名> 单集试点与短视频断点跳过

输出 转写结果/frames/{视频名}/qNNNN.jpg 与 转写结果/times.json
"""
import argparse
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import add_root, root_of, frames_dir, load_times, save_times, dhash, hamming, find_videos


def extract(vpath: Path, fps: str, roi: str = 'full'):
    """把帧抽到系统短临时目录，返回 [(原始帧号, Path, hash), ...]"""
    tmp = Path(tempfile.mkdtemp(prefix='cailun_fr_'))
    try:
        r = subprocess.run(
            ['ffmpeg', '-y', '-i', str(vpath), '-vf', f'fps={fps}', '-q:v', '3',
             str(tmp / 'f%06d.jpg')],
            capture_output=True, timeout=1800)
        if r.returncode != 0:
            return None, f"ffmpeg: {r.stderr.decode(errors='replace')[-200:]}"
        from PIL import Image
        items = []
        for f in sorted(tmp.glob('f*.jpg')):
            try:
                with Image.open(f) as im:
                    target = im
                    if roi == 'center':
                        w, h = im.size
                        # 仅取画面中心 60% 区域算 dhash，过滤教室边缘观众走动与人头晃动
                        target = im.crop((int(w * 0.2), int(h * 0.2), int(w * 0.8), int(h * 0.8)))
                    items.append((int(f.stem[1:]), f, dhash(target)))
            except Exception:
                pass
        if not items:
            return None, 'no frames'
        return items, None
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def has_cached_frames(out_root: Path, name: str, times: dict) -> bool:
    tm = times.get(name)
    if not tm:
        return False
    d = out_root / name
    if not d.exists():
        return False
    first_fn = next(iter(tm.keys()), None)
    return bool(first_fn and (d / first_fn).exists())


def main():
    ap = argparse.ArgumentParser()
    add_root(ap)
    ap.add_argument('--fps', default='0.25', help='每秒帧数，默认 0.25 = 每 4 秒一帧')
    ap.add_argument('--threshold', type=int, default=28, help='16x16 dhash 汉明距阈值，默认 28（越小越敏感）')
    ap.add_argument('--min-stay', type=int, default=2, help='过滤短时走动遮挡：至少连续停留几帧才算有效画面（默认 2，约 8 秒；1 表示不过滤）')
    ap.add_argument('--roi', choices=['full', 'center'], default='full', help='哈希比对区域：full=全画面（默认，适合录屏PPT）；center=中心60%%区域（适合线下实拍防边缘人头晃动）')
    ap.add_argument('--only', help='单集试点：仅处理指定视频名（支持片段匹配）')
    ap.add_argument('--force', action='store_true', help='忽略缓存重新抽帧')
    args = ap.parse_args()

    root = root_of(args)
    out = frames_dir(root)
    out.mkdir(parents=True, exist_ok=True)
    times = load_times(root)
    step = round(1 / float(args.fps), 3)

    videos = find_videos(root)
    if args.only:
        videos = [(n, p) for n, p in videos if args.only in n]
        print(f"单集试点过滤 --only '{args.only}' -> 匹配 {len(videos)} 个视频", flush=True)
    print(f"总视频 {len(videos)}，已有缓存 {len(times)}，哈希区域={args.roi}", flush=True)

    for i, (name, vp) in enumerate(videos, 1):
        if not args.force and has_cached_frames(out, name, times):
            print(f"[{i}/{len(videos)}] SKIP {name[:48]} ({len(times[name])} 帧)", flush=True)
            continue
        t0 = time.time()
        items, err = extract(vp, args.fps, roi=args.roi)
        if err:
            print(f"[{i}/{len(videos)}] FAIL {name[:48]}: {err}", flush=True)
            continue

        # dhash 分组（相邻相似即同组，砍掉静态重复画面）
        groups, cur = [], [items[0]]
        for k in range(1, len(items)):
            if hamming(items[k - 1][2], items[k][2]) < args.threshold:
                cur.append(items[k])
            else:
                groups.append(cur)
                cur = [items[k]]
        groups.append(cur)

        # 过滤仅闪过 1 帧的老师走动/遮挡碎片（若过滤完为空则自动保留全部）
        if args.min_stay > 1:
            stable = [g for g in groups if len(g) >= args.min_stay]
            if stable:
                groups = stable

        # 二次去重：若老师走开后画面回到与上一保留帧完全相同的板书，跳过重复
        dedup_groups = []
        last_kept_hash = None
        for g in groups:
            # 取停留区间 70% 处的帧（老师先写后讲，靠后帧板书最完整）
            pick_idx = min(len(g) - 1, int(len(g) * 0.7))
            h = g[pick_idx][2]
            if last_kept_hash is not None and hamming(last_kept_hash, h) < args.threshold:
                continue
            dedup_groups.append((g, pick_idx))
            last_kept_hash = h

        d = out / name
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True, exist_ok=True)

        tm = {}
        for g, pick_idx in dedup_groups:
            num, chosen, _ = g[pick_idx]
            new = f"q{len(tm) + 1:04d}.jpg"
            shutil.copy2(chosen, d / new)
            tm[new] = round(num * step, 2)
        times[name] = tm
        save_times(root, times)
        ratio = (1 - len(tm) / max(len(items), 1)) * 100
        print(
            f"[{i}/{len(videos)}] OK {name[:48]}  {len(items)}->{len(tm)} 帧 (去重 {ratio:.0f}%, {time.time()-t0:.1f}s)",
            flush=True,
        )

    print(f"\n完成，times.json 共 {len(times)} 个视频", flush=True)


if __name__ == '__main__':
    main()
