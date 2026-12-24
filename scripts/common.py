#!/usr/bin/env python3
# Copyright (c) 2026 Doral (多乐) · MIT · 蔡伦.skill (CaiLun)
__author__ = "Doral"
# -*- coding: utf-8 -*-
# 蔡伦.skill (CaiLun) · 公共模块
"""公共配置与小工具。所有脚本统一 --root，产物目录结构固定。

目录约定（相对 root）：
    **/*.(mp4|mov|mkv|ts|flv|m4v|webm|avi)  源视频（支持子文件夹递归发现）
    转写结果/timestamps/{视频名}.json        ASR 语音转写
    转写结果/frames/{视频名}/qNNNN.jpg       去重关键帧（真实 JPEG）
    转写结果/times.json                      帧→时间戳
    视觉识别任务/task_NNNN.json              视觉分片任务
    转写结果/视觉识别/_chunk_NNNN.json       子智能体回写的分片结果
    转写结果/视觉识别/{视频名}_vision.json   通用课程模式视觉识别合并结果
    转写结果/视觉识别/{视频名}_questions.json 讲题模式视觉识别合并结果

    [通用课程模式 lecture（默认）]
    转写结果/课程讲义/_对齐/{视频名}.json     章节/画面对齐结果
    转写结果/课程讲义/_骨架/{视频名}.md       带图 Markdown 骨架
    转写结果/课程讲义/_dump/{视频名}.txt      给子智能体的对齐材料
    转写结果/课程讲义/_answers/{视频名}.json  子智能体写的总览与章节总结
    转写结果/课程讲义/{视频名}.md             最终带图速读讲义

    [讲题模式 qa]
    转写结果/老师风格解析/_对齐/{视频名}.json
    转写结果/老师风格解析/_骨架/{视频名}.txt
    转写结果/老师风格解析/_dump/{视频名}.txt
    转写结果/老师风格解析/_answers/{视频名}.json
    转写结果/老师风格解析/{视频名}.txt        最终逐题解析（同步可选输出 .md）
"""
import argparse
import json
import re
from pathlib import Path

VIDEO_EXTS = {'.mp4', '.mov', '.mkv', '.ts', '.flv', '.m4v', '.webm', '.avi'}
SKIP_DIRS = {'转写结果', '视觉识别任务', '.git', '__pycache__', 'node_modules', '.venv', 'venv'}


def add_root(parser):
    parser.add_argument('--root', default='.', help='工作区根目录（含视频文件或子目录）')


def add_mode(parser, default='lecture'):
    parser.add_argument(
        '--mode',
        choices=['lecture', 'qa', 'auto'],
        default=default,
        help='模式：lecture=通用课程/线下分享/PPT（默认），qa=讲题逐题解析，auto=自动识别',
    )


def root_of(args) -> Path:
    return Path(args.root).resolve()


def find_videos(root: Path):
    """递归扫描常见格式视频，自动跳过内部产物目录，返回 [(video_key, Path), ...]。"""
    found = []
    for p in sorted(root.rglob('*')):
        if not p.is_file():
            continue
        if p.suffix.lower() not in VIDEO_EXTS:
            continue
        rel = p.relative_to(root)
        if any(part in SKIP_DIRS or part.startswith('.') for part in rel.parts[:-1]):
            continue
        found.append(p)

    # 若不同子目录出现同名视频，用相对路径前缀消歧，避免互相覆盖
    stem_counts = {}
    for p in found:
        stem_counts[p.stem] = stem_counts.get(p.stem, 0) + 1

    result = []
    for p in found:
        if stem_counts[p.stem] == 1:
            key = p.stem
        else:
            rel_no_ext = str(p.relative_to(root).with_suffix(''))
            key = re.sub(r'[\\/]+', '__', rel_no_ext)
        result.append((key, p))
    return result


# ---------- 公共产物路径 ----------
def ts_dir(r: Path) -> Path:      return r / '转写结果' / 'timestamps'
def frames_dir(r: Path) -> Path:  return r / '转写结果' / 'frames'
def out_dir(r: Path) -> Path:     return r / '转写结果' / '视觉识别'
def task_dir(r: Path) -> Path:    return r / '视觉识别任务'

# 通用课程模式目录
def lecture_dir(r: Path) -> Path:       return r / '转写结果' / '课程讲义'
def lecture_align_dir(r: Path) -> Path: return lecture_dir(r) / '_对齐'
def lecture_dump_dir(r: Path) -> Path:  return lecture_dir(r) / '_dump'
def lecture_skel_dir(r: Path) -> Path:  return lecture_dir(r) / '_骨架'
def lecture_ans_dir(r: Path) -> Path:   return lecture_dir(r) / '_answers'

# 讲题模式目录（保持与历史版本 100% 兼容）
def parse_dir(r: Path) -> Path: return r / '转写结果' / '老师风格解析'
def align_dir(r: Path) -> Path: return parse_dir(r) / '_对齐'
def dump_dir(r: Path) -> Path:  return parse_dir(r) / '_dump'
def skel_dir(r: Path) -> Path:  return parse_dir(r) / '_骨架'
def ans_dir(r: Path) -> Path:   return parse_dir(r) / '_answers'


def load_times(r: Path) -> dict:
    p = r / '转写结果' / 'times.json'
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}


def save_times(r: Path, d: dict):
    (r / '转写结果').mkdir(parents=True, exist_ok=True)
    (r / '转写结果' / 'times.json').write_text(
        json.dumps(d, ensure_ascii=False, indent=2), encoding='utf-8')


def video_name(path: Path) -> str:
    return Path(path).stem


def format_ts(seconds) -> str:
    """将秒数格式化为 MM:SS 或 HH:MM:SS。"""
    try:
        sec = max(0, int(round(float(seconds))))
    except (TypeError, ValueError):
        return '00:00'
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    return f'{h:02d}:{m:02d}:{s:02d}' if h > 0 else f'{m:02d}:{s:02d}'


def rec_of(fr: dict) -> dict:
    """兼容两种视觉识别 schema（嵌套 识别结果 / 扁平字段）。"""
    if not isinstance(fr, dict):
        return {}
    inner = fr.get('识别结果')
    return inner if isinstance(inner, dict) else fr


# ---------- 图像去重 ----------
def dhash(img, hash_size=16):
    """差值哈希。对亮度/对比度变化不敏感，适合黑板/PPT 静态停留画面的抽帧去重。"""
    img = img.convert('L').resize((hash_size + 1, hash_size))
    px = list(img.getdata())
    bits = []
    for row in range(hash_size):
        base = row * (hash_size + 1)
        for col in range(hash_size):
            bits.append(px[base + col] > px[base + col + 1])
    return sum(1 << i for i, v in enumerate(bits) if v)


def hamming(a: int, b: int) -> int:
    return bin(a ^ b).count('1')
