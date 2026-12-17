# Doral-video-lecture-to-qa

中文 | [English](./README.en.md)

**🧩 适用客户端**：本 Skill 遵循通用 Agent Skills 规范，**Trae CN · Qoder · WorkBuddy · Claude Code · Codex · Cursor** 等任意支持 Skills 的 Agent 客户端均可使用。

> 讲题录屏 → 逐题解析文档：把老师对着屏幕讲题的录屏，批量变成**题干 + 选项 + 老师原话（逐字）+ 思路总结 + 答案**的结构化题解。Doral（多乐）实战沉淀的**五阶段流水线**，每阶段幂等、可断点续跑。

## 它解决什么问题

核心难点不是转写，而是**题目与讲解的时间对齐**——老师不按顺序讲、会跳题、会把选项原词读错（同音字），"关键词搜索定位讲解时段"这类想当然的做法必然失败。本技能用五阶段法解决：

```
ASR 语音转写 → ffmpeg 抽帧 → 视觉识别题目 → 时间戳对齐 → LLM 生成答案与思路总结
```

适用于公考、考研、考证、K12 等场景的培训讲题/复盘录屏。

## 🚀 快速开始

1. 把本目录装入任意支持 Agent Skills 规范的客户端（Trae CN / Qoder / WorkBuddy / Claude Code / Codex / Cursor 等）
2. 给一批讲题录屏（mp4/视频文件夹），说"把这些录屏整理成逐题解析"
3. 流水线自动分五阶段推进，产出结构化题解文档；细节流程与坑位见 [`SKILL.md`](SKILL.md) 与 [`references/`](references/)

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
