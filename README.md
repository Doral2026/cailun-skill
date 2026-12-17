# Doral-video-lecture-to-qa

中文 | [English](./README.en.md)

**🧩 适用客户端**：本 Skill 遵循通用 Agent Skills 规范，**Trae CN · Qoder · WorkBuddy · Claude Code · Codex · Cursor** 等任意支持 Skills 的 Agent 客户端均可使用。

> **视频课程蒸馏器**：把任何一门系统视频课程——录播课、培训录屏、讲座、网课——蒸馏成本地文档（讲义、逐题解析、笔记），变成**可检索、可复用的本地知识资产**。Doral（多乐）实战沉淀的**五阶段幂等流水线**：ASR 语音转写 → ffmpeg 抽帧 → 视觉识别 → 时间对齐 → LLM 整理，每阶段幂等、可断点续跑。

## 为什么做这个：视频→文档是被忽略的一环

市面上大量 Skill 做的是"文档→蒸馏"——建知识库、搭 RAG、做笔记总结，但它们都有一个共同前提：**文档已经在手上**。而真正优质的知识大量存在于**视频**里：录播课、培训录屏、讲座、网课。"视频→文档"这一步又慢又难——时间对齐、结构化、口语转书面——很少有人讲清楚怎么做。本 Skill 补的正是这个被忽略的一环：**视频课程的"文档化入口"**。蒸馏出的本地文档，之后接任何检索、RAG、笔记工具都顺理成章。

## 典型场景：讲题逐题解析

把老师对着屏幕讲题的录屏，批量变成**题干 + 选项 + 老师原话（逐字）+ 思路总结 + 答案**的结构化题解。这是流水线的第一个实战场景，方法体系同样适用于蒸馏任意系统课程视频。

核心难点不是转写，而是**题目与讲解的时间对齐**——老师不按顺序讲、会跳题、会把选项原词读错（同音字），"关键词搜索定位讲解时段"这类想当然的做法必然失败。本技能用五阶段法解决：

```
ASR 语音转写 → ffmpeg 抽帧 → 视觉识别题目 → 时间戳对齐 → LLM 生成答案与思路总结
```

适用于公考、考研、考证、K12 等场景的培训讲题/复盘录屏。

## 🚀 快速开始

1. 把本目录装入任意支持 Agent Skills 规范的客户端（Trae CN / Qoder / WorkBuddy / Claude Code / Codex / Cursor 等）
2. 给一批课程视频（mp4/视频文件夹），说"把这些录屏整理成逐题解析"（讲题场景），或"把这门课蒸馏成讲义/笔记"
3. 流水线自动分五阶段推进，产出结构化文档；细节流程与坑位见 [`SKILL.md`](SKILL.md) 与 [`references/`](references/)

## 📂 目录结构

```
SKILL.md                 # 技能定义（五阶段法与触发条件）
scripts/                 # 01~09 分阶段流水线脚本（幂等可续跑）
references/              # 输出格式 / 流水线细节 / 坑位 / 子代理提示词
```

## 📄 许可

[MIT](LICENSE) · Crafted by Doral

<!-- Crafted by Doral (多乐) · github.com/Doral2026 · 搬运请保留本署名与 LICENSE / Keep this attribution and the LICENSE when mirroring. -->

<p align="right"><sub>Crafted with ♥ by <a href="https://github.com/Doral2026">Doral</a></sub></p>
