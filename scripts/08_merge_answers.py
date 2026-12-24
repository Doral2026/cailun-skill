#!/usr/bin/env python3
# Copyright (c) 2026 Doral (多乐) · MIT · 蔡伦.skill (CaiLun)
__author__ = "Doral"
# -*- coding: utf-8 -*-
# 蔡伦.skill (CaiLun) · 阶段8 合并总结/答案出成品（双模式）
"""阶段8：把模型生成的总结或答案回填进骨架，产出最终成品并严格校验占位符归零。

用法：
    python3 scripts/08_merge_answers.py --root <工作区> --video <视频名> [--mode auto|lecture|qa] [--answers <json>] [p1 p2 ...]

lecture 模式 JSON 格式：
    {
      "tldr": "全课 3~5 条核心收获",
      "sections": {
        "1": {"title": "精炼节标题", "sum": "本节要点提炼……"},
        "2": {"title": "...", "sum": "..."}
      }
    }

qa 模式 JSON 格式：
    {"21": {"ans": "C.破茧成蝶", "sum": "本题考查……"}, "22": {...}}
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import (
    add_root, add_mode, root_of,
    skel_dir, ans_dir, parse_dir, align_dir,
    lecture_skel_dir, lecture_ans_dir, lecture_dir,
)


def merge_parts(ad: Path, video: str, parts, is_lecture: bool):
    if is_lecture:
        out = {'tldr': '', 'sections': {}}
        for p in parts:
            fp = ad / f'{video}.{p}.json'
            d = json.loads(fp.read_text(encoding='utf-8'))
            if d.get('tldr'):
                out['tldr'] = d['tldr']
            for k, v in (d.get('sections') or {}).items():
                out['sections'][str(k)] = v
    else:
        out = {}
        for p in parts:
            fp = ad / f'{video}.{p}.json'
            d = json.loads(fp.read_text(encoding='utf-8'))
            out.update({str(k): v for k, v in d.items()})
    dst = ad / f'{video}.json'
    dst.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'合并 {len(parts)} 片 -> {dst.name}')
    return out


def merge_lecture(r: Path, video: str, answers_arg, parts):
    skel_p = lecture_skel_dir(r) / f'{video}.md'
    if not skel_p.exists():
        sys.exit(f'缺少课程讲义骨架: {skel_p}（先跑 06_skeleton.py --mode lecture）')

    if parts:
        data = merge_parts(lecture_ans_dir(r), video, parts, is_lecture=True)
    else:
        ap_ = Path(answers_arg) if answers_arg else lecture_ans_dir(r) / f'{video}.json'
        if not ap_.exists():
            sys.exit(f'缺少总结文件: {ap_}')
        data = json.loads(ap_.read_text(encoding='utf-8'))

    t = skel_p.read_text(encoding='utf-8')
    secs = {str(k): v for k, v in (data.get('sections') or {}).items()}
    need_ids = re.findall(r'@@S(\d+)_SUM@@', t)
    missing = [n for n in need_ids if n not in secs]
    if missing:
        sys.exit(f'缺失章节总结: {missing}（补齐后重跑）')

    tldr = (data.get('tldr') or '').strip()
    if not tldr:
        sys.exit('缺失全课速览 tldr 字段（补齐后重跑）')

    t2 = t.replace('@@DOC_TLDR@@', tldr)
    t2 = re.sub(
        r'@@S(\d+)_TITLE@@',
        lambda m: (secs[m.group(1)].get('title') or f'第 {m.group(1)} 节').strip(),
        t2,
    )
    t2 = re.sub(
        r'@@S(\d+)_SUM@@',
        lambda m: (secs[m.group(1)].get('sum') or '（本节内容已完整保留在下方原话中）').strip(),
        t2,
    )
    t2 = re.sub(r'\n{3,}', '\n\n', t2).strip() + '\n'

    left = re.findall(r'@@[A-Z0-9_]+@@', t2)
    if left:
        sys.exit(f'仍有 {len(left)} 个占位符未替换: {left[:5]}')

    out = lecture_dir(r) / f'{video}.md'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(t2, encoding='utf-8')
    print(f'[lecture] 写出带图速读讲义 {out.name}：{len(need_ids)} 节')


def merge_qa(r: Path, video: str, answers_arg, parts):
    skel_p = skel_dir(r) / f'{video}.txt'
    if not skel_p.exists():
        sys.exit(f'缺少讲题骨架: {skel_p}（先跑 06_skeleton.py --mode qa）')

    if parts:
        ans = merge_parts(ans_dir(r), video, parts, is_lecture=False)
    else:
        ap_ = Path(answers_arg) if answers_arg else ans_dir(r) / f'{video}.json'
        if not ap_.exists():
            sys.exit(f'缺少答案文件: {ap_}')
        ans = json.loads(ap_.read_text(encoding='utf-8'))
    ans = {str(k): v for k, v in ans.items()}

    t = skel_p.read_text(encoding='utf-8')
    missing = [n for n in re.findall(r'@@(\d+)_ANS@@', t) if str(n) not in ans]
    if missing:
        sys.exit(f'答案缺失题号: {missing}（补齐后重跑）')

    t2 = re.sub(r'@@(\d+)_ANS@@', lambda m: (ans[str(m.group(1))].get('ans') or '').strip(), t)
    t2 = re.sub(
        r'@@(\d+)_SUM@@',
        lambda m: (ans[str(m.group(1))].get('sum') or '').strip() or '（老师本题讲解较少，未展开分析）',
        t2,
    )
    t2 = re.sub(r'\n{3,}', '\n\n', t2).strip() + '\n'

    left = len(re.findall(r'@@\d+_(?:ANS|SUM)@@', t2))
    if left:
        sys.exit(f'仍有 {left} 个占位符未替换，拒绝写出成品')

    out = parse_dir(r) / f'{video}.txt'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(t2, encoding='utf-8')

    # 同步输出带图 Markdown 伴生版（若有关键帧）
    align_p = align_dir(r) / f'{video}.json'
    if align_p.exists():
        a = json.loads(align_p.read_text(encoding='utf-8'))
        kf_map = {}
        for q in a.get('题目') or []:
            m = re.search(r'\d+', str(q.get('题号') or ''))
            if m and q.get('关键帧'):
                kf_map[m.group(0)] = q['关键帧']
        md_lines = [f'# {video} · 带图逐题解析', '']
        blocks = re.split(r'^Q(\d+)', t2, flags=re.M)
        for i in range(1, len(blocks), 2):
            qn, body = blocks[i], blocks[i + 1].strip()
            md_lines.append(f'## Q{qn}')
            md_lines.append('')
            if qn in kf_map:
                md_lines.append(f'![Q{qn}](../frames/{video}/{kf_map[qn]})')
                md_lines.append('')
            md_lines.append(body)
            md_lines.append('')
        (parse_dir(r) / f'{video}.md').write_text('\n'.join(md_lines), encoding='utf-8')

    nq = len(re.findall(r'^Q\d+', t2, re.M))
    nans = len(re.findall(r'答案：\s*\S', t2))
    undet = len(re.findall(r'答案：\s*未能确定', t2))
    empty_sum = t2.count('（老师本题讲解较少，未展开分析）')
    print(f'[qa] 写出 {out.name} (+ .md 带图版)：{nq} 题，答案 {nans}，未确定 {undet}，空总结 {empty_sum}')


def main():
    ap = argparse.ArgumentParser()
    add_root(ap)
    add_mode(ap, default='auto')
    ap.add_argument('--video', required=True)
    ap.add_argument('--answers', help='单份 JSON 路径；不给则读默认 _answers/{video}.json')
    ap.add_argument('parts', nargs='*', help='或给分片名 p1 p2 … 自动合并')
    args = ap.parse_args()

    r = root_of(args)
    mode = args.mode
    if mode == 'auto':
        if (lecture_skel_dir(r) / f'{args.video}.md').exists():
            mode = 'lecture'
        elif (skel_dir(r) / f'{args.video}.txt').exists():
            mode = 'qa'
        else:
            sys.exit(f'找不到视频 {args.video} 的骨架文件（课程或讲题均不存在）')

    if mode == 'lecture':
        merge_lecture(r, args.video, args.answers, args.parts)
    else:
        merge_qa(r, args.video, args.answers, args.parts)


if __name__ == '__main__':
    main()
