---
author: Doral (多乐)
source: https://github.com/Doral2026/cailun-skill
name: cailun-skill
description: 蔡伦.skill (CaiLun) —— 视频课程与线下录屏浓缩蒸馏器。把没时间看的长视频课、线下分享录屏、内部培训、系列网课或讲题复盘视频，通过本地 ASR 语音转写（支持自动定位本机模型路径及现成剪映 SRT/VTT 秒导入）+ 画面哈希去重抽帧（只抓黑板/PPT 变化帧并过滤走动遮挡）+ 变化帧视觉识字 + 中点切窗对齐，蒸馏成带关键帧原图的速读 Markdown 与双击即看的离线 HTML 电子书（多集自动汇总全课总览）。当用户提到"没时间看这些课""把线下分享/录屏浓缩成文档""提取视频里的黑板/PPT 和老师讲解""把这批网课做成讲义/笔记""把讲题录屏整理成逐题解析"，或给了一批视频文件夹（mp4/mov/mkv/ts 等）要求快速浓缩成可读文档时，必须使用本技能。不适用于纯语音播客（无有效画面）、单张图片 OCR 或纯文字摘要。
---

# 蔡伦.skill · CaiLun

把几十小时没空看的视频课，压成十分钟能读完的书。

**核心设计原则（本地挂跑、极省 Token）**：直接把整批视频丢给 AI 读画面和听音频是最消耗 Token 的操作；蔡伦.skill 把语音转写、哈希去重抽帧（砍掉约 90% 静态废帧）、时间戳对齐与原话配图填充全部放在本机后台执行，**不消耗大模型 Token**，只把极少数真正发生变化的板书/PPT 帧和精简文本交给 AI 做识字与要点提炼。

本技能面向两类真实场景，共用同一套幂等、可断点续跑的流水线：
- **通用课程模式（`lecture`，默认）**：线下分享录屏、黑板板书课、PPT 干货课、内部培训、系列网课 → 产出**带关键帧原图的 Markdown 讲义 + 双击即看的离线 HTML 电子书**（多集自动生成 `00_全课速通总览.html`）。
- **讲题刷题模式（`qa`）**：老师对着屏幕讲选择题的复盘录屏（公考、考研、考证、K12 等） → 产出**题干 + 选项 + 老师逐字原话 + 思路总结 + 答案**的逐题解析（`转写结果/老师风格解析/{视频名}.txt` 及伴生带图 `.md` / `.html`）。

## 运行铁律（先读再动手）

1. **单集试点原则（视频 > 2 集时必用）**：发现工作区有 3 个及以上视频时，先汇报总视频数、总时长与预计耗时，**默认只拿最短的那 1 集（用 `--only <视频名>`）跑通全流程出样稿**，给用户看一眼确认满意，再一键批量跑完剩下全部，杜绝盲等几小时返工。
2. **本地模型清晰度底线**：本地 ASR 默认锁定 `medium` 模型（确保中文清晰度、压低同音错字），不要为了省几分钟擅自降级到 `tiny`/`base`；先跑 `00_doctor.py` 查明本机依赖位置与已缓存本地模型路径，缺什么先安装，有本地模型直接复用。若同目录已有现成同名 `.srt`/`.vtt`（如剪映导出），`01_asr.py` 会自动 0.1 秒导入，无需重跑。
3. **只对哈希变化帧识字 + 防走动遮挡**：`02_frames.py` 用 16×16 dhash 砍掉 90% 静态废帧，默认过滤仅闪过 1 帧的老师走动遮挡（`--min-stay 2`），并在停留区间取靠后 70% 位置（老师先写后讲，板书最完整）。
4. **中点切窗 + 脚本填原话与配图**：以相邻内容块帧时间中点切分语音窗口；板书原文、关键帧原图、老师逐字原话全部由脚本填入骨架，模型只负责写“一句话速览 + 章节要点提炼”（或“答案判定 + 思路总结”），保证原话 100% 保真。

## 执行顺序

### Step 0　环境、本机模型与工作区体检（必跑）
```bash
python3 scripts/00_doctor.py --root <工作区>
```
检查 Python、`ffmpeg`、`faster-whisper`、`pillow`（`pypinyin` 可选）在本机的安装位置，**自动扫描本机已下载的 Whisper 本地模型目录与体积**，统计工作区所有常见格式视频（递归支持 `.mp4/.mov/.mkv/.ts/.flv/.m4v/.webm/.avi`）、现成 `.srt/.vtt`、总时长，并在视频 > 2 个时给出单集试点推荐。

### Step 1　ASR 语音全转写（或现成字幕秒导入）
```bash
python3 scripts/01_asr.py --root <工作区> [--model medium|<本机模型路径>] [--hf-endpoint <国内镜像>] [--language zh|auto] [--only <试点视频名>]
```
同目录有同名 `.srt`/`.vtt` 时直接秒导；其余走本机 `faster-whisper`（默认 `medium`），国内网络下载慢可传 `--hf-endpoint`；外语课传 `--language auto`（或 `en`），后续提炼阶段自动走**双语模式**（原话与板书保留原语种，速览与章节要点直接输出中文）。

### Step 2　抽帧 + 防遮挡哈希去重
```bash
python3 scripts/02_frames.py --root <工作区> [--fps 0.25] [--threshold 28] [--min-stay 2] [--roi full|center] [--only <试点视频名>]
```
真实 JPEG 落盘至 `转写结果/frames/{视频名}/qNNNN.jpg`。录屏 PPT 用默认 `--roi full`；**线下实拍教室（四周有听众走动/人头晃动）传 `--roi center`**，仅对画面中心 60% 区域算哈希。

### Step 3　视觉识别（分片执行）
```bash
python3 scripts/03_vision_tasks.py --root <工作区> --mode <lecture|qa> [--size 60]
# 按 references/subagent-prompts.md 执行每个 task_NNNN.json -> _chunk_NNNN.json
python3 scripts/04_merge_chunks.py --root <工作区> --mode auto
```
要点：**每次只读一张图**；每帧一条记录，写盘后核对条数；支持并发时每波 8~10 个子智能体，**不支持并发时按 `task_0001.json` 顺序串行执行**，一切以磁盘文件为准。

### Step 4　中点切窗对齐
```bash
python3 scripts/05_align.py --root <工作区> --mode auto
```

### Step 5　骨架 + dump + 提炼 + 合成成品
```bash
python3 scripts/06_skeleton.py --root <工作区> --mode auto
python3 scripts/07_dump.py     --root <工作区> --mode auto
# 按 references/subagent-prompts.md 写出 _answers/{视频名}.json
python3 scripts/08_merge_answers.py --root <工作区> --video <视频名> --mode auto
```

### Step 6　全量质检 + 导出离线带图电子书（交付前必跑）
```bash
python3 scripts/09_qc.py --root <工作区> --mode auto
python3 scripts/10_export_html.py --root <工作区> --mode auto [--embed-images]
```
`09_qc.py` 通过后，运行 `10_export_html.py` 一键导出**双击浏览器即可打开的离线带图 HTML 电子书**（左侧目录 + 点击黑板原图放大灯箱 + 顶部关键词搜索 + 折叠原话 + 打印 PDF）；多集课程自动汇总生成 `00_全课速通总览.md` 与 `00_全课速通总览.html`。如需单文件发微信或手机阅读，加 `--embed-images`。

## 交付清单与汇报口径

- **通用课程模式成品**：`转写结果/课程讲义/{视频名}.html`（双击即看）+ `{视频名}.md`；多集附 `00_全课速通总览.html` / `.md`
- **讲题模式成品**：`转写结果/老师风格解析/{视频名}.txt` + 带图 `.md` / `.html`
- **汇报要求**：明确给出处理视频数、关键帧去重比例、成品章节/题数、未确定或静音项的具体原因，以及本机模型与成品路径。
