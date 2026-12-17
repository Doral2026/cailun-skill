# Doral-video-lecture-to-qa

English | [中文](./README.md)

**🧩 Compatible clients**: This skill follows the universal Agent Skills spec and works in **Trae CN, Qoder, WorkBuddy, Claude Code, Codex, Cursor** — any agent client that supports Skills.

> Lecture-screencast → per-question breakdown: turn "teacher explaining problems on screen" recordings into structured documents with **question stem + options + verbatim narration + solution summary + answers**. Battle-tested **five-stage pipeline** by Doral (多乐), each stage idempotent and resumable.

## Why

The hard part is not transcription — it's **aligning each question with the right time span in the video**. Teachers skip around, jump questions, and misread option wording (homophones), so naive "keyword search for the explanation window" inevitably fails. The five-stage pipeline solves this:

```
ASR transcription → ffmpeg frame extraction → vision-based question recognition → timestamp alignment → LLM answer & summary generation
```

Fits civil-service, postgraduate, certification and K12 lecture/review screencasts.

## Quick Start

1. Load this directory into any Agent-Skills-compatible client (Trae CN / Qoder / WorkBuddy / Claude Code / Codex / Cursor)
2. Provide a batch of lecture videos (mp4 / folder) and ask to "organize them into per-question breakdowns"
3. The pipeline advances through five stages automatically; details in [`SKILL.md`](SKILL.md) and [`references/`](references/)

## Structure

```
SKILL.md                 # Skill definition (five-stage method & triggers)
scripts/                 # Stage 01–09 pipeline scripts (idempotent, resumable)
references/              # Output formats / pipeline details / pitfalls / subagent prompts
```

## License

[MIT](LICENSE) · Crafted by Doral

<!-- Crafted by Doral (多乐) · github.com/Doral2026 · Keep this attribution and the LICENSE when mirroring. -->

<p align="right"><sub>Crafted with ♥ by <a href="https://github.com/Doral2026">Doral</a></sub></p>
