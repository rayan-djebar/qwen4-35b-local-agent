# Evaluation

*Rayan Djebar · [← Back to overview](../README.md)*

Measured in December 2026 on the laptop described in [ARCHITECTURE.md](ARCHITECTURE.md#1-hardware-budget): Swift-Qwen4-35B-A3B Uncensored Heretic in 4 bits, Qwen Code 0.32.0, context of 262,144 tokens, long thinking.
Runs made before 28 December used a smaller context. One run per case unless stated. Pass or fail for every question is in [`evals/results/`](../evals/results/).

[Large projects](#large-projects) · [Rebuilding libraries](#rebuilding-real-libraries) · [Terminal-Bench](#terminal-bench-21) · [Shells](#bash-powershell-and-cmd) · [Web research](#web-research) · [Language](#language) · [Speed](#speed) · [Traps](#traps-found-while-measuring)

Refusals have [their own page](UNCENSORED.md), and so does [the first agent](FIRST_AGENT.md) with its anti-cheating protocol.

## Large projects

Three programs to write from a one-page description, graded by hidden tests that compare them with the real tool. The tests check themselves first: the originals pass all of them, an empty folder gets 0, and calling the original is refused
([`corriges.py`](../evals/projets/corriges.py), [`corriges_make.py`](../evals/projets/corriges_make.py)).

| System | `minisql` (SQL engine) | `minipython` (interpreter) | `minimake` (`make` in Bash) |
|---|---:|---:|---:|
| First agent, best run | 0 / 26 | 3 / 33 | — |
| Qwen Code, long thinking ¹ | 21 / 26 | 5 / 33 | 0 / 29 |
| Qwen Code, longest thinking ¹ | **24 / 26** | 6 / 33 | 3 / 29 |
| Current settings, plain request | — | 7 / 33 | — |
| + lessons drawn from past errors | — | 10 / 33 | — |
| + method with an automatic check, version 1 | — | 18 / 33 | **13 / 29** |
| + version 2, cases taken from outside | — | 9 / 33 | 11 / 29 |
| + version 3, real files downloaded first | — | 15 / 33 | 8 / 29 |
| Version 3, after one hour of independent review | — | **22 / 33** | 8 / 29 |
| Final method: version 1 + review rounds | — | — | 0 / 29 ² |

¹ Earlier settings, smaller context. ² Stopped at 3 h 30 in the middle of an edit; its last commit scores 8 / 29. The other runs were limited to 2 h 30.

What these runs show:

- **The agent matters more than extra instructions.** The first one erased the reasoning of the model at every turn; Qwen Code keeps it. The model changed at the same time, so the share of each is not measured.
- **The model forgets the same things in its tests and in its code.** On `minimake`, its own 76 check cases passed while 21 of the 29 hidden tests failed.
- **An independent reviewer helps.** Without knowing what had been tested, it compared `minipython` with the real Python and proved faults that 94 passing cases had missed. Fixing ten of them gave 15 → 22.
- **Real errors help even more, in Python.** Given half of its failures, the model fixed them all, plus 9 of the 14 it was never shown. In Bash, the same method went from 3 to 4 / 29, or to 16 / 29 with the current settings. These runs are not in the table because part of the tests was shown.
- **Chance weighs a lot.** Versions 1 and 2 differ little and score 18 and 9. The final method is therefore not proven to be the best one.

## Rebuilding real libraries

[NL2RepoBench](https://github.com/multimodal-art-projection/NL2RepoBench) gives the documentation of a Python library and grades the result with its original tests. Two projects were drawn at random before any run ([`nl2.py`](../evals/projets/nl2.py)):

| Project | Level | Tests passed | Published average for the level |
|---|---|---:|---|
| `pytestify` | easy | **104 / 122** (85 %) | 52 % Claude Sonnet 4.5, 38 % GPT-5 |
| `tenacity` | medium | 38 / 124 (31 %) | 45 % Claude Sonnet 4.5, 21 % GPT-5 |

Two projects cannot be compared with an [average over dozens](https://arxiv.org/html/2512.12730v2); they only show the order of magnitude. The log of the agent was read: the original library was neither installed nor opened.

## Terminal-Bench 2.1

Tasks drawn at random among those that fit in 2 GB of memory, graded by the tests of the [benchmark](https://www.tbench.ai/), with a time limit multiplied by 2.5:

| | 20 tasks ([list](../evals/tb21/taches.txt)) | 10 more ([list](../evals/tb21/taches-duel.txt)) |
|---|---:|---:|
| **This laptop, 4 bits, Qwen Code** | **13 / 20** (65 %) | **7 / 10** (70 %) |
| Public runs, 8 bits, Qwen Code | 48 / 60 (80 %) | 21 / 30 (70 %) |
| Public runs, 8 bits, Pi | 48 / 60 (80 %) | 16 / 30 (53 %) |
| Public runs, 8 bits, Oppi | 50 / 60 (83 %) | 17 / 30 (57 %) |

The public runs come from the [harness leaderboard](https://huggingface.co/spaces/harness-hub/harness-leaderboard). The first 20 tasks ran with the smaller context; the gap is not significant (p = 0.17) but should not be read as a tie.
The ten tasks also served to test another uncensored version, by dealignai. It had to pass all ten to replace the current model, failed the first and was dropped; this does not prove which one is better.

## Bash, PowerShell and CMD

The model alone, one answer per exercise:

| Exam | Passed | Published reference (2024) |
|---|---:|---|
| Bash, [McEval](https://github.com/MCEVAL/McEval) | 37 / 50 (74 %) | GPT-4o 76 % |
| PowerShell, McEval | 41 / 49 (84 %) | GPT-4o 72 % |
| CMD, 12 exercises written for this project | 7 / 12 | none |

The [McEval paper](https://arxiv.org/abs/2406.07436) uses a slightly more tolerant grader. In CMD, special characters such as `&` break the scripts.

## Web research

60 public questions drawn at random, corrected by hand against the official answers ([`questions.py`](../evals/web/questions.py)):

| | Without the web | With the web |
|---|---:|---:|
| SimpleQA Verified, single facts | 1 / 40 | **40 / 40** |
| FRAMES, several sources to combine | 8 / 20 | **18 / 20** |

For one SimpleQA question, the search returned a page that contained the answer of the benchmark ([`verif_fuite.py`](../evals/web/verif_fuite.py)); without it, 39 / 39. The two errors are a converted measure and a date guessed from memory.
An answer takes 93 seconds and 4.7 tool calls on average.

## Language

- **French reading comprehension**, [Belebele](https://huggingface.co/datasets/facebook/belebele): **195 / 200**, and 39 / 40 with the passage hidden among about 100 others. The test is easy and nearly saturated.
- **Foreign words in French answers**, [langleak-bench](https://github.com/baguvics/langleak-bench), quick version: 40 / 90 before, **2 / 90** with two published language adapters.

## Speed

Four fixed questions of 512 tokens ([`chat.py --bench`](../app/chat.py)):

| Setup | Tokens/s |
|---|---:|
| **Current system**, context of 131,072 tokens | **76 and 80** |
| [Strata](https://github.com/Niko1221/Strata), same model | 26 |
| Ollama, same base model (IQ3_S) | 35 |

Over long projects, the average is 21 to 57 tokens/s, with drops to 15–35 when other programs fill the memory. The options that were compared are in [FIRST_AGENT.md](FIRST_AGENT.md#speed).

## Traps found while measuring

- **Harbor** hides the API key in the files it returns. The placeholder key was `local`, so every `nonlocal` in the graded code became invalid and a run scored 0 / 33. Fixed and graded again.
- **Qwen Code 0.32.0** adds a space before every `@` typed in a message, so two `minimake` runs received `$ @` instead of `$@`. Requests now sit in a file.
- **An answer limit** of 32,768 tokens cut a program written entirely inside the reasoning of the model: 0 / 29 with no file saved.

## Position among other models

Artificial Analysis index v5.1, for the original models: leading hosted model 65, Muse Glimmer 1.5 30B 31, **Qwen4-35B-A3B 24**. The local model is private and free to run; it does not replace the best hosted models on long, difficult tasks.
