#!/usr/bin/env python3
# Copyright (c) 2026 Doral · MIT · github.com/Doral2026/Doral-video-lecture-to-qa
__author__ = "Doral"
# -*- coding: utf-8 -*-
# Doral / 多乐 · 阶段1 ASR 转写
"""阶段1：ASR 语音转写（faster-whisper），带断点续跑与日志。

用法：
    python3 01_asr.py --root <工作区> [--workers 1] [--model medium]

输出 转写结果/timestamps/{视频名}.json：
    [{"s": 起, "e": 止, "t": "文本", "w": [{"w": "词", "s": 起}, ...]}, ...]
"""
import argparse, json, sys, time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import add_root, root_of, ts_dir


def main():
    ap = argparse.ArgumentParser()
    add_root(ap)
    ap.add_argument('--model', default='medium', help='small / medium / large-v3')
    ap.add_argument('--workers', type=int, default=1, help='并行进程数；CPU 场景建议 1~3')
    args = ap.parse_args()

    root = root_of(args)
    tdir = ts_dir(root); tdir.mkdir(parents=True, exist_ok=True)
    prog_f = root / 'asr_progress.json'
    log_f = root / 'asr_log.txt'
    progress = json.loads(prog_f.read_text()) if prog_f.exists() else {"done": [], "failed": []}
    done_set, failed_set = set(progress["done"]), set(progress["failed"])

    log = open(log_f, 'a', encoding='utf-8')
    def l(msg):
        line = f"[{datetime.now().strftime('%H:%M:%S')}] {msg}"
        print(line, flush=True); log.write(line + "\n"); log.flush()

    videos = sorted(root.glob('*.mp4'))
    todo = [v for v in videos if v.stem not in done_set]
    l(f"找到 {len(videos)} 个视频，待处理 {len(todo)}，已完成 {len(done_set)}")

    if not todo:
        l("无待处理视频"); log.close(); return

    from faster_whisper import WhisperModel
    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    l(f"模型 {args.model} 加载完成")

    ok = fail = 0
    for i, vp in enumerate(todo, 1):
        name = vp.stem
        try:
            segs, info = model.transcribe(str(vp), beam_size=5, vad_filter=True,
                                          word_timestamps=True)
            out = []
            for s in segs:
                e = {"s": round(float(s.start), 2), "e": round(float(s.end), 2), "t": s.text}
                if s.words:
                    e["w"] = [{"w": w.word, "s": round(float(w.start), 2)} for w in s.words]
                out.append(e)
            (tdir / f"{name}.json").write_text(
                json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
            ok += 1; done_set.add(name); progress["done"] = sorted(done_set)
            prog_f.write_text(json.dumps(progress, ensure_ascii=False), encoding='utf-8')
            l(f"[{i}/{len(todo)}] OK {name[:50]}  ({len(out)} 段)")
        except Exception as e:
            fail += 1; failed_set.add(name); progress["failed"] = sorted(failed_set)
            prog_f.write_text(json.dumps(progress, ensure_ascii=False), encoding='utf-8')
            l(f"[{i}/{len(todo)}] FAIL {name[:50]}: {e}")

    l(f"完成：成功 {ok} / 失败 {fail}")
    log.close()


if __name__ == '__main__':
    main()
