#!/usr/bin/env python3
# Copyright (c) 2026 Doral · MIT · github.com/Doral2026/Doral-video-lecture-to-qa
__author__ = "Doral"
# -*- coding: utf-8 -*-
# Doral / 多乐 · 阶段2 抽帧去重（Doral 短路径兜底）
"""阶段2：ffmpeg 抽帧 + dhash 去重。

用法：
    python3 02_frames.py --root <工作区> [--fps 0.25] [--dry-run]

要点：
- 抽到【短临时目录】再复制进正式目录。ffmpeg 对过长的输出路径会报
  "does not contain an image sequence pattern" 并静默失败（一个帧都出不来），
  用 /tmp 下的短目录可稳定绕过。见 references/pitfalls.md。
- 时间戳 = ffmpeg 原始帧序号 × (1/fps)，不要用复制后的 qXXXX 编号推算。
- 去重后每组取中间帧；阈值 28（16x16 dhash）。

输出 转写结果/frames/{视频名}/qNNNN.png 与 转写结果/times.json
"""
import argparse, shutil, subprocess, sys, tempfile, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import add_root, root_of, frames_dir, load_times, save_times, dhash, hamming


def extract(vpath: Path, fps: str):
    """把帧抽到短临时目录，返回 [(原始帧号, Path, hash), ...]"""
    tmp = Path(tempfile.mkdtemp(prefix='fr_', dir='/tmp'))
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
                    items.append((int(f.stem[1:]), f, dhash(im)))
            except Exception:
                pass
        if not items:
            return None, 'no frames'
        return items, None
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    add_root(ap)
    ap.add_argument('--fps', default='0.25', help='每秒帧数，默认 0.25 = 每 4 秒一帧')
    args = ap.parse_args()

    root = root_of(args)
    out = frames_dir(root); out.mkdir(parents=True, exist_ok=True)
    times = load_times(root)
    step = round(1 / float(args.fps))

    videos = sorted(root.glob('*.mp4'))
    print(f"总视频 {len(videos)}，已有帧 {len(times)}", flush=True)

    for i, vp in enumerate(videos, 1):
        name = vp.stem
        if len(times.get(name, {})) > 50:
            print(f"[{i}/{len(videos)}] SKIP {name[:48]}", flush=True)
            continue
        t0 = time.time()
        items, err = extract(vp, args.fps)
        if err:
            print(f"[{i}/{len(videos)}] FAIL {name[:48]}: {err}", flush=True)
            continue
        # dhash 分组（相邻相似即同组）
        groups, cur = [], [items[0]]
        for k in range(1, len(items)):
            if hamming(items[k - 1][2], items[k][2]) < 28:
                cur.append(items[k])
            else:
                groups.append(cur); cur = [items[k]]
        groups.append(cur)

        d = out / name; d.mkdir(exist_ok=True)
        tm = {}
        for g in groups:
            num, mid, _ = g[len(g) // 2]
            new = f"q{len(tm) + 1:04d}.png"
            shutil.copy2(mid, d / new)
            tm[new] = num * step          # 原始帧序号 × 步长 = 视频时间(秒)
        times[name] = tm
        save_times(root, times)
        print(f"[{i}/{len(videos)}] OK {name[:48]}  {len(tm)} 帧 ({time.time()-t0:.1f}s)",
              flush=True)

    print(f"\n完成，times.json 共 {len(times)} 个视频", flush=True)


if __name__ == '__main__':
    main()
