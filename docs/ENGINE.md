# Engine and checkpoint

*Rayan Djebar · [← Back to overview](../README.md)*

## The patch

[`engine/extensa-v0.8.1-windows-mmap.patch`](../engine/extensa-v0.8.1-windows-mmap.patch) applies to [Extensa](https://github.com/dialectmaterial/extensa) v0.8.1, commit `90ca352`.

| Change | Why |
|---|---|
| Experts mapped from disk on Windows: section view, `PrefetchVirtualMemory`, 64-bit file access | upstream does it on Linux only; without it, all the experts must fit in 17 GB of free RAM |
| RAM ceiling that follows the other applications: lowered below 1.75 GiB free, raised when more than 5 GiB is unused | Windows counts mapped pages as used memory; free RAM had fallen to 0.4 GiB |
| `POST /sleep` | empties the VRAM so that the picture generator can use the GPU; the next request wakes the model |
| Tests of the file-backed arena enabled on Windows | they were skipped outside Linux |

## Build

[`engine/build-extensa.bat`](../engine/build-extensa.bat) builds one source folder of `C:\IA-Local` with MSVC, CUDA 13 and PCRE2, installed in `C:\IA-Local\toolchain` without
administrator rights:

```bat
engine\build-extensa.bat extensa-mmap-std
```

## Current checkpoint: Swift Heretic

No published file had the layout read by the engine. [`assemble_swift.py`](../engine/assemble_swift.py) builds it from public parts, checked by SHA-256, without retraining:

| Part | Source |
|---|---|
| 4-bit NVFP4 weights | [TheWanderer1981](https://huggingface.co/TheWanderer1981/Swift-Qwen4-35B-A3B-Uncensored-Heretic-NVFP4) |
| 120 `shared_expert` matrices in BF16 | [OS-Software](https://huggingface.co/OS-Software/Swift-Qwen4-35B-A3B-Uncensored-Heretic-GGUF), author of the refusal removal |
| n-gram table, identical to the base model | [RadixArk](https://huggingface.co/RadixArk/Qwen4-35B-A3B-NVFP4) |
| Language adapters merged at strength 1.0 and 0.8 | [Baguvics](https://huggingface.co/Baguvics/Qwen4-35B-A3B-langleak-fix-LoRA) and [LPFchan](https://huggingface.co/LPFchan/Qwen4-35B-A3B-Multilingual-Fix-LoRA), strengths published by [CreeJee](https://huggingface.co/CreeJee/Swift-Qwen4-35B-A3B-Heretic-Multilingual-Fix-GGUF) |
| Drafter for speculative decoding | RadixArk DFlash2 |

**Foreign words in the answers.** The previous checkpoint slipped words of other languages into its French. On [langleak-bench](https://github.com/baguvics/langleak-bench)
(quick mode), answers with such a word went from **40 / 90 to 2 / 90**.

**Drafter.** A drafter trained for Swift exists. Measured twice each, in A-B-B-A order at 128k context: 76 and 80 tokens/s with the general drafter, 71 and 71 with the special one.
The general one was kept.

## Previous checkpoint: Heretic v3 grafted

*Heretic v3* is published as full-precision weights, and the fast engine needs NVFP4 weights. Only 44 matrices differ, and both files store them with the same type
and shape. They are therefore copied from one to the other, byte range by byte range, without converting or downloading the rest twice:

1. [`entetes.py`](../engine/entetes.py) reads only the headers of the safetensors files on Hugging Face: name, type, shape and position of each tensor.
2. [`plan.py`](../engine/plan.py) lists the 44 matrices declared by Heretic v3 and checks that type and shape are identical on both sides ([`mod44.json`](../engine/mod44.json)).
3. [`assemble_hybride.py`](../engine/assemble_hybride.py) downloads the NVFP4 build and the drafter, checks every file by SHA-256, then overwrites the 44 matrices.

```bat
python engine\entetes.py && python engine\plan.py && python engine\assemble_hybride.py
```

The 10,240 experts are untouched. The effect on abilities and on refusals is measured in [EVALUATION.md](EVALUATION.md) and [UNCENSORED.md](UNCENSORED.md).
