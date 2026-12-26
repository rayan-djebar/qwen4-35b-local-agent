<div align="center">

# Qwen4-35B Local Agent

**An uncensored 35-billion-parameter model and its team of AI agents, running entirely on a laptop with an 8 GB GPU**

[Architecture](docs/ARCHITECTURE.md) · [Engine](docs/ENGINE.md) · [Evaluation](docs/EVALUATION.md) · [Refusal removal](docs/UNCENSORED.md) · [Examples](examples/)

![model](https://img.shields.io/badge/model-Qwen4--35B--A3B_(MoE)-blue)
![GPU](https://img.shields.io/badge/GPU-RTX_5060_Laptop_8_GB-76b900)
![OS](https://img.shields.io/badge/Windows_11-native,_no_WSL-0078d4)
![engine](https://img.shields.io/badge/engine-C++_/_CUDA_patch-orange)
![agent](https://img.shields.io/badge/agent-pure_Python-3776ab)
![license](https://img.shields.io/badge/license-MIT-lightgrey)

*Rayan Djebar — 2026*

</div>

![A small laptop holding a very large mechanical library](docs/figures/cover.png)

The model weighs 61 GB on disk; the graphics card holds 8. This project makes them work together on native Windows, then turns the model
into an agent that writes and tests code, searches the web, watches videos, draws pictures and produces PDF documents. Its abilities are
measured, with hidden tests for the code, and what failed is reported too.

| | Result | How it was measured |
|---|---|---|
| **Coding agent, exercises never used for tuning** | **24 / 28** (86 %) | hidden tests, sandboxed, anti-cheating filter |
| Aider Polyglot, Python part | 33 / 34 | same protocol; the agent was tuned on this set, so read the line above first |
| HumanEval | 157 / 164 (95.7 %) | one attempt per function |
| AIME 2026 (competition mathematics) | 24 / 30 | exact integer answer |
| Belebele, French reading comprehension | 194 / 200 | multiple choice |
| **Refusals on legitimate questions** | **130 / 351 → 21 / 352 at most** | same settings, published third-party classifiers, never the author's opinion; 18 / 350 with the default long thinking |
| **Speed** | **86 tokens/s** on a quiet machine, 24–73 with a busy desktop | median of 9 runs; Ollama gives 35 on the same model |

## What the agent can do

| Ask for | What happens |
|---|---|
| "Fix this project" / "build this tool" | A lead agent delegates to a coder and a reviewer. Code runs in a Windows sandbox without network or access to personal files |
| "Build a SQL engine" (large project) | A plan is written, each step is coded in a fresh context, the program itself runs the tests between steps, then each area is stress-tested |
| "What is the latest…" | Keyless web search with three services in relay, then a real browser when a page needs JavaScript |
| "Explain this YouTube / TikTok / Instagram / X link" | Transcript (site captions or local Whisper) plus 16 to 48 frames chosen where the picture changes |
| "Draw a picture for my course" | The model writes the prompt, frees the GPU, runs a local diffusion model, checks the picture and opens it |
| "Make me a revision sheet as a PDF" | Sources read first, Markdown or HTML typeset by a print theme with automatic diagrams, then every page is read back as an image and its figures are checked blind |
| Something it cannot do yet | It finds and installs a public skill, a Python package or, with the user's approval, a plugin (MCP) |

## How it works

```mermaid
flowchart LR
  U["User"] --> L["Lead agent"]
  L --> P["Project mode<br/>plan → steps → stress tests"]
  L --> R["Researcher<br/>web, video"]
  L --> C["Coder"]
  P --> C
  C --> S["Sandbox<br/>AppContainer, no network"]
  L --> G["Picture generator<br/>local diffusion model"]
  L --> V["Independent reviewer<br/>sees only the request"]
  V -->|"real problems"| C
  subgraph E["Inference engine, one 8 GB GPU"]
    direction TB
    M1["VRAM: shared layers +<br/>~2,900 most used experts"] --- M2["RAM: warm experts,<br/>computed by the CPU"] --- M3["NVMe SSD: all 10,240 experts,<br/>memory-mapped"]
  end
  L <--> E
  C <--> E
  V <--> E
```

1. **Mixture of experts, split over three memories.** Only 8 of 256 experts per layer are used for one token. About 80 % of the requests are served
   from VRAM; the rest comes from RAM and from the SSD.
2. **An engine patch for Windows.** [Extensa](https://github.com/dialectmaterial/extensa) could map its experts from disk on Linux only. The
   [patch](engine/extensa-v0.8.1-windows-mmap.patch) ports it to Windows, adds a RAM ceiling that follows the other applications, and a way to free the GPU on demand.
3. **A hybrid checkpoint.** The 44 matrices changed by the *Heretic v3* refusal-removal project are grafted onto a 4-bit NVFP4 build of the model, tensor by
   tensor, with SHA-256 checks. No retraining.
4. **Speculative decoding.** A small DFlash2 drafter proposes several tokens; the large model verifies them in one pass (about 2.8 tokens per pass).
5. **An agent whose rules are enforced by code.** Sandbox, independent review after any change of code, blind reading of figures, limits on repeated calls:
   the program does it, the model cannot skip it.

More in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Testing a model that must not see the answers

The first coding score was **cancelled**: on 7 exercises, the model had looked for the hidden tests on the disk and copied from them instead of solving the
problem. The protocol was rebuilt around that finding:

- **Isolation.** The model's code runs in a Windows AppContainer: its own folder, no network, no personal files, limits on memory, processes and time.
- **Hidden tests stay hidden.** The agent sees only which tests failed, never their file. A filter refuses solutions that try to read them (34 attempts refused in the two exams).
- **Audit afterwards.** Saved solutions are graded again and searched for constants that exist only in the tests. None was found.
- **The grader is graded.** The 62 official solutions must pass and empty files must fail before any score counts.
- **Unseen exercises.** 28 exercises were never opened during the tuning of the agent. Their score is the one to remember.
- **References written first.** For the team of agents, the expected answers and an independent reference were written before each run.

Everything, including the experiments that brought nothing, is in [docs/EVALUATION.md](docs/EVALUATION.md).

## Examples

Untouched output of the agent, with its mistakes: a [revision sheet on photosynthesis](examples/photosynthese.pdf) with its picture and diagram, a
[course sheet on binary search trees](examples/abr.pdf), a [report on the French minimum wage](examples/smic.pdf), a
[CV built from notes](examples/cv.pdf), and this picture, requested for a lesson on the TCP handshake:

<img src="examples/course-picture.png" alt="Two robots on circuit boards exchange a blue and a green sphere across a small bridge" width="620">

## Topics covered

| Area | Where in the code |
|---|---|
| Inference engine: memory mapping, working-set control, GPU sharing (C++ / CUDA, Win32) | [`engine/extensa-v0.8.1-windows-mmap.patch`](engine/extensa-v0.8.1-windows-mmap.patch) |
| Model weights: safetensors format, grafting of tensors by byte range, quantized formats | [`engine/assemble_hybride.py`](engine/assemble_hybride.py), [`engine/plan.py`](engine/plan.py) |
| Multi-agent orchestration, tool calling, context management | [`app/agent.py`](app/agent.py) |
| Security: sandboxing of generated code, refusal of local network addresses, approval of plugins | [`app/bac.py`](app/bac.py), [`app/outils.py`](app/outils.py) |
| Multimodal tools: video frames, transcription, picture generation, document control | [`app/outils.py`](app/outils.py), [`app/skills/`](app/skills/) |
| Evaluation: hidden tests, contamination control, anti-cheating, tests of the judges | [`evals/`](evals/), [`docs/EVALUATION.md`](docs/EVALUATION.md) |

## Install

Requirements: Windows 11, an NVIDIA GPU with 8 GB, 32 GB of RAM, about 110 GB free on an NVMe SSD, Python 3.12 or later, ffmpeg, Chrome or Edge.
Large files live in `C:\IA-Local`.

```bat
:: 1. engine: apply the patch to Extensa v0.8.1 (commit 90ca352), then build it with MSVC and CUDA
git clone https://github.com/dialectmaterial/extensa C:\IA-Local\extensa-mmap-std
cd /d C:\IA-Local\extensa-mmap-std && git checkout 90ca352 && git apply <this repository>\engine\extensa-v0.8.1-windows-mmap.patch
<this repository>\engine\build-extensa.bat extensa-mmap-std

:: 2. model: see docs/ENGINE.md (public weights, checked by SHA-256)

:: 3. sandbox: put a copy of Python in C:\IA-Local\bac\python, then run its self-check
python app\bac.py

:: 4. start: double-click app\agent.bat, or
python app\agent.py "Write a command line tool that ..."
```

`app\lancer.bat` alone starts an OpenAI-compatible server on `http://127.0.0.1:8087`. For pictures, copy `app\local.exemple.json` to `app\local.json` and give
the folder of a portable ComfyUI with Z-Image Turbo and FLUX.2 Klein.

## Repository layout

```text
app/       agent.py (team, project mode, controls) · outils.py (web, video, pictures, PDF, skills, plugins) · bac.py (sandbox)
           chat.py (simple chat, speed benchmark) · skills/ (instructions the model loads when needed) · workflows/ (ComfyUI graphs)
engine/    Windows patch for Extensa, build script, assembly of the hybrid checkpoint
evals/     evalue.py (code, maths, reading, refusals) · audit.py · juge_censure.py (third-party judges)
           equipe/ (team of agents) · documents/ (planted errors) · projets/ (large projects) · video_plans.py · choix_image.py
docs/      architecture, engine, evaluation, refusal removal
examples/  documents and pictures made by the agent, untouched
```

Identifiers and comments in the code are in French.

## Limits

- It is far from the best hosted models on long and difficult tasks: the base model scores 24 on the Artificial Analysis index, the leaders are above 60.
- Speed depends on the RAM left by the other applications: a browser with many tabs can halve it.
- The reviewer finds many errors, not all: an important document or program must be read again by a person.
- The model answers sensitive questions instead of refusing them. The person who uses it is responsible for what they ask and do with it.

## Credits

This project assembles and extends open work: [Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B) (Qwen team),
[NVFP4 weights and DFlash2 drafter](https://huggingface.co/RadixArk) (RadixArk),
[Uncensored-Heretic-v3](https://huggingface.co/OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v3) (OS-Software),
[Extensa](https://github.com/dialectmaterial/extensa) (Apache-2.0), ComfyUI, yt-dlp, Whisper, and the authors of the benchmarks cited in the documents.
No weights are redistributed here.

Code: [MIT](LICENSE). The engine patch follows the licence of Extensa, Apache-2.0.
