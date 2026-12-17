#!/usr/bin/env python3
# Copyright (c) 2026 Doral · MIT · github.com/Doral2026/Doral-video-lecture-to-qa
__author__ = "Doral"
# -*- coding: utf-8 -*-
# Doral / 多乐 · 阶段8 合并答案出成品（Doral 占位符替换）
"""阶段8：把子智能体写的答案/总结合并进骨架，产出成品并自检。

用法：
    python3 08_merge_answers.py --root <工作区> --video {视频名} [--answers {json}]
    （不指定 --answers 时默认读 _answers/{视频名}.json；也可传多片
      p1 p2 ... 先自动合并，见下）

答案 JSON 格式（子智能体产出）：
    {"21": {"ans": "C.破茧成蝶", "sum": "本题考查……"}, "22": {...}}
ans 允许写 "未能确定（具体原因）"——不许写"不确定"三个字了事。

规则：
- 骨架中仍有未填占位符 -> 不写成品、报错退出（宁可缺一份成品，不可带洞出门）。
- 总结为空 -> 用固定兜底句，并在统计里计入"空总结"。
"""
import argparse, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import add_root, root_of, skel_dir, ans_dir, parse_dir


def merge_parts(r, video, parts):
    """把多片答案 JSON 合成一个 dict（大视频防输出截断的常规做法）。"""
    out = {}
    for p in parts:
        fp = ans_dir(r) / f'{video}.{p}.json'
        d = json.loads(fp.read_text(encoding='utf-8'))
        out.update({str(k): v for k, v in d.items()})
    dst = ans_dir(r) / f'{video}.json'
    dst.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'合并 {len(parts)} 片 -> {len(out)} 题：{dst.name}')
    return out


def main():
    ap = argparse.ArgumentParser()
    add_root(ap)
    ap.add_argument('--video', required=True)
    ap.add_argument('--answers', help='单份答案 JSON 路径；不给则读 _answers/{video}.json')
    ap.add_argument('parts', nargs='*', help='或给分片名 p1 p2 … 自动合并')
    args = ap.parse_args()

    r = root_of(args)
    video = args.video
    skel_p = skel_dir(r) / f'{video}.txt'
    if not skel_p.exists():
        sys.exit(f'缺少骨架: {skel_p}（先跑 06_skeleton.py）')

    if args.parts:
        ans = merge_parts(r, video, args.parts)
    else:
        ap_ = Path(args.answers) if args.answers else ans_dir(r) / f'{video}.json'
        if not ap_.exists():
            sys.exit(f'缺少答案文件: {ap_}')
        ans = json.loads(ap_.read_text(encoding='utf-8'))

    t = skel_p.read_text(encoding='utf-8')

    missing = [n for n in re.findall(r'@@(\d+)_ANS@@', t) if str(n) not in ans]
    if missing:
        sys.exit(f'答案缺失题号: {missing}（补齐后重跑）')

    def rep_ans(m):
        return (ans[str(m.group(1))].get('ans') or '').strip()

    def rep_sum(m):
        v = (ans[str(m.group(1))].get('sum') or '').strip()
        return v if v else '（老师本题讲解较少，未展开分析）'

    t2 = re.sub(r'@@(\d+)_ANS@@', rep_ans, t)
    t2 = re.sub(r'@@(\d+)_SUM@@', rep_sum, t2)
    t2 = re.sub(r'\n{3,}', '\n\n', t2).strip() + '\n'

    nq = len(re.findall(r'^Q\d+', t2, re.M))
    nans = len(re.findall(r'答案：\s*\S', t2))
    undet = len(re.findall(r'答案：\s*未能确定', t2))
    empty_sum = t2.count('（老师本题讲解较少，未展开分析）')
    left = len(re.findall(r'@@\d+_(?:ANS|SUM)@@', t2))

    out = parse_dir(r) / f'{video}.txt'
    if left:
        sys.exit(f'仍有 {left} 个占位符未替换，拒绝写出成品')
    out.write_text(t2, encoding='utf-8')
    print(f'写出 {out.name}：{nq} 题，答案 {nans}，未确定 {undet}，空总结 {empty_sum}')


if __name__ == '__main__':
    main()
