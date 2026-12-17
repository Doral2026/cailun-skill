#!/usr/bin/env python3
# Copyright (c) 2026 Doral · MIT · github.com/Doral2026/Doral-video-lecture-to-qa
__author__ = "Doral"
# -*- coding: utf-8 -*-
# Doral / 多乐 · 阶段4 合并视觉分片
"""阶段4：把子智能体回写的分片结果合并成 {视频名}_questions.json。

用法：
    python3 04_merge_chunks.py --root <工作区>

校验规则（必须严格）：每个分片的回写条数 == 该分片声明的帧数。
任一分片缺条/多条/文件缺失，该视频判失败且【不产出】questions 文件——
带着残缺数据往下走，错的是成品，不是这行日志。
"""
import argparse, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import add_root, root_of, out_dir, task_dir


def main():
    ap = argparse.ArgumentParser()
    add_root(ap)
    args = ap.parse_args()

    r = root_of(args)
    td, od = task_dir(r), out_dir(r)
    od.mkdir(parents=True, exist_ok=True)

    groups = {}
    for tf in sorted(td.glob('task_*.json')):
        m = re.search(r'task_(\d+)\.json$', tf.name)
        if not m:
            continue
        tid = int(m.group(1))
        t = json.loads(tf.read_text(encoding='utf-8'))
        groups.setdefault(t.get('video'), []).append((tid, t))

    print(f"共 {len(groups)} 个视频，{sum(len(v) for v in groups.values())} 个分片", flush=True)

    ok, fail = 0, []
    for video, items in groups.items():
        items.sort(key=lambda x: x[0])
        frames_all, expected_total, error = [], 0, None
        for tid, t in items:
            # 历史分片名补零到 4 位（_chunk_0001.json），新分片为 _chunk_1.json，两者皆认
            cf = od / f'_chunk_{tid}.json'
            if not cf.exists():
                cf = od / f'_chunk_{tid:04d}.json'
            expected_total += len(t.get('frames') or [])
            try:
                d = json.loads(cf.read_text(encoding='utf-8'))
                recs = d.get('帧识别') if isinstance(d, dict) else None
                if recs is None and isinstance(d, list):
                    recs = d                       # 兼容历史扁平 schema
                frames_all.extend(recs or [])
            except Exception as e:
                error = f'task_{tid}: {e}'
                break
        if error or len(frames_all) != expected_total:
            fail.append(f'{video}: error={error} got={len(frames_all)} expect={expected_total}')
            continue
        (od / f'{video}_questions.json').write_text(
            json.dumps({'视频名': video, '帧识别': frames_all},
                       ensure_ascii=False, indent=2), encoding='utf-8')
        ok += 1
        print(f"OK {video[:48]}: {len(frames_all)} 帧", flush=True)

    print(f"\n合并完成 {ok}/{len(groups)}", flush=True)
    for f in fail:
        print("  失败:", f)


if __name__ == '__main__':
    main()
