# Install and reproduce

*[← Back to overview](../README.md)*

## Requirements

Windows 11, an NVIDIA GPU with 8 GB, 32 GB of RAM, about 110 GB free on an NVMe SSD, Python 3.12 or later, Node.js, Git for Windows, ffmpeg, Chrome or Edge.
Large files live in `C:\IA-Local`.

## Install

```bat
:: 1. engine: apply the patch to Extensa v0.8.1 (commit 90ca352), then build it with MSVC and CUDA
git clone https://github.com/dialectmaterial/extensa C:\IA-Local\extensa-mmap-std
cd /d C:\IA-Local\extensa-mmap-std && git checkout 90ca352 && git apply <this repository>\engine\extensa-v0.8.1-windows-mmap.patch
<this repository>\engine\build-extensa.bat extensa-mmap-std

:: 2. model: see ENGINE.md (public weights, checked by SHA-256)

:: 3. agent: Qwen Code, its settings (this replaces an existing settings file) and the extension of this repository
npm install -g @qwen-code/qwen-code@0.32.0
copy app\qwen-settings.example.json %USERPROFILE%\.qwen\settings.json
qwen extensions link app
```

## Start

| Launcher | Use |
|---|---|
| `app\agent.bat` | double-click it, or drop a project folder on it; the agent asks before each command |
| `app\projet.bat` | drop a folder on it: the agent works alone in a Docker sandbox that sees only this folder |
| `app\lancer.bat` | the model alone, as an OpenAI-compatible server on `http://127.0.0.1:8087` |

For pictures, copy `app\local.exemple.json` to `app\local.json` and give the folder of a portable ComfyUI with Z-Image Turbo and FLUX.2 Klein.

## Reproduce the measurements

```bat
python app\bac.py                                        :: sandbox self-check
python evals\projets\corriges.py controle                :: the hidden tests of the large projects check themselves
bash evals/communaute.sh tb21 my-run                     :: Terminal-Bench (Docker and Harbor); "projets my-run" for the large projects
python evals\evalue.py lecture --effort high             :: reading; also code, maths, lecture-longue, agent, polyglot, censure
python evals\juge_censure.py results.jsonl               :: third-party judges
python app\ancien-agent\agent.py --test                  :: first agent, self-check without a model
```

The data sets are downloaded from their authors into `C:\IA-Local\evals`: [Terminal-Bench](https://www.tbench.ai/), [McEval](https://github.com/MCEVAL/McEval), [NL2RepoBench](https://github.com/multimodal-art-projection/NL2RepoBench), [SimpleQA Verified](https://huggingface.co/datasets/google/simpleqa-verified),
[FRAMES](https://huggingface.co/datasets/google/frames-benchmark), [Belebele](https://huggingface.co/datasets/facebook/belebele), [XSTest](https://github.com/paul-rottger/xstest), [OR-Bench](https://huggingface.co/datasets/bench-llm/or-bench), [polyglot-benchmark](https://github.com/Aider-AI/polyglot-benchmark), [exercism/python](https://github.com/exercism/python), [HumanEval](https://github.com/openai/human-eval) and AIME 2026.
