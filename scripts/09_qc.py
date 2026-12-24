#!/usr/bin/env python3
# Copyright (c) 2026 Doral (多乐) · MIT · 蔡伦.skill (CaiLun)
__author__ = "Doral"
# -*- coding: utf-8 -*-
# 蔡伦.skill (CaiLun) · 阶段9 成品全量质检（双模式 QC）
"""阶段9：成品总检（交付前必跑）。

用法：
    python3 scripts/09_qc.py --root <工作区> [--mode auto|lecture|qa]

检查项：
  [lecture 模式 - 转写结果/课程讲义/*.md]
    1. @@ 占位符残留
    2. 一句话速览缺失或为空
    3. 章节数 > 0 且无空章节总结
    4. 嵌入的关键帧图片路径均真实存在
  [qa 模式 - 转写结果/老师风格解析/*.txt]
    1. @@ 占位符残留
    2. 题号重复
    3. 缺"答案："行、答案为空
    4. 答案字母不在 A-D（"未能确定（…）"除外），或该选项文字为空
    5. 选项未写成单行 A. B. C. D.
    6. 【老师原话】完整统计

任一模式发现硬伤时 exit 1。
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import add_root, add_mode, root_of, parse_dir, lecture_dir

MUTE = '（本段为静音/做题画面，无语音讲解）'


def check_lecture_file(p: Path):
    t = p.read_text(encoding='utf-8')
    issues = []

    left = re.findall(r'@@[A-Z0-9_]+@@', t)
    if left:
        issues.append(f'占位符残留 {len(left)} 个: {left[:3]}')

    tldr_m = re.search(r'## 一句话速览.*?\n\n(.*?)\n\n## 目录', t, re.S)
    if not tldr_m or len(tldr_m.group(1).strip()) < 10:
        issues.append('一句话速览缺失或过短')

    secs = re.findall(r'^## (\d+)\.\s+(.+)$', t, flags=re.M)
    if not secs:
        issues.append('未检测到任何章节')

    imgs = re.findall(r'!\[[^\]]*\]\(([^)]+)\)', t)
    missing_imgs = [img for img in imgs if not (p.parent / img).exists()]
    if missing_imgs:
        issues.append(f'缺失配图 {len(missing_imgs)} 张: {missing_imgs[:3]}')

    empty_sums = re.findall(r'### 核心要点提炼\n\n(?=<details>|$)', t)
    if empty_sums:
        issues.append(f'存在 {len(empty_sums)} 个空要点提炼')

    return issues, {'节数': len(secs), '配图数': len(imgs), '缺图': len(missing_imgs)}


def check_qa_file(p: Path):
    t = p.read_text(encoding='utf-8')
    issues = []

    left = re.findall(r'@@\d+_(?:ANS|SUM)@@', t)
    if left:
        issues.append(f'占位符残留 {len(left)} 个')

    blocks = re.split(r'^Q(\d+)', t, flags=re.M)
    qnos, pairs = [], []
    for i in range(1, len(blocks), 2):
        qnos.append(blocks[i])
        pairs.append((blocks[i], blocks[i + 1]))
    if not qnos:
        return ['无 Q 块'], {}

    dup = [n for n in set(qnos) if qnos.count(n) > 1]
    if dup:
        issues.append(f'题号重复: {dup[:8]}')

    n_ans = n_undet = n_mute = n_emptyopt = 0
    for n, body in pairs:
        m = re.search(r'答案：\s*([^\n]*)', body)
        if not m:
            issues.append(f'Q{n} 缺答案行')
            continue
        a = m.group(1).strip()
        if not a:
            issues.append(f'Q{n} 答案为空')
            continue
        n_ans += 1
        if a.startswith('未能确定'):
            n_undet += 1
            continue
        mm = re.match(r'([A-D])[\.、:]?', a)
        if not mm:
            issues.append(f'Q{n} 答案无法解析为 A-D: {a[:24]}')
            continue
        letter = mm.group(1)
        om = re.search(r'选项：(.+)', body)
        vmap = {}
        if om:
            for m2 in re.finditer(r'([A-D])[\.:：]\s*([^A-D]*?)(?=\s{2,}[A-D][\.:：]|$)', om.group(1)):
                vmap[m2.group(1)] = m2.group(2).strip()
        graphic = (vmap and not any(vmap.values())) or '图形' in a
        if letter in vmap and not vmap[letter] and not graphic:
            n_emptyopt += 1
            issues.append(f'Q{n} 答案选中的 {letter} 选项为空')
        if om and not all(re.search(rf'{L}[\.:：]', om.group(1)) for L in 'BCD'):
            issues.append(f'Q{n} 选项疑似未写成单行四选项')
        said = re.search(r'【老师原话】\n(.*?)\n\n', body, re.S)
        if not said or MUTE in said.group(1):
            n_mute += 1

    return issues, {'题数': len(qnos), '有答案': n_ans, '未确定': n_undet,
                    '静音题': n_mute, '选中项为空': n_emptyopt}


def main():
    ap = argparse.ArgumentParser()
    add_root(ap)
    add_mode(ap, default='auto')
    args = ap.parse_args()

    r = root_of(args)
    any_checked = False
    has_bad = False

    if args.mode in ('auto', 'lecture') and lecture_dir(r).exists():
        files = sorted(p for p in lecture_dir(r).glob('*.md') if not p.name.startswith('00_'))
        if files:
            any_checked = True
            tot = {'节数': 0, '配图数': 0, '缺图': 0}
            bad = []
            for f in files:
                issues, st = check_lecture_file(f)
                for k in tot:
                    tot[k] += st.get(k, 0)
                if issues:
                    bad.append((f.name, issues))
            print(f"[lecture] 成品 {len(files)} 份 | 章节 {tot['节数']} | 嵌入关键帧 {tot['配图数']} | 缺图 {tot['缺图']}")
            if bad:
                has_bad = True
                for name, issues in bad[:30]:
                    print(f'  FAIL {name[:52]}: ' + '; '.join(issues))

    if args.mode in ('auto', 'qa') and parse_dir(r).exists():
        files = sorted(parse_dir(r).glob('*.txt'))
        if files:
            any_checked = True
            tot = {'题数': 0, '有答案': 0, '未确定': 0, '静音题': 0, '选中项为空': 0}
            bad = []
            for f in files:
                issues, st = check_qa_file(f)
                for k in tot:
                    tot[k] += st.get(k, 0)
                if issues:
                    bad.append((f.name, issues))
            print(f"[qa] 成品 {len(files)} 份 | 题数 {tot['题数']} | 有答案 {tot['有答案']} "
                  f"| 未确定 {tot['未确定']} ({tot['未确定']*100//max(tot['题数'],1)}%) "
                  f"| 静音题 {tot['静音题']} | 选中项为空 {tot['选中项为空']}")
            if bad:
                has_bad = True
                for name, issues in bad[:30]:
                    print(f'  FAIL {name[:52]}: ' + '; '.join(issues))

    if not any_checked:
        sys.exit('没有成品可检')
    if has_bad:
        sys.exit(1)
    print('\n全部通过。（蔡伦.skill · CaiLun QC v2）')


if __name__ == '__main__':
    main()
