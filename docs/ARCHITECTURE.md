# Architecture

*Rayan Djebar · [← Back to overview](../README.md)*

1. [Hardware budget](#1-hardware-budget)
2. [Choosing the model](#2-choosing-the-model)
3. [Engine: three levels of memory](#3-engine-three-levels-of-memory)
4. [The team of agents](#4-the-team-of-agents)
5. [Project mode](#5-project-mode)
6. [Tools](#6-tools)
7. [Sandbox](#7-sandbox)
8. [What brought nothing](#8-what-brought-nothing)

## 1. Hardware budget

Ryzen AI 7 350, 32 GB of RAM, RTX 5060 Laptop (8 GB), NVMe SSD, Windows 11, no administrator rights, everyday applications left open.

| Level | Measured bandwidth | Holds |
|---|---:|---|
| VRAM | 335 GB/s | shared layers, about 2,900 most used experts, KV cache |
| RAM | 65 GB/s | recently used experts, computed by the CPU |
| NVMe SSD | not measured | all 10,240 experts (17 GB store) and a 20 GB embedding table read on demand |

## 2. Choosing the model

A dense model must read all its weights for every token. A mixture of experts reads a small part: Qwen4-35B-A3B activates 8 experts out of 256 per
layer. On this laptop a dense 27B model runs at 4.5 tokens/s; the 35B mixture runs an order of magnitude faster.

| Engine | Model | Tokens/s |
|---|---|---:|
| Ollama 0.40 | dense 27B | 4.5 |
| llama.cpp | Qwen4-35B-A3B, IQ3_S | 24–33 (RAM nearly exhausted, runs interrupted) |
| Ollama 0.40 | Qwen4-35B-A3B, IQ3_S | 35 |
| atomic-engine | Qwen4-35B-A3B, IQ3_S | 55 |
| **Extensa + Windows patch** | Qwen4-35B-A3B, NVFP4 | **68** (first campaign), **86** (final version, quiet machine) |

The compression differs between engines (IQ3_S or NVFP4), so this compares complete solutions, not engines alone.

## 3. Engine: three levels of memory

**Mapped experts on Windows.** The upstream engine could leave its experts on disk on Linux only. The patch adds a thin POSIX layer for the store builder, a
read-only section view instead of `mmap`, `PrefetchVirtualMemory` for clustered reads, and `VirtualUnlock` to give pages back.

**A RAM ceiling that follows the desktop.** Windows counts mapped pages as used memory, unlike the Linux page cache, so free RAM fell to 0.4 GiB. The engine now
caps its working set. A first version adjusted the cap all the time and lost speed, because each adjustment evicts useful pages. The final one moves only when
less than 1.75 GiB is free or more than 5 GiB is unused. When another program suddenly takes 4 GiB, free RAM drops to 1.3 GiB, then recovers to 2.5 in seconds.

**Hybrid checkpoint.** See [ENGINE.md](ENGINE.md).

**Sharing the GPU.** The text model and the picture generator do not fit together in 8 GB. `POST /sleep` empties the VRAM; the generator draws and
stops; the next question wakes the text model.

## 4. The team of agents

[`app/agent.py`](../app/agent.py) uses only the Python standard library. All roles share the same model with different instructions and tools:

| Role | Tools | Rule |
|---|---|---|
| Lead | delegate, project mode, web, video, pictures, PDF, skills | answers simple questions alone, delegates the rest |
| Researcher | web, video, images | reports facts with links and dates |
| Coder | files, shell, Python, packages | iterates until its tests pass |
| Reviewer | reads files, runs its own scripts | never sees the discussion, only the original request |

What the model tends to forget is enforced by the program:

- **Review.** The reviewer starts by itself whenever code or a document changed. In an early test, the lead agent had *invented* a review that never took place.
- **Loops.** The same call repeated three times is refused; a cut answer triggers a short-thinking turn.
- **Fresh start.** An agent that uses its 40 steps restarts with an empty context; files stay, wrong tracks are forgotten.
- **Context.** Old tool results are emptied before the 64k-token window is full.
- **Figures.** Each picture of a PDF is described by a reader that has not seen the text, then compared with the text, twice. Only errors found twice are reported.

## 5. Project mode

A single conversation loses track of a large program. For these, the lead agent calls `build_project`, and the program takes over:

1. **Plan.** An architect writes `PLAN.md` (modules, data structures, exact signatures, hard points), then 3 to 7 steps and 3 to 6 areas to check.
2. **Steps.** Each step gets a new coder with the full request, the plan and a summary of what exists. It writes code and tests.
3. **Gate.** The program, not the model, runs the whole test suite. Failures go to a new coder, twice at most.
4. **Stress tests.** For each area, a coder that did not write the project tries combinations, limits and errors, and fixes the root cause.

Its measured effect is in [EVALUATION.md](EVALUATION.md#large-projects).

## 6. Tools

[`app/outils.py`](../app/outils.py):

- **Web.** Exa, Parallel and Tavily in keyless mode take turns; a service that reaches its limit rests for two minutes. Empty pages are opened again in a real,
  invisible browser with a blank profile. Local network addresses are refused.
- **Video.** yt-dlp downloads the public video; captions come from the site or from Whisper on the CPU. One pass over 32 × 32 thumbnails measures how much the
  picture changes, then 16 to 48 frames are taken at equal steps of *change* instead of time, on the most stable instant of each step.
- **Pictures.** Z-Image Turbo draws, FLUX.2 Klein edits, through ComfyUI started without a window. The model sees the result and can correct its prompt.
- **PDF.** Markdown or HTML, a print theme, headless Chrome. Text size, empty pages, leftover Markdown and unknown words are measured by code. Diagrams are Mermaid blocks:
  the layout is automatic, and a syntax error goes back to the model. When the user asks for a number of pages, the program tightens the layout until it fits.
- **Skills.** Short instruction files loaded when needed. Public ones are installed only from 500 installations up, and their scripts run in the sandbox.
- **Plugins.** Any MCP server; adding one requires the user's approval.

## 7. Sandbox

[`app/bac.py`](../app/bac.py) creates a Windows AppContainer through `ctypes`, without administrator rights: no capability, hence no network; access to one folder and
to a private copy of Python; a job object that limits memory, processes and time and kills everything at the end. Its self-check attempts forbidden actions
(reading a neighbour folder, writing in the profile, opening a socket, allocating 3 GB) and fails if one succeeds.

## 8. What brought nothing

| Attempt | Result |
|---|---|
| Two published LoRA adapters | 8/10 and 5/6 on hard exercises, against 9/10 without them |
| AVX-512 / VNNI build | 57 against 66 tokens/s, within noise |
| Other thread counts | no clear difference from 4 to 8; 12 is slower |
| A larger model (95B, 2-bit) | free RAM below 0.5 GiB, stopped by the safety limit twice |
| A second reading of the text of documents | 8 of 10 planted errors, but none of the real ones; removed |
| Six engine options for speed (context, speculative window, VRAM margin, KV cache) | no gain shown: the reference alone varies more, mostly with free RAM, see [EVALUATION.md](EVALUATION.md#speed) |
