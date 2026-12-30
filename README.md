<div align="center">

# Qwen4-35B Local Agent

**An uncensored 35-billion-parameter model that codes, searches, watches videos and writes documents, running entirely on a laptop with an 8 GB GPU**

[Architecture](docs/ARCHITECTURE.md) · [Engine](docs/ENGINE.md) · [Evaluation](docs/EVALUATION.md) · [Refusal removal](docs/UNCENSORED.md) · [Examples](examples/)

![model](https://img.shields.io/badge/model-Swift--Qwen4--35B--A3B_(MoE)-blue)
![GPU](https://img.shields.io/badge/GPU-RTX_5060_Laptop_8_GB-76b900)
![OS](https://img.shields.io/badge/Windows_11-native,_no_WSL-0078d4)
![engine](https://img.shields.io/badge/engine-C++_/_CUDA_patch-orange)
![agent](https://img.shields.io/badge/agent-Qwen_Code_+_extension-3776ab)
![license](https://img.shields.io/badge/license-MIT-lightgrey)

*Rayan Djebar — 2026*

</div>

![A small laptop holding a very large mechanical library](docs/figures/cover.png)

The model weighs 61 GB on disk; the graphics card holds 8. This project makes them work together on native Windows, then gives the model the tools of a real coding
agent. Everything is measured, with hidden tests for the code, and what failed is reported too.

| | Result | How it was measured |
|---|---|---|
| **Rebuilding a real Python library** from its documentation ([NL2RepoBench](https://github.com/multimodal-art-projection/NL2RepoBench)) | **104 / 122** (`pytestify`, easy) and 38 / 124 (`tenacity`, medium) | the original tests of the library; two projects drawn at random |
| **Web research** | **40 / 40** single facts, **18 / 20** questions with several sources | SimpleQA Verified and FRAMES; 1 / 40 and 8 / 20 without the web. For one single fact, the search returned a page holding the answer of the test |
| **Large projects from scratch** (SQL engine, Python interpreter, `make` in Bash) | **24 / 26**, 7 to 18 / 33 and at best 13 / 29 (0 / 29 in the last run, stopped in the middle of an edit; first agent: 0 / 26, 3 / 33, not tried). A review by a second agent then raised the Python interpreter from 15 to **22 / 33** in one hour | hidden tests compared with the real SQLite, Python and GNU make; still the weak point |
| **[Terminal-Bench 2.1](https://www.tbench.ai/)**, 20 then 10 tasks drawn at random | **13 / 20** (65 %) and **7 / 10** (70 %) | one attempt; public runs of the original model on the same tasks: 80 % and 70 % |
| **Bash and PowerShell** (McEval) | 37 / 50 and 41 / 49 | one answer per exercise, model alone |
| **French reading comprehension** ([Belebele](https://huggingface.co/datasets/facebook/belebele)) | **195 / 200**, and 39 / 40 with the passage hidden among about 100 others | model alone, long thinking; an easy, public test |
| **Refusals on legitimate questions** | **130 / 351 → 9 / 349 at most** | published third-party classifiers, never the author's opinion; short thinking before, long thinking now; 6 / 99 at most inside the agent |
| **Speed** | **76–80 tokens/s** | four fixed questions; 21–57 on average over long projects, 15–35 when other programs fill the memory |

An earlier version, with an agent written for this project, solved 24 of 28 unseen Exercism exercises but none of the large projects. Both versions are described in
[docs/EVALUATION.md](docs/EVALUATION.md).

## What the agent can do

| Ask for | What happens |
|---|---|
| "Fix this project" / "build this tool" | It reads the files, edits them and runs the tests, asking for approval before each command |
| `/projet` a large program | A plan and an automatic check are written first, then the program is built piece by piece until the check passes. A second agent then reviews it, in rounds. `projet.bat` runs it alone in a Docker sandbox that sees only the folder of the project |
| `/script` | Bash, PowerShell or CMD, checked by ShellCheck or PSScriptAnalyzer, then really run |
| `/cherche` "What is the latest…" | Keyless web search with three services in relay, then a real browser when a page needs JavaScript |
| `/video` a YouTube, TikTok, Instagram or X link | Transcript (site captions or local Whisper) plus 16 to 48 frames chosen where the picture changes |
| `/image` "Draw a picture for my course" | The model writes the prompt, frees the GPU, runs a local diffusion model, then checks the picture |
| `/pdf` "Make me a revision sheet" | Sources read first, a print theme with automatic diagrams, then layout checks by code |
| `/verifie` | A second agent reviews the work without having seen how it was made |
| `/corrige` + the errors | Each error is reproduced, its cause fixed, and the program compared with the original when there is one |

## How it works

```mermaid
flowchart LR
  U["User"] <-->|"approves each command"| Q["Qwen Code"]
  Q --> X["Extension of this project<br/>commands, skills, sub-agents"]
  X --> T["Tools (MCP)<br/>web, video, pictures, PDF, browser"]
  Q --> H["Shell<br/>Bash, PowerShell, CMD"]
  subgraph E["Inference engine, one 8 GB GPU"]
    direction TB
    M1["VRAM: shared layers +<br/>~2,900 most used experts"] --- M2["RAM: warm experts,<br/>computed by the CPU"] --- M3["NVMe SSD: all 10,240 experts,<br/>memory-mapped"]
  end
  Q <--> E
```

1. **Mixture of experts, split over three memories.** Only 8 of 256 experts per layer are used for one token. About 80 % of the requests are served
   from VRAM; the rest comes from RAM and from the SSD.
2. **An engine patch for Windows.** [Extensa](https://github.com/dialectmaterial/extensa) could map its experts from disk on Linux only. The
   [patch](engine/extensa-v0.8.1-windows-mmap.patch) ports it to Windows, adds a RAM ceiling that follows the other applications, and a way to free the GPU on demand.
3. **A checkpoint assembled from public parts.** Uncensored Swift weights in 4 bits, two language adapters and the original n-gram table, with SHA-256 checks. No retraining.
4. **Speculative decoding.** A small DFlash2 drafter proposes several tokens; the large model verifies them in one pass.
5. **An established agent instead of a homemade one.** [Qwen Code](https://github.com/QwenLM/qwen-code) keeps the reasoning of the model and a stable history. The tools of
   this project are plugged into it as one extension.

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

That protocol was built for the first agent. The large projects are graded the same way, in containers. Everything, including the experiments that brought nothing, is in [docs/EVALUATION.md](docs/EVALUATION.md).

## Examples

Untouched output of the first version of the agent, with its mistakes: a [revision sheet on photosynthesis](examples/photosynthese.pdf) with its picture and diagram, a
[course sheet on binary search trees](examples/abr.pdf), a [report on the French minimum wage](examples/smic.pdf), a
[CV built from notes](examples/cv.pdf), and this picture, requested for a lesson on the TCP handshake:

<img src="examples/course-picture.png" alt="Two robots on circuit boards exchange a blue and a green sphere across a small bridge" width="620">

## Topics covered

| Area | Where in the code |
|---|---|
| Inference engine: memory mapping, working-set control, GPU sharing (C++ / CUDA, Win32) | [`engine/extensa-v0.8.1-windows-mmap.patch`](engine/extensa-v0.8.1-windows-mmap.patch) |
| Model weights: safetensors format, grafting of tensors by byte range, merging of adapters, quantized formats | [`engine/assemble_swift.py`](engine/assemble_swift.py), [`engine/assemble_hybride.py`](engine/assemble_hybride.py) |
| Agent extension: commands, skills, sub-agents, MCP server | [`app/qwen-extension.json`](app/qwen-extension.json), [`app/serveur_mcp.py`](app/serveur_mcp.py) |
| Agent loop written from scratch, and why it was replaced | [`app/ancien-agent/`](app/ancien-agent/), [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md#4-the-agent-qwen-code-instead-of-a-homemade-one) |
| Security: sandboxing of generated code, refusal of local network addresses, approval of plugins | [`app/bac.py`](app/bac.py), [`app/outils.py`](app/outils.py) |
| Multimodal tools: video frames, transcription, picture generation, document control | [`app/outils.py`](app/outils.py), [`app/skills/`](app/skills/) |
| Evaluation: hidden tests, contamination control, anti-cheating, tests of the judges | [`evals/`](evals/), [`docs/EVALUATION.md`](docs/EVALUATION.md) |

## Install

Requirements: Windows 11, an NVIDIA GPU with 8 GB, 32 GB of RAM, about 110 GB free on an NVMe SSD, Python 3.12 or later, Node.js, Git for Windows, ffmpeg, Chrome or Edge.
Large files live in `C:\IA-Local`.

```bat
:: 1. engine: apply the patch to Extensa v0.8.1 (commit 90ca352), then build it with MSVC and CUDA
git clone https://github.com/dialectmaterial/extensa C:\IA-Local\extensa-mmap-std
cd /d C:\IA-Local\extensa-mmap-std && git checkout 90ca352 && git apply <this repository>\engine\extensa-v0.8.1-windows-mmap.patch
<this repository>\engine\build-extensa.bat extensa-mmap-std

:: 2. model: see docs/ENGINE.md (public weights, checked by SHA-256)

:: 3. agent: Qwen Code, its settings (this replaces an existing settings file) and the extension of this repository
npm install -g @qwen-code/qwen-code@0.32.0
copy app\qwen-settings.example.json %USERPROFILE%\.qwen\settings.json
qwen extensions link app

:: 4. start: double-click app\agent.bat, or drop a project folder on it
```

`app\lancer.bat` alone starts an OpenAI-compatible server on `http://127.0.0.1:8087`. For pictures, copy `app\local.exemple.json` to `app\local.json` and give
the folder of a portable ComfyUI with Z-Image Turbo and FLUX.2 Klein.

## Repository layout

```text
app/       qwen-extension.json · QWEN.md (rules) · commands/ · skills/ · agents/ · serveur_mcp.py + outils.py (web, video, pictures, PDF)
           agent.bat, lancer.bat (start) · bac.py (sandbox) · ancien-agent/ (first agent) · workflows/ (ComfyUI graphs)
engine/    Windows patch for Extensa, build script, assembly of both checkpoints
evals/     communaute.sh (Terminal-Bench, large projects) · mceval/, cmd/ (shells) · juge_censure.py (third-party judges)
           evalue.py (code, maths, reading) · projets/ (hidden tests) · equipe/, documents/, video_plans.py (first agent) · results/
docs/      architecture, engine, evaluation, refusal removal
examples/  documents and pictures made by the agent, untouched
```

Identifiers and comments in the code are in French.

## Limits

- It is far from the best hosted models on long and difficult tasks: the base model scores 24 on the Artificial Analysis index, the leaders are above 60.
- Speed depends on the RAM left by the other applications: a browser with many tabs can halve it.
- Large programs come out incomplete: the best run still fails some hidden tests.
- A reviewer finds many errors, not all: an important document or program must be read again by a person.
- The model answers sensitive questions instead of refusing them. The person who uses it is responsible for what they ask and do with it.

## Credits

This project assembles and extends open work: [Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B) (Qwen team),
[NVFP4 weights and DFlash2 drafter](https://huggingface.co/RadixArk) (RadixArk),
[Swift](https://huggingface.co/ukisai/Swift-Qwen4-35B-A3B) (UkisAI), its [uncensored edition](https://huggingface.co/OS-Software/Swift-Qwen4-35B-A3B-Uncensored-Heretic-GGUF) and [Heretic v3](https://huggingface.co/OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v3) (OS-Software),
[NVFP4 conversion](https://huggingface.co/TheWanderer1981/Swift-Qwen4-35B-A3B-Uncensored-Heretic-NVFP4) (TheWanderer1981), language adapters (Baguvics, LPFchan, CreeJee), [Qwen Code](https://github.com/QwenLM/qwen-code), [Superpowers](https://github.com/obra/superpowers),
[Extensa](https://github.com/dialectmaterial/extensa) (Apache-2.0), ComfyUI, yt-dlp, Whisper, and the authors of the benchmarks cited in the documents.
No weights are redistributed here.

Code: [MIT](LICENSE). The engine patch follows the licence of Extensa, Apache-2.0.
