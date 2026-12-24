#!/usr/bin/env python3
# Copyright (c) 2026 Doral (多乐) · MIT · 蔡伦.skill (CaiLun)
__author__ = "Doral"
# -*- coding: utf-8 -*-
# 蔡伦.skill (CaiLun) · Step 0 环境、本地模型与工作区体检
"""Step 0：零依赖环境体检 + 本地 ASR 模型定位 + 工作区时长估算与试点推荐。

用法：
    python3 scripts/00_doctor.py [--root <工作区>]

检查：
- Python 版本与可执行路径
- ffmpeg / ffprobe 可用性与本机路径
- faster-whisper / pillow / pypinyin（可选）及本机安装位置
- 扫描本机已下载的 faster-whisper / Whisper 本地模型目录与体积
- 扫描工作区视频数量、现成 .srt/.vtt 字幕、总时长与推荐单集试点对象
"""
import argparse
import importlib.util
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import (
    add_root, root_of, find_videos, load_times, format_ts,
    ts_dir, out_dir, lecture_dir, parse_dir,
)


def pkg_info(name: str):
    spec = importlib.util.find_spec(name)
    if spec is None:
        return False, None
    origin = spec.origin or (spec.submodule_search_locations[0] if spec.submodule_search_locations else 'installed')
    return True, str(origin)


def check_bin(name: str):
    path = shutil.which(name)
    if not path:
        return False, None, f'未找到 {name}'
    try:
        r = subprocess.run([path, '-version'], capture_output=True, text=True, timeout=10)
        first = (r.stdout or '').splitlines()[0] if r.stdout else path
        return True, path, first
    except Exception as e:
        return True, path, str(e)


def dir_size_mb(p: Path) -> float:
    if p.is_file():
        return p.stat().st_size / (1024 * 1024)
    total = 0
    for f in p.rglob('*'):
        if f.is_file():
            try:
                total += f.stat().st_size
            except OSError:
                pass
    return total / (1024 * 1024)


def scan_local_asr_models():
    """扫描本机常见的 faster-whisper / HuggingFace / OpenAI Whisper 模型缓存路径。"""
    home = Path.home()
    hf_home = Path(os.environ.get('HF_HOME', home / '.cache' / 'huggingface'))
    candidates = [
        hf_home / 'hub',
        home / '.cache' / 'huggingface' / 'hub',
        home / '.cache' / 'faster-whisper',
        home / '.cache' / 'whisper',
        home / 'models',
    ]
    seen = set()
    found = []
    for base in candidates:
        base = base.resolve()
        if str(base) in seen or not base.exists():
            continue
        seen.add(str(base))
        for item in sorted(base.iterdir()):
            low = item.name.lower()
            if 'whisper' in low:
                # 若是 HF hub 目录，尝试定位 snapshots 里的具体模型目录
                target = item
                snaps = item / 'snapshots'
                if snaps.exists():
                    subs = [s for s in snaps.iterdir() if s.is_dir()]
                    if subs:
                        target = sorted(subs)[-1]
                found.append((item.name, target, dir_size_mb(target)))
    return found


def probe_duration(ffprobe_path: str, vpath: Path):
    if not ffprobe_path:
        return None
    try:
        r = subprocess.run(
            [ffprobe_path, '-v', 'error', '-show_entries', 'format=duration',
             '-of', 'default=noprint_wrappers=1:nokey=1', str(vpath)],
            capture_output=True, text=True, timeout=15,
        )
        return float(r.stdout.strip()) if r.returncode == 0 and r.stdout.strip() else None
    except Exception:
        return None


def find_sidecar_sub(vpath: Path):
    for ext in ('.srt', '.vtt', '.SRT', '.VTT'):
        cand = vpath.with_suffix(ext)
        if cand.exists():
            return cand
    return None


def detect_accel():
    try:
        import ctranslate2
        if ctranslate2.get_cuda_device_count() > 0:
            return 'CUDA GPU 可用（ASR 可自动走 GPU 加速）'
    except Exception:
        pass
    if platform.system() == 'Darwin' and platform.machine() == 'arm64':
        return 'Apple Silicon（CPU int8 运行稳定，推荐 --workers 2）'
    return f'{platform.system()} / {platform.machine()}（CPU int8 模式）'


def main():
    ap = argparse.ArgumentParser()
    add_root(ap)
    args = ap.parse_args()

    print('=== 蔡伦.skill (CaiLun) 环境与本地模型体检 ===')
    print(f'Python  : {sys.version.split()[0]} ({sys.executable})')
    print(f'硬件    : {detect_accel()}')

    missing_required = []

    ok_ff, ff_path, msg_ff = check_bin('ffmpeg')
    ok_fp, fp_path, _ = check_bin('ffprobe')
    print(f'ffmpeg  : {"OK" if ok_ff else "MISSING"} -> {ff_path or msg_ff}')
    if not ok_ff:
        missing_required.append('ffmpeg（macOS: brew install ffmpeg | Windows: winget install Gyan.FFmpeg | Ubuntu: sudo apt install ffmpeg）')

    for mod, pkg, req in [
        ('faster_whisper', 'faster-whisper', True),
        ('PIL', 'pillow', True),
        ('pypinyin', 'pypinyin', False),
    ]:
        ok, loc = pkg_info(mod)
        if ok:
            print(f'{pkg:15s}: OK -> {loc}')
        else:
            tag = 'MISSING [必需]' if req else '未安装 [可选，缺失自动降级]'
            print(f'{pkg:15s}: {tag}')
            if req:
                missing_required.append(f'pip install {pkg}')

    # 本地 ASR 模型扫描
    models = scan_local_asr_models()
    print('\n=== 本机已缓存 ASR 模型 ===')
    hf_ep = os.environ.get('HF_ENDPOINT')
    if hf_ep:
        print(f'  HF_ENDPOINT : {hf_ep}')
    if models:
        for mname, mpath, mb in models:
            print(f'  - {mname} ({mb:.0f} MB)\n    位置: {mpath}')
    else:
        print('  未在默认缓存目录检测到已下载的 Whisper 模型。')
        print('  首次运行 01_asr.py 时会自动下载 medium 模型（约 1.5 GB，保证中文清晰度）；')
        print('  国内网络若下载慢或超时，运行 01_asr.py 时加 --hf-endpoint <镜像地址> 或先设环境变量 HF_ENDPOINT；')
        print('  若已在其他目录存放本地模型，直接传 --model <本地模型目录路径> 即可离线复用。')

    if args.root:
        root = root_of(args)
        print(f'\n=== 工作区扫描：{root} ===')
        if not root.exists():
            print('警告：工作区目录不存在')
        else:
            videos = find_videos(root)
            total_mb = sum(p.stat().st_size for _, p in videos) / (1024 * 1024)
            sub_cnt = 0
            durations = []
            for k, p in videos:
                sub = find_sidecar_sub(p)
                if sub:
                    sub_cnt += 1
                dur = probe_duration(fp_path, p) if ok_fp else None
                durations.append((k, p, dur, sub))

            total_dur = sum(d for _, _, d, _ in durations if d)
            dur_str = f'，总时长约 {format_ts(total_dur)}' if total_dur > 0 else ''
            print(f'发现视频 : {len(videos)} 个（共 {total_mb:.1f} MB{dur_str}，其中自带 .srt/.vtt 字幕 {sub_cnt} 个）')
            for k, p, dur, sub in durations[:8]:
                dtxt = f' {format_ts(dur)}' if dur else ''
                stxt = f' [已有{sub.suffix}]' if sub else ''
                print(f'  - {k} ({p.suffix.lower()}{dtxt}){stxt}')
            if len(durations) > 8:
                print(f'  ……另有 {len(durations) - 8} 个')

            # 试点推荐（>2 个视频时推荐先跑最短的 1 集）
            if len(durations) > 2:
                sortable = [x for x in durations if x[2] is not None]
                pilot = min(sortable, key=lambda x: x[2]) if sortable else min(durations, key=lambda x: x[1].stat().st_size)
                print(f'试点建议 : 共 {len(durations)} 集，建议先用 --only "{pilot[0]}" 跑通 1 集出样稿确认，满意后再全量批量运行。')

            asr_done = len(list(ts_dir(root).glob('*.json'))) if ts_dir(root).exists() else 0
            times = load_times(root)
            vis_lec = len(list(out_dir(root).glob('*_vision.json'))) if out_dir(root).exists() else 0
            vis_qa = len(list(out_dir(root).glob('*_questions.json'))) if out_dir(root).exists() else 0
            lec_out = len(list(lecture_dir(root).glob('*.md'))) if lecture_dir(root).exists() else 0
            qa_out = len(list(parse_dir(root).glob('*.txt'))) if parse_dir(root).exists() else 0
            print(f'断点进度 : ASR={asr_done} | 抽帧={len(times)} | 视觉(课程={vis_lec}, 讲题={vis_qa}) | 成品(讲义={lec_out}, 题解={qa_out})')

    if missing_required:
        print('\n缺少必需依赖，按系统复制对应命令一键安装：')
        print('  [macOS]   brew install ffmpeg && pip3 install faster-whisper pillow')
        print('  [Windows] winget install Gyan.FFmpeg && pip install faster-whisper pillow')
        print('  [Linux]   sudo apt install -y ffmpeg && pip3 install faster-whisper pillow')
        sys.exit(1)

    print('\n体检通过，可以开始运行流水线。')


if __name__ == '__main__':
    main()
