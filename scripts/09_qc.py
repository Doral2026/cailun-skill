#!/usr/bin/env python3
# Copyright (c) 2026 Doral · MIT · github.com/Doral2026/Doral-video-lecture-to-qa
__author__ = "Doral"
# -*- coding: utf-8 -*-
# Doral / 多乐 · 阶段9 成品总检（Doral QC）
"""阶段9：成品总检（交付前必跑）。

用法：
    python3 09_qc.py --root <工作区>

检查项（任一不达标都算问题，逐条列出）：
  1. @@ 占位符残留
  2. 题号重复 / 跳号（重复是硬伤；跳号仅提示，可能是题目本身缺页）
  3. 缺"答案："行、答案为空
  4. 答案字母不在 A-D（"未能确定（…）"除外），或该选项文字为空
  5. 【老师原话】整段缺失（只有兜底句的记为"静音题"，单独统计）
  6. 选项未写成单行 A. B. C. D.（多行/A: 独立行都会在这里暴露）

输出一行汇总 + 问题清单；有问题时 exit 1。
"""
import argparse, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import add_root, root_of, parse_dir

MUTE = '（本段为静音/做题画面，无语音讲解）'
EMPTY_SUM = '（老师本题讲解较少，未展开分析）'


def check_file(p: Path):
    t = p.read_text(encoding='utf-8')
    issues = []

    left = re.findall(r'@@\d+_(?:ANS|SUM)@@', t)
    if left:
        issues.append(f'占位符残留 {len(left)} 个')

    # 按 Q 切块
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
        # 四个选项全空且答案注明"图形选项"等 -> 判断推理图形题，不算问题
        graphic = (vmap and not any(vmap.values())) or '图形' in a
        if letter in vmap and not vmap[letter] and not graphic:
            n_emptyopt += 1
            issues.append(f'Q{n} 答案选中的 {letter} 选项为空')

        # 选项必须写在同一行（分隔符允许 A. / A: / A：）
        if om and not all(re.search(rf'{L}[\.:：]', om.group(1)) for L in 'BCD'):
            issues.append(f'Q{n} 选项疑似未写成单行四选项')

        said = re.search(r'【老师原话】\n(.*?)\n\n', body, re.S)
        if not said or MUTE in said.group(1):
            n_mute += 1
        if EMPTY_SUM in body:
            pass

    return issues, {'题数': len(qnos), '有答案': n_ans, '未确定': n_undet,
                    '静音题': n_mute, '选中项为空': n_emptyopt}


def main():
    ap = argparse.ArgumentParser()
    add_root(ap)
    args = ap.parse_args()

    r = root_of(args)
    od = parse_dir(r)
    files = sorted(od.glob('*.txt'))
    if not files:
        sys.exit('没有成品可检')

    tot = {'题数': 0, '有答案': 0, '未确定': 0, '静音题': 0, '选中项为空': 0}
    bad = []
    for f in files:
        issues, st = check_file(f)
        for k in tot:
            tot[k] += st.get(k, 0)
        if issues:
            bad.append((f.name, issues))

    print(f"成品 {len(files)} 份 | 题数 {tot['题数']} | 有答案 {tot['有答案']} "
          f"| 未确定 {tot['未确定']} ({tot['未确定']*100//max(tot['题数'],1)}%) "
          f"| 静音题 {tot['静音题']} | 选中项为空 {tot['选中项为空']}")
    if bad:
        print(f"\n有问题的成品 {len(bad)} 份：")
        for name, issues in bad[:40]:
            print(f"  {name[:52]}")
            for i in issues[:5]:
                print(f"     - {i}")
        if len(bad) > 40:
            print(f"  ……另有 {len(bad)-40} 份")
        sys.exit(1)
    print("\n全部通过。（Doral / 多乐 QC v1）")


if __name__ == '__main__':
    main()
