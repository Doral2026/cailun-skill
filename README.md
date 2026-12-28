# 蔡伦.skill · CaiLun

**Distill hour-long course videos into searchable notes & docs — ASR, frame OCR, time alignment, LLM.**

「把几十小时没空看的视频课，压成十分钟能读完的书。」

将线下分享录屏、黑板板书课、PPT 干货课、内部培训与系列网课，通过**本地 ASR 语音转写 + 哈希去重抓变化帧 + 时间中点对齐**，蒸馏为带关键帧原图的速读讲义与**双击浏览器就能打开的离线 HTML 电子书**。

遵循通用 Agent Skills 规范，可在 Claude Code、Codex、Cursor、Trae CN、WorkBuddy、Qoder、Gemini CLI 等任意支持 Skills 的客户端中运行。

[中文](./README.md) · [English](./README.en.md)

## 为什么放在本地挂着跑？（大幅减少 AI Token 消耗）

把整批视频直接丢给 AI，是最消耗 Token 的做法——大模型读视频需要同时消化大量画面帧和长音频，几十小时的课传上去，Token 额度很快就被吃光。

但读视频里最耗资源的环节（语音转写、抽帧去重、过滤遮挡、时间轴对齐、原话与配图拼接），**完全不需要大模型来做，直接挂在自己电脑本地就能自动跑完，不花一分 AI Token**。

蔡伦.skill 把这些重活全部留在本地执行：本地先砍掉约 90% 的静态重复画面并转好逐字稿，**只在最后把极少数真正发生变化的板书/PPT 帧和精简文本交给 AI 做识字与要点提炼**，用极低的 Token 消耗拿到完整带图讲义。

## 看效果

- **输入**：一个装满线下分享课录屏或系列网课的本地文件夹（支持 `.mp4` / `.mov` / `.mkv` / `.ts` 等格式及多层子目录），对 Agent 说一句：「把这些课浓缩成能快速看完的文档」。
- **传统做法**：把视频直接丢给 AI，Token 消耗极高、额度瞬间见底；只转语音，老师写在黑板和 PPT 上的框架、公式、案例全丢；逐帧识字，几十小时视频跑完耗时极长、成本失控；输出纯 `.md` 或 `.txt`，普通人双击根本看不到配图。
- **蔡伦产出**：本地挂着跑完转写与去重，自动砍掉 90% 静态重复画面和老师走动遮挡帧，只对黑板/PPT 真正发生变化的清晰帧识字，将画面原文、关键帧原图与老师逐字原话按时间戳严丝合缝对齐，产出**离线带图 HTML 电子书 + Markdown 讲义**（点击黑板原图放大看小字、支持全文搜索与打印 PDF；多集自动汇总 `00_全课速通总览.html`）。

这不是简单的语音转文字，也不是走马观花的视频摘要。它把“声音里讲的”和“黑板上写的”重新缝合成一本双击就能读完的书。

## 安装与使用

把本目录装入你正在用的 Agent 客户端（Claude Code / Codex / Cursor / Trae CN / WorkBuddy / Qoder 等），直接对它说：

```text
用蔡伦帮我把这批课程视频浓缩成能快速看完的文档：[你的视频文件夹路径]
```

如果视频超过 2 集，蔡伦会先自动体检环境与本机模型位置，**默认先拿最短的 1 集跑通出样稿给你确认**，满意后再全量批量跑完。讲题录屏补充一句「按讲题模式整理成逐题解析」即可自动切换。

## 它做什么 / 不做什么

- **做**：线下分享录屏、黑板板书课、PPT 培训课、系列网课、讲题复盘录屏的批量文档化——本地模型高精度转写（也支持自动秒导同目录现成剪映 `.srt/.vtt`）、哈希防遮挡抽帧、带图离线电子书与全课总览，每阶段幂等可续跑。
- **不做**：纯音频播客（无有效画面）的简单转写、单张图片 OCR、脱离原话的自由发挥改写。

## 双模式输出

| 模式 | 适用视频 | 最终成品 |
|---|---|---|
| **通用课程模式（`lecture`，默认）** | 线下分享课、黑板板书、PPT 培训、讲座回放、系列网课 | `转写结果/课程讲义/{视频名}.html`（双击即看，点图放大、搜关键词、存 PDF）+ `.md`；多集自动汇总 `00_全课速通总览.html` |
| **讲题刷题模式（`qa`）** | 公考、考研、考证、K12 等讲题/复盘录屏 | `转写结果/老师风格解析/{视频名}.txt` + 带图 `.md` / `.html` |

## 工作原理

1. **环境与本机模型体检（`00_doctor.py`）**：一键检查 `ffmpeg`、`faster-whisper`、`pillow` 安装位置，**自动扫描本机已下载的 Whisper 本地模型目录**，统计视频总时长并推荐单集试点对象。
2. **语音转写（`01_asr.py`）**：默认锁定 `medium` 模型保证中文清晰度，支持直接复用本机模型路径；若同目录已有现成 `.srt`/`.vtt` 字幕（如剪映导出），自动 0.1 秒导入跳过转写。
3. **防遮挡哈希抽帧（`02_frames.py`）**：16×16 dhash 砍掉静态重复画面，默认过滤仅闪过 1 帧的老师走动遮挡，并在停留区间取靠后 70% 处完整板书帧（真实 JPEG，跨平台短临时目录）。
4. **变化帧视觉识字（`03_vision_tasks.py` + `04_merge_chunks.py`）**：按分片逐帧提取板书/PPT 文字，支持多子智能体并行与单 Agent 串行降级，严格校验回写条数。
5. **中点对齐、骨架合成与电子书导出（`05_align.py` ~ `10_export_html.py`）**：中点切窗对齐语音；脚本直接填入板书、原图和逐字原话，模型只写速览与要点提炼；质检通过后一键导出离线带图 HTML 电子书与全课总览。

## 诚实边界

- 依赖画面清晰度：远景拍摄、反光严重或字迹极度潦草的黑板板书，视觉识别会产生误差。
- 依赖音频可懂度：现场收音极差或多人同时喧哗的片段，ASR 转写质量会下降。
- 无法替代动手练习：它帮你省下 90% 刷视频找重点的时间，但需要实操的技能仍需自己练。

古人把一车竹简压成几页纸。
蔡伦.skill 把几十小时视频课压成十分钟能看完的文档。

MIT License · Crafted by Doral（多乐）

## 🧰 更多顺手工具（Doral 出品）
## 🧰 More handy tools (by Doral)

| Repo | What it does |
|---|---|
| [Doral-pdf-to-pptx](https://github.com/Doral2026/Doral-pdf-to-pptx) | Turn NotebookLM-style AI slide PDFs into fully editable PPTX |
| [Doral-slides](https://github.com/Doral2026/Doral-slides) | One prompt → fully editable .pptx deck (python-pptx) |
| [Doral-plain-voice](https://github.com/Doral2026/Doral-plain-voice) | Strip AI tone, rewrite like a human (Chinese & English) |
| [Doral-art-poster](https://github.com/Doral2026/Doral-art-poster) | 22 tested art-poster prompt styles, auto-routed |
| [cailun-skill](https://github.com/Doral2026/cailun-skill) | Distill course videos into searchable notes & docs |
| [paoding-skill](https://github.com/Doral2026/paoding-skill) | Distill messy folders & docs into SOP skills |
| [Doral-Addictive-Storytelling](https://github.com/Doral2026/Doral-Addictive-Storytelling) | Audit & rewrite short-video scripts |
| [Doral-ai-daily-gzh](https://github.com/Doral2026/Doral-ai-daily-gzh) | AI news → WeChat article, automated pipeline |
| [Doral-colab-model-suite](https://github.com/Doral2026/Doral-colab-model-suite) | WAV2LIP & IndexTTS suites on Google Colab |

> 全套索引见 [doral.asia](https://doral.asia) · 官网首页 [github.com/Doral2026](https://github.com/Doral2026)

## 关于作者

**多乐Doral** — 专注为办公人群与企业老板打造顺手的 AI 智能体工作台、RAG 知识库、业务台账与实用 Agent Skills。

- GitHub：[https://github.com/Doral2026](https://github.com/Doral2026)
- 微信：`DORAL2026`

---
