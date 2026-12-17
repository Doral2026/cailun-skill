# Doral-video-lecture-to-qa

English | [中文](./README.md)

**🧩 Compatible clients**: This skill follows the universal Agent Skills spec and works in **Trae CN, Qoder, WorkBuddy, Claude Code, Codex, Cursor** — any agent client that supports Skills.

> **Video-course distiller**: distill any systematic video course — recorded lectures, training screencasts, talks, online classes — into local documents (handouts, per-question breakdowns, notes) that become **searchable, reusable local knowledge assets**. Battle-tested **five-stage idempotent pipeline** by Doral (多乐): ASR transcription → ffmpeg frame extraction → visual recognition → timestamp alignment → LLM organization, each stage idempotent and resumable.

## The missing video→document step

Plenty of skills do "document→distillation" — knowledge bases, RAG, note summarization — but they all share one premise: **the document is already in hand**. Meanwhile, much of the best knowledge lives in **video**: recorded courses, training screencasts, lectures, online classes. The video→document step is slow and hard — timestamp alignment, structuring, turning spoken language into written prose — and few explain how to actually do it. This skill fills exactly that overlooked gap: **the documentation entry point for video courses**. Once distilled into local documents, plug them into whatever retrieval, RAG, or note-taking tool you prefer.

## Typical scenario: lecture screencast → per-question breakdown

Turn "teacher explaining problems on screen" recordings into structured documents with **question stem + options + verbatim narration + solution summary + answers** — the pipeline's first battle-tested scenario, and the same framework distills any systematic course video.

The hard part is not transcription — it's **aligning each question with the right time span in the video**. Teachers skip around, jump questions, and misread option wording (homophones), so naive "keyword search for the explanation window" inevitably fails. The five-stage pipeline solves this:

```
ASR transcription → ffmpeg frame extraction → vision-based question recognition → timestamp alignment → LLM answer & summary generation
```

Fits civil-service, postgraduate, certification and K12 lecture/review screencasts.

## Quick Start

1. Load this directory into any Agent-Skills-compatible client (Trae CN / Qoder / WorkBuddy / Claude Code / Codex / Cursor)
2. Provide a batch of course videos (mp4 / folder) and ask to "organize them into per-question breakdowns" (Q&A scenario) or "distill this course into handouts/notes"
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
