# CaiLun.skill · 蔡伦

"Compress dozens of hours of unwatched video courses into a readable book you can finish in ten minutes."

Distills recorded workshops, whiteboard lectures, slide-based training sessions, and exam review videos into structured, searchable local documents with embedded keyframes and verbatim transcripts.

Built on the universal Agent Skills specification. Runs in Claude Code, Codex, Cursor, Trae CN, WorkBuddy, Qoder, Gemini CLI, and other skills-compatible runtimes.

[中文](./README.md) · [English](./README.en.md)

## What It Produces

- **Input**: A local folder of recorded workshops or course videos (`.mp4`, `.mov`, `.mkv`, `.ts`, `.flv`, `.m4v`, `.webm`, `.avi`, including nested subfolders) with one sentence: "Condense these lectures into quick-read study notes."
- **Naive approaches**: Audio-only transcription loses every whiteboard diagram, formula, and slide; frame-by-frame OCR on 20 hours of video is painfully slow and expensive.
- **CaiLun output**: Eliminates ~90% of redundant static frames via perceptual hashing (dhash), extracts text only from frames where the board or slides actually changed, aligns visuals with verbatim speech via midpoint windowing, and produces illustrated Markdown study notes (plus an optional exam Q&A mode).

Not a raw transcript. Not a shallow summary. It stitches what was spoken and what was written on the board back into a single readable document.

## Usage

Install this skill directory into your Agent client and say:

```text
Use cailun-skill to condense these course videos into readable notes: [your video folder path]
```

For exam-review screen recordings (multiple-choice walkthroughs), add "use qa mode" to produce per-question structured walkthroughs.

## Scope

- **Does**: Batch-distill recorded offline workshops, whiteboard/slide courses, internal trainings, and exam-review videos into illustrated local Markdown notes or Q&A walkthroughs, with full checkpoint resume.
- **Does not**: Transcribe audio-only podcasts without meaningful visuals, run single-image OCR, or rewrite the speaker's original wording.

## Dual Modes

| Mode | Best For | Deliverable |
|---|---|---|
| **Lecture Mode (`lecture`, default)** | Offline workshops, whiteboard talks, slide courses, webinars, internal trainings | `转写结果/课程讲义/{video}.md` (3-min TL;DR, timestamped TOC, embedded keyframes, board/slide text, distilled takeaways, collapsible verbatim speech) |
| **Q&A Mode (`qa`)** | Screen-recorded exam walkthroughs with numbered multiple-choice questions | `转写结果/老师风格解析/{video}.txt` + companion illustrated `.md` |

## How It Works

1. **Environment & Workspace Check (`00_doctor.py`)**: Verifies `ffmpeg`, `faster-whisper`, `pillow`, hardware acceleration, video discovery, and existing checkpoints.
2. **Full ASR Transcription (`01_asr.py`)**: Local `faster-whisper` transcription with timestamps, auto CUDA/CPU detection, multi-process support, and resume checkpoints.
3. **Hash-Deduplicated Keyframes (`02_frames.py`)**: Extracts frames at fixed intervals and collapses static runs via 16x16 dhash, saving real JPEGs with cross-platform short temp directories.
4. **Change-Frame Vision Extraction (`03_vision_tasks.py` + `04_merge_chunks.py`)**: Reads only deduplicated change frames in bounded chunks (supports both parallel subagents and single-agent sequential fallback) with strict frame-count verification.
5. **Midpoint Alignment, Skeleton Fill & QC (`05_align.py` – `09_qc.py`)**: Splits speech windows at midpoints between adjacent content blocks; scripts fill verbatim speech and keyframes directly while the model writes only summaries/answers; automated QC blocks placeholders, missing images, or schema drift.

## Honest Limits

- Visual accuracy depends on video clarity: distant camera angles, heavy glare, or illegible handwriting on whiteboards will introduce OCR noise.
- Audio accuracy depends on recording quality: severe room echo or overlapping crowd noise degrades ASR fidelity.
- It saves 90% of video-watching time, not the hands-on practice required to master a skill.

Cai Lun compressed carts of bamboo slips into a few sheets of paper.
CaiLun.skill compresses dozens of hours of video courses into a document you can read in ten minutes.

MIT License · Crafted by Doral

## About the Author

**Doral (`多乐Doral`)** — builds practical AI agent workbenches, RAG knowledge bases, business ledgers and reusable Agent Skills for office teams and business owners.

- GitHub: [https://github.com/Doral2026](https://github.com/Doral2026)
- WeChat: `DORAL2026`

---

