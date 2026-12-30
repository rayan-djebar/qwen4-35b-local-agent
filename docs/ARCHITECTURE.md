# Architecture

*Rayan Djebar · [← Back to overview](../README.md)*

1. [Hardware budget](#1-hardware-budget)
2. [Choosing the model](#2-choosing-the-model)
3. [Engine: three levels of memory](#3-engine-three-levels-of-memory)
4. [The agent: Qwen Code instead of a homemade one](#4-the-agent-qwen-code-instead-of-a-homemade-one)
5. [The extension](#5-the-extension)
6. [Tools](#6-tools)
7. [Permissions and sandbox](#7-permissions-and-sandbox)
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

The weights come from [Swift](https://huggingface.co/ukisai/Swift-Qwen4-35B-A3B), a version of the same model that thinks about 54 % less according to its authors, in its uncensored
edition by OS-Software. Thinking stays on by default: the model reasons before it answers.

## 3. Engine: three levels of memory

**Mapped experts on Windows.** The upstream engine could leave its experts on disk on Linux only. The patch adds a thin POSIX layer for the store builder, a
read-only section view instead of `mmap`, `PrefetchVirtualMemory` for clustered reads, and `VirtualUnlock` to give pages back.

**A RAM ceiling that follows the desktop.** Windows counts mapped pages as used memory, unlike the Linux page cache, so free RAM fell to 0.4 GiB. The engine now
caps its working set. A first version adjusted the cap all the time and lost speed, because each adjustment evicts useful pages. The final one moves only when
less than 1.75 GiB is free or more than 5 GiB is unused. When another program suddenly takes 4 GiB, free RAM drops to 1.3 GiB, then recovers to 2.5 in seconds.

**Checkpoint.** Assembled from public parts, see [ENGINE.md](ENGINE.md).

**Long conversations.** The context window is 262,144 tokens, with its cache compressed to 4 bits. The part of the conversation that did not change is reused, including from the disk.

**Sharing the GPU.** The text model and the picture generator do not fit together in 8 GB. `POST /sleep` empties the VRAM; the generator draws and
stops; the next question wakes the text model.

## 4. The agent: Qwen Code instead of a homemade one

The first version of this project had its own team of agents ([`app/ancien-agent`](../app/ancien-agent/agent.py)). It did well on short exercises and failed on large programs: 0 / 26,
0 / 26 and 3 / 33 hidden tests. The public [harness leaderboard](https://huggingface.co/spaces/harness-hub/harness-leaderboard) shows that the same model does much better inside established
agents, so the model was not the main problem. Three design errors stood out:

| Homemade agent | Established agents |
|---|---|
| erased the reasoning of the model at every turn | keep it, as the authors of the model recommend |
| rewrote the history on the way, so everything was read again | keep a stable history, summarised only near the end of the window |
| cut a project into short separate sessions | work in one continuous thread |

[Qwen Code](https://github.com/QwenLM/qwen-code), written by the authors of the model, replaced it. Among the agents compared for this choice, it had the best public score with this model on
large repositories. The measured effect is in [EVALUATION.md](EVALUATION.md#large-projects).

## 5. The extension

Everything specific to this project is one Qwen Code extension ([`qwen-extension.json`](../app/qwen-extension.json)), installed and removed as a block:

| Part | Content |
|---|---|
| Commands | `/projet` (large project), `/script`, `/verifie`, `/corrige` (errors found by the user), `/cherche`, `/video`, `/pdf`, `/image` |
| Skills | instructions loaded only when needed: shell scripts, research, PDF, pictures, public posts |
| Sub-agents | `relecteur` (independent checker, never edits) and `chercheur` (sourced research) |
| Tools | the MCP servers below |
| [`QWEN.md`](../app/QWEN.md) | seven short rules, among them: never present as done something that was not run |

[Superpowers](https://github.com/obra/superpowers) (MIT), a public set of working methods for coding agents, is installed next to it. Its context file named tools that do not exist in
Qwen Code; a corrected version is in [`app/superpowers`](../app/superpowers/QWEN.md).

**Every permanent instruction is paid for at each request.** Tools are announced by name and loaded on demand, and unrelated skills of the machine are hidden: the starting context fell from
19,400 to 11,400 tokens.

**Shell scripts.** The machine has three shells: Bash, PowerShell 5.1 and CMD. The skill [`scripts-shell`](../app/skills/scripts-shell/SKILL.md) lists their traps and requires a check by
[ShellCheck](https://www.shellcheck.net) or [PSScriptAnalyzer](https://github.com/PowerShell/PSScriptAnalyzer), then a real run.

## 6. Tools

[`app/outils.py`](../app/outils.py), served to any MCP client by [`app/serveur_mcp.py`](../app/serveur_mcp.py):

- **Web.** Exa, Parallel and Tavily in keyless mode take turns; a service that reaches its limit rests for two minutes. Empty pages are opened again in a real,
  invisible browser with a blank profile. Local network addresses are refused.
- **Video.** yt-dlp downloads the public video; captions come from the site or from Whisper on the CPU. One pass over 32 × 32 thumbnails measures how much the
  picture changes, then 16 to 48 frames are taken at equal steps of *change* instead of time, on the most stable instant of each step.
- **Pictures.** Z-Image Turbo draws, FLUX.2 Klein edits, through ComfyUI started without a window. The model sees the result and can correct its prompt.
- **PDF.** Markdown or HTML, a print theme, headless Chrome. Text size, empty pages, leftover Markdown and unknown words are measured by code. Diagrams are Mermaid blocks:
  the layout is automatic, and a syntax error goes back to the model. When the user asks for a number of pages, the program tightens the layout until it fits.
- **Browser and documentation.** Two public MCP servers: a real browser, and up-to-date library documentation.

## 7. Permissions and sandbox

The agent works directly on the machine, so **it asks for approval before each command and each edit**. This is the default setting; it was switched off only for unattended tests.

**Large projects.** [`projet.bat`](../app/projet.bat) opens Qwen Code in a Docker container ([`Dockerfile`](../app/bac-a-sable/Dockerfile)), where it works without asking. It sees only the folder of the project. The firewall set by
[`entree.sh`](../app/bac-a-sable/entree.sh) leaves the internet and the model open, and closes the local network and the other services of the computer; the agent then loses all administrator rights. When it wants to stop, a hook
([`controle-fin.sh`](../app/bac-a-sable/controle-fin.sh)) runs the check of the project and sends the errors back. It also refuses to end until a reviewer has passed after the last change, four times at most. The scores are in [EVALUATION.md](EVALUATION.md#large-projects).

The graders of this repository run code written by the model without supervision. They use [`app/bac.py`](../app/bac.py), which creates a Windows AppContainer through `ctypes`, without administrator rights: no capability, hence no network; access to one folder and
to a private copy of Python; a job object that limits memory, processes and time and kills everything at the end. Its self-check attempts forbidden actions
(reading a neighbour folder, writing in the profile, opening a socket, allocating 3 GB) and fails if one succeeds.

## 8. What brought nothing

| Attempt | Result |
|---|---|
| The homemade team of agents on large programs | 0 / 26, 0 / 26, 3 / 33; replaced |
| [Strata](https://github.com/Niko1221/Strata), another engine, at 128k context | 26 tokens/s against 53–66 for Extensa: its experts need 9.35 GiB of free RAM, this laptop has 4 to 5 left |
| Muse Glimmer 1.5 30B, 2 bits, without refusals | 9 tokens/s and 4 / 33 on the Python interpreter |
| Lessons drawn from past errors, then real test files downloaded before writing any case | 10 / 33 and 15 / 33 on the Python interpreter, 8 / 29 in Bash: no better than the shortest method |
| The drafter trained for Swift | 71 tokens/s against 76–80 with the general one |
| Two published LoRA adapters | 8/10 and 5/6 on hard exercises, against 9/10 without them |
| AVX-512 / VNNI build | 57 against 66 tokens/s, within noise |
| Other thread counts | no clear difference from 4 to 8; 12 is slower |
| A larger model (95B, 2-bit) | free RAM below 0.5 GiB, stopped by the safety limit twice |
| A second reading of the text of documents | 8 of 10 planted errors, but none of the real ones; removed |
| Six engine options for speed (context, speculative window, VRAM margin, KV cache) | no gain shown: the reference alone varies more, mostly with free RAM, see [FIRST_AGENT.md](FIRST_AGENT.md#speed) |
