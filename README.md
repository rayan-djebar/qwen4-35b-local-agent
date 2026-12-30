<div align="center">

# Qwen4-35B Local Agent

**A 35-billion-parameter AI coding agent that runs entirely on a laptop with an 8 GB GPU**

![Windows 11](https://img.shields.io/badge/Windows_11-native,_no_WSL-0078d4)
![GPU](https://img.shields.io/badge/RTX_5060_Laptop-8_GB-76b900)
![Engine](https://img.shields.io/badge/engine-C++_/_CUDA-orange)
![Agent](https://img.shields.io/badge/agent-Python_/_MCP-3776ab)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

[Architecture](docs/ARCHITECTURE.md) · [Engine](docs/ENGINE.md) · [Evaluation](docs/EVALUATION.md) · [Refusal removal](docs/UNCENSORED.md) · [Install](docs/INSTALL.md)

</div>

The model weighs 61 GB; the graphics card holds 8. A patched inference engine spreads it over the GPU, the RAM and the SSD and writes **76–80 tokens per second**, with no cloud model behind it.
The agent on top of it writes and tests programs, searches the web, reads videos and lays out documents.

## Results

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/results-dark.png">
  <img alt="Share of tests passed: Mini SQL 24/26, pytestify 104/122, PowerShell 41/49, Bash 37/50, Terminal-Bench 20/30, Mini Python 22/33, CMD 7/12, Mini make 13/29, tenacity 38/124" src="docs/figures/results.png">
</picture>

| | This project | For comparison |
|---|---:|---|
| Speed on short questions | **76–80 tokens/s** | 35 with Ollama, same base model |
| Web research, several sources ([FRAMES](https://huggingface.co/datasets/google/frames-benchmark)) | **18 / 20** | 8 / 20 without the web |
| Web research, single facts ([SimpleQA Verified](https://huggingface.co/datasets/google/simpleqa-verified)) | **39 / 39** ¹ | 1 / 40 without the web |
| [Terminal-Bench 2.1](https://www.tbench.ai/), 30 random tasks | **20 / 30** (67 %) | 69 / 90 (77 %) in public runs of the 8-bit model |
| French reading comprehension ([Belebele](https://huggingface.co/datasets/facebook/belebele)) | **195 / 200** | easy, public test |
| Legitimate questions refused, at most | **9 / 349** | 130 / 351 for the original model |

¹ One question was set aside: its benchmark answer was online.

Refusals are counted by published classifiers, never by the author. Protocols, failures and results per question: [docs/EVALUATION.md](docs/EVALUATION.md).

## How it works

```mermaid
flowchart LR
  U["User"] <-->|"approves each command"| Q["Qwen Code"]
  Q --> X["Extension<br/>commands, skills, sub-agents"]
  X --> T["MCP tools<br/>web, video, pictures, PDF"]
  Q --> H["Bash, PowerShell, CMD"]
  Q <--> E
  subgraph E["Patched engine"]
    direction TB
    M1["GPU: shared layers and<br/>most used experts"] --- M2["RAM: warm experts,<br/>computed by the CPU"] --- M3["SSD: all 10,240 experts,<br/>memory-mapped"]
  end
```

The model is a mixture of experts: each layer uses 8 experts out of 256 for one token, so most of the weights can wait outside the GPU. A small drafter proposes several tokens at once and the large model checks them in one pass.

## Engineering highlights

| Problem | Solution | Effect |
|---|---|---|
| The engine could leave experts on disk on Linux only | [C++ / CUDA patch](engine/extensa-v0.8.1-windows-mmap.patch) for Windows: mapped sections, prefetch, RAM ceiling that follows the other programs | 17 GB of experts no longer have to fit in free RAM |
| No published checkpoint had the right layout | [Assembly from public parts](engine/assemble_swift.py): 120 matrices grafted, two language adapters merged, SHA-256 checks, no retraining | foreign words in French answers: 40 / 90 → 2 / 90 |
| The model found the hidden tests and copied from them | Score cancelled, protocol rebuilt: [AppContainer sandbox](app/bac.py) without network, blind feedback, [audit](evals/audit.py) of the solutions | 34 attempts refused, no leak found in the final scores |
| The first agent, written from scratch, failed on large projects | Three design errors identified, then a move to Qwen Code with the tools exposed through [MCP](app/serveur_mcp.py) | whole SQL engine: 0 / 26 → 24 / 26 |
| The agent declares a program finished while tests fail | [Docker sandbox](app/bac-a-sable) with a [stop hook](app/bac-a-sable/controle-fin.sh): automatic check, then independent review before it may end | Python interpreter: 15 / 33 → 22 / 33 after one review |

What was tried and brought nothing is [listed too](docs/ARCHITECTURE.md#8-what-brought-nothing).

## What the agent does

- **Code**: `/projet` for a large program (plan, check, build, review), `/script` for Bash, PowerShell or CMD, `/corrige` to fix reported errors, `/verifie` for an independent review.
- **Research**: `/cherche` searches the web without a key and cites its sources; `/video` reads a YouTube, TikTok, Instagram or X link, both speech and images.
- **Documents**: `/pdf` writes and checks a typeset document, `/image` draws with a local diffusion model.

Untouched output, mistakes included: [revision sheet](examples/photosynthese.pdf) · [course on search trees](examples/abr.pdf) · [report](examples/smic.pdf) · [picture](examples/course-picture.png).

## Repository

| Folder | Content |
|---|---|
| [`engine/`](engine/) | Windows patch, build script, checkpoint assembly |
| [`app/`](app/) | Qwen Code extension, MCP tools, sandboxes, launchers; the first agent is in `ancien-agent/` |
| [`evals/`](evals/) | hidden tests, benchmark runners, judges, results per question |
| [`docs/`](docs/) | architecture, engine, evaluation, refusal removal, installation |

Identifiers and comments in the code are in French.

## Limits

- Large programs written from scratch are the weak point, and scores vary between runs: the same `make` project went from 0 to 13 out of 29.
- The best hosted models remain far ahead on long, difficult tasks.
- Speed depends on the RAM left by other programs: 21 to 57 tokens/s on average over long projects.
- The model answers sensitive questions instead of refusing them. The person who uses it is responsible for what they do with the answers.

## Credits and license

Built on open work: [Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B), [Swift](https://huggingface.co/ukisai/Swift-Qwen4-35B-A3B) and its [uncensored edition](https://huggingface.co/OS-Software/Swift-Qwen4-35B-A3B-Uncensored-Heretic-GGUF), [Extensa](https://github.com/dialectmaterial/extensa), [Qwen Code](https://github.com/QwenLM/qwen-code), [Superpowers](https://github.com/obra/superpowers), ComfyUI, yt-dlp and Whisper. Every source of weights is listed in [docs/ENGINE.md](docs/ENGINE.md). No weights are redistributed here.

Code under the [MIT license](LICENSE); the engine patch follows the license of Extensa, Apache-2.0 ([NOTICE](NOTICE)).

*Rayan Djebar, 2026*
