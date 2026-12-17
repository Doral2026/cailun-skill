#!/usr/bin/env python3
# Copyright (c) 2026 Doral · MIT · github.com/Doral2026/Doral-video-lecture-to-qa
__author__ = "Doral"
# -*- coding: utf-8 -*-
# Doral / 多乐 · 讲题录屏解析工作流 · 公共模块
"""公共配置与小工具。所有脚本统一 --root，产物目录结构固定。

目录约定（相对 root）：
    *.mp4                                  源视频（文件名 = 视频名）
    转写结果/timestamps/{视频名}.json       ASR
    转写结果/frames/{视频名}/q*.png         关键帧
    转写结果/times.json                     帧→时间戳
    视觉识别任务/task_NNNN.json             视觉分片任务
    转写结果/视觉识别/_chunk_NNNN.json      子智能体回写的分片结果
    转写结果/视觉识别/{视频名}_questions.json  合并后的题集
    转写结果/老师风格解析/_对齐/{视频名}.json   对齐结果
    转写结果/老师风格解析/_骨架/{视频名}.txt    待填占位符的骨架
    转写结果/老师风格解析/_dump/{视频名}.txt    给子智能体的对齐 dump
    转写结果/老师风格解析/_answers/{视频名}.json 子智能体写的答案+总结
    转写结果/老师风格解析/{视频名}.txt        最终成品
"""
import argparse, json, os
from pathlib import Path


def add_root(parser):
    parser.add_argument('--root', default='.', help='工作区根目录（含 mp4）')


def root_of(args) -> Path:
    return Path(args.root).resolve()


def ts_dir(r):   return r / '转写结果' / 'timestamps'
def frames_dir(r): return r / '转写结果' / 'frames'
def out_dir(r):  return r / '转写结果' / '视觉识别'
def parse_dir(r): return r / '转写结果' / '老师风格解析'
def align_dir(r): return parse_dir(r) / '_对齐'
def dump_dir(r): return parse_dir(r) / '_dump'
def skel_dir(r): return parse_dir(r) / '_骨架'
def ans_dir(r):  return parse_dir(r) / '_answers'
def task_dir(r): return r / '视觉识别任务'


def load_times(r):
    p = r / '转写结果' / 'times.json'
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}


def save_times(r, d):
    (r / '转写结果').mkdir(exist_ok=True)
    (r / '转写结果' / 'times.json').write_text(
        json.dumps(d, ensure_ascii=False, indent=2), encoding='utf-8')


def video_name(path: Path) -> str:
    return Path(path).stem


# ---------- 图像去重 ----------
def dhash(img, hash_size=16):
    """差值哈希。对亮度/对比度变化不敏感，适合"同一画面停留几秒"的录屏抽帧去重。"""
    img = img.convert('L').resize((hash_size + 1, hash_size))
    px = list(img.getdata())
    bits = []
    for row in range(hash_size):
        base = row * (hash_size + 1)
        for col in range(hash_size):
            bits.append(px[base + col] > px[base + col + 1])
    return sum(1 << i for i, v in enumerate(bits) if v)


def hamming(a, b):
    return bin(a ^ b).count('1')
