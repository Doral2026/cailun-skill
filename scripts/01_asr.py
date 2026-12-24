#!/usr/bin/env python3
# Copyright (c) 2026 Doral (多乐) · MIT · 蔡伦.skill (CaiLun)
__author__ = "Doral"
# -*- coding: utf-8 -*-
# 蔡伦.skill (CaiLun) · 阶段1 ASR 语音转写（支持本机模型路径 + 现成 SRT/VTT 秒导入 + 单集试点）
"""阶段1：ASR 语音转写（faster-whisper），默认使用 medium 模型保证中文清晰度。

用法：
    python3 scripts/01_asr.py --root <工作区> [--model medium|<本地模型路径>] [--workers 1] [--only <视频名>]

特性：
- 优先检测同目录同名 .srt / .vtt 字幕（如剪映导出），存在则 0.1 秒导入跳过 ASR（可加 --ignore-srt 强制重跑）
- 默认锁定 medium 模型保证清晰度（不建议降到 tiny/base 导致同音错字过多）
- 支持直接指定本机已下载模型目录路径，避免重复下载
- 支持 --only <视频名> 单集试点
- 断点续跑（asr_progress.json），自动探测 CUDA / CPU
"""
import argparse
import concurrent.futures
import json
import re
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import add_root, root_of, ts_dir, find_videos


def parse_ts_sec(ts_str: str) -> float:
    ts_str = ts_str.strip().replace(',', '.')
    parts = ts_str.split(':')
    if len(parts) == 3:
        return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
    if len(parts) == 2:
        return int(parts[0]) * 60 + float(parts[1])
    return float(parts[0])


def parse_subtitle_file(sub_path: Path):
    """解析 .srt / .vtt 为标准 timestamps 段数组。"""
    text = sub_path.read_text(encoding='utf-8-sig', errors='replace')
    blocks = re.split(r'\r?\n\s*\r?\n', text.strip())
    out = []
    time_re = re.compile(r'(\d{1,2}:\d{2}(?::\d{2})?[.,]\d{1,3})\s*-->\s*(\d{1,2}:\d{2}(?::\d{2})?[.,]\d{1,3})')
    for blk in blocks:
        lines = [ln.strip() for ln in blk.splitlines() if ln.strip()]
        if not lines or lines[0].upper().startswith('WEBVTT'):
            continue
        t_idx = next((i for i, ln in enumerate(lines) if time_re.search(ln)), None)
        if t_idx is None:
            continue
        m = time_re.search(lines[t_idx])
        body = ' '.join(lines[t_idx + 1:])
        body = re.sub(r'<[^>]+>', '', body).strip()
        if not body:
            continue
        out.append({
            's': round(parse_ts_sec(m.group(1)), 2),
            'e': round(parse_ts_sec(m.group(2)), 2),
            't': body,
        })
    return out


def find_sidecar_sub(vpath: Path):
    for ext in ('.srt', '.vtt', '.SRT', '.VTT'):
        cand = vpath.with_suffix(ext)
        if cand.exists():
            return cand
    return None


def resolve_device(device_arg: str):
    if device_arg != 'auto':
        return device_arg, ('float16' if device_arg == 'cuda' else 'int8')
    try:
        import ctranslate2
        if ctranslate2.get_cuda_device_count() > 0:
            return 'cuda', 'float16'
    except Exception:
        pass
    return 'cpu', 'int8'


_WORKER_MODEL = None


def _init_worker(model_name: str, device: str, compute_type: str):
    global _WORKER_MODEL
    from faster_whisper import WhisperModel
    _WORKER_MODEL = WhisperModel(model_name, device=device, compute_type=compute_type)


def _transcribe_one(task):
    name, vpath_str, out_path_str, language = task
    try:
        kwargs = dict(beam_size=5, vad_filter=True, word_timestamps=True)
        if language and language != 'auto':
            kwargs['language'] = language
        segs, _info = _WORKER_MODEL.transcribe(vpath_str, **kwargs)
        out = []
        for s in segs:
            e = {"s": round(float(s.start), 2), "e": round(float(s.end), 2), "t": s.text}
            if s.words:
                e["w"] = [{"w": w.word, "s": round(float(w.start), 2)} for w in s.words]
            out.append(e)
        Path(out_path_str).write_text(
            json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
        return name, True, len(out), None
    except Exception as e:
        return name, False, 0, str(e)


def main():
    ap = argparse.ArgumentParser()
    add_root(ap)
    ap.add_argument('--model', default='medium', help='模型名或本机模型目录路径（默认 medium，保证中文清晰度；可选 large-v3）')
    ap.add_argument('--workers', type=int, default=1, help='并行进程数（CPU 建议 1~2；GPU 建议 1）')
    ap.add_argument('--device', choices=['auto', 'cpu', 'cuda'], default='auto', help='推理设备')
    ap.add_argument('--language', default='zh', help='语言代码，默认 zh；多语/英文课可填 auto 或 en')
    ap.add_argument('--only', help='单集试点：仅处理指定视频名（支持片段匹配）')
    ap.add_argument('--hf-endpoint', help='可选：指定 HuggingFace 模型下载镜像地址（设置 HF_ENDPOINT，解决国内网络下载超时）')
    ap.add_argument('--ignore-srt', action='store_true', help='忽略同目录 .srt/.vtt，强制用本地 ASR 重新转写')
    ap.add_argument('--force', action='store_true', help='忽略断点重跑')
    args = ap.parse_args()

    if args.hf_endpoint:
        import os
        os.environ['HF_ENDPOINT'] = args.hf_endpoint.strip()

    root = root_of(args)
    tdir = ts_dir(root)
    tdir.mkdir(parents=True, exist_ok=True)
    prog_f = root / 'asr_progress.json'
    log_f = root / 'asr_log.txt'
    progress = json.loads(prog_f.read_text(encoding='utf-8')) if prog_f.exists() else {"done": [], "failed": []}
    done_set = set() if args.force else set(progress.get("done", []))
    failed_set = set(progress.get("failed", []))

    log = open(log_f, 'a', encoding='utf-8')

    def log_line(msg: str):
        line = f"[{datetime.now().strftime('%H:%M:%S')}] {msg}"
        print(line, flush=True)
        log.write(line + "\n")
        log.flush()

    videos = find_videos(root)
    if args.only:
        videos = [(n, p) for n, p in videos if args.only in n]
        log_line(f"单集试点过滤 --only '{args.only}' -> 匹配 {len(videos)} 个视频")

    todo = [
        (name, vp) for name, vp in videos
        if name not in done_set or not (tdir / f"{name}.json").exists()
    ]
    log_line(f"找到 {len(videos)} 个视频，待处理 {len(todo)}，已完成 {len(videos) - len(todo)}")

    if not todo:
        log_line("无待处理视频")
        log.close()
        return

    # 优先导入现成 .srt/.vtt（如剪映导出），剩余走本地 ASR
    asr_todo = []
    ok = fail = 0
    for name, vp in todo:
        sub = None if args.ignore_srt else find_sidecar_sub(vp)
        if sub:
            try:
                segs = parse_subtitle_file(sub)
                if segs:
                    (tdir / f"{name}.json").write_text(
                        json.dumps(segs, ensure_ascii=False, indent=2), encoding='utf-8')
                    ok += 1
                    done_set.add(name)
                    failed_set.discard(name)
                    progress["done"] = sorted(done_set)
                    progress["failed"] = sorted(failed_set)
                    prog_f.write_text(json.dumps(progress, ensure_ascii=False, indent=2), encoding='utf-8')
                    log_line(f"[SRT秒导] OK {name[:50]} <- {sub.name} ({len(segs)} 段)")
                    continue
            except Exception as e:
                log_line(f"[SRT解析失败，回退ASR] {sub.name}: {e}")
        asr_todo.append((name, vp))

    if not asr_todo:
        log_line(f"全部通过现成字幕导入完成：成功 {ok}")
        log.close()
        return

    device, compute_type = resolve_device(args.device)
    workers = max(1, min(args.workers, len(asr_todo)))
    if device == 'cuda' and workers > 1:
        log_line("检测到 CUDA GPU，自动将 workers 调整为 1")
        workers = 1

    log_line(f"加载本地 faster-whisper 模型={args.model} device={device} compute_type={compute_type} workers={workers}")
    tasks = [(name, str(vp), str(tdir / f"{name}.json"), args.language) for name, vp in asr_todo]

    def record_result(idx, name, success, seg_cnt, err):
        nonlocal ok, fail
        if success:
            ok += 1
            done_set.add(name)
            failed_set.discard(name)
            log_line(f"[{idx}/{len(tasks)}] OK {name[:50]} ({seg_cnt} 段)")
        else:
            fail += 1
            failed_set.add(name)
            log_line(f"[{idx}/{len(tasks)}] FAIL {name[:50]}: {err}")
        progress["done"] = sorted(done_set)
        progress["failed"] = sorted(failed_set)
        prog_f.write_text(json.dumps(progress, ensure_ascii=False, indent=2), encoding='utf-8')

    if workers == 1:
        _init_worker(args.model, device, compute_type)
        for idx, t in enumerate(tasks, 1):
            record_result(idx, *_transcribe_one(t))
    else:
        with concurrent.futures.ProcessPoolExecutor(
            max_workers=workers,
            initializer=_init_worker,
            initargs=(args.model, device, compute_type),
        ) as ex:
            for idx, res in enumerate(ex.map(_transcribe_one, tasks), 1):
                record_result(idx, *res)

    log_line(f"完成：成功 {ok} / 失败 {fail}")
    log.close()


if __name__ == '__main__':
    main()
