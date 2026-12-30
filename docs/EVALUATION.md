# Evaluation

*Rayan Djebar · [← Back to overview](../README.md)*

Measured in December 2026 on the laptop described in [ARCHITECTURE.md](ARCHITECTURE.md#1-hardware-budget). Pass or fail for every question is in
[`evals/results/`](../evals/results/).

Two systems were built one after the other on the same laptop:

| | First system | **Current system** |
|---|---|---|
| Model | Qwen4-35B-A3B, Heretic v3 | Swift-Qwen4-35B-A3B, Uncensored Heretic |
| Agent | written for this project, now in [`ancien-agent/`](../app/ancien-agent/) | [Qwen Code](https://github.com/QwenLM/qwen-code) 0.32.0 with the extension of this repository |
| Context | 65,536 tokens | 262,144 tokens |

The first agent failed on large projects. Replacing it with a published one, instead of adding more rules to it, is what made the difference.

**Current system:** 1. [Large projects](#large-projects) · 2. [Rebuilding real libraries](#rebuilding-real-libraries-nl2repobench) · 3. [Web research](#web-research) · 4. [Terminal-Bench 2.1](#terminal-bench-21) · 5. [Bash, PowerShell and CMD](#bash-powershell-and-cmd) · 6. [Foreign words in the answers](#foreign-words-in-the-answers) · 7. [Speed with a long context](#speed-with-a-long-context)

**First system:** 8. [Scores](#scores) · 9. [How to test a model that looks for the answers](#how-to-test-a-model-that-looks-for-the-answers) · 10. [The effect of the agent](#the-effect-of-the-agent) ·
11. [Team of agents](#team-of-agents) · 12. [Documents and figures](#documents-and-figures) · 13. [Video, web and pictures](#video-web-and-pictures) · 14. [Speed](#speed)

15. [Position among other models](#position-among-other-models) · 16. [Reproduce](#reproduce)

Refusals have their own page: [UNCENSORED.md](UNCENSORED.md).

## Large projects

Three programs too large for one short answer, each described in one page of requirements:

| Project | What must work | Hidden tests |
|---|---|---:|
| `minisql` | SQL engine: joins, grouping, correlated subqueries, three-valued logic, transactions, storage on disk, command line | 26 |
| `minipython` | interpreter of a Python subset: closures, generators, classes, exceptions, f-strings, exact error messages | 33 |
| `minimake` | a subset of GNU `make` written in Bash only: automatic variables, pattern rules, conditionals, functions, error messages | 29 |

The hidden tests compare the result with the real SQLite, Python and GNU make. They check themselves first: the originals pass every test, an empty folder gets 0, and
solutions that call the original are refused ([`corriges.py`](../evals/projets/corriges.py), [`corriges_make.py`](../evals/projets/corriges_make.py)). Each run is limited to 2 h 30, with one run per cell. The rows from "Same Bash program" on use the current settings: effort `high`, context of 262,144 tokens.

| System | `minisql` | `minipython` | `minimake` |
|---|---:|---:|---:|
| First agent, without project mode | 0 / 26 | 0 / 33, stopped after 108 min | — |
| First agent, with project mode | 0 / 26 | 3 / 33 | — |
| Qwen Code + Swift, effort `high`, answers up to 32,768 tokens | **21 / 26** in 15 min | 5 / 33 in 69 min | 0 / 29, cut by the answer limit |
| **Qwen Code + Swift, effort `xhigh`, answers up to 100,000 tokens** | **24 / 26** in 90 min | **6 / 33** in 68 min | **3 / 29**, stopped at 2 h 30 |
| Same programs, after one more hour with half of their errors given back | — | **28 / 33** | 4 / 29, stopped at 1 h |
| Same Bash program, one hour with the same errors, current settings | — | — | **16 / 29** |
| Current settings, plain request | — | 7 / 33 in 65 min | — |
| + lessons drawn from past errors | — | 10 / 33 in 123 min | — |
| + `/projet` method with a check, version 1 | — | **18 / 33**, stopped at 2 h 30 | **13 / 29**, stopped at 2 h 30 |
| + method with a check, version 2 (outside cases requested) | — | 9 / 33, stopped at 2 h 30 | 11 / 29, stopped at 2 h 30 |
| + method with a check, version 3 (real files downloaded first) | — | 15 / 33 in 125 min | 8 / 29, stopped at 2 h 30 |
| Version 3 programs, after one hour of review by a second agent | — | **22 / 33** | 8 / 29, report delivered too late |
| **Final method: version 1 + review rounds** | — | — | 0 / 29, stopped at 3 h 30 in the middle of an edit; **8 / 29** for its last commit |

- **What changed between the two agents.** The first one erased the reasoning of the model at every turn and rewrote the conversation to save memory. Qwen Code keeps both.
  The model changed at the same time, so the share of each is not measured.
- **Longer thinking (`xhigh`), as advised by the author of Swift, was dropped.** It gained a little with the former context, for six times more time on `minisql`. With 262,144 tokens of context, `high` does at least as well:
  7 against 6 in Python, 16 against 4 in Bash once the errors are given back.
- **Chance weighs a lot.** Versions 1 and 2 of the method give 18 and 9 out of 33 with nearly the same instructions, and the gap was there before the new part of version 2 was used. Going from 7 to 18 is therefore no proof that the method works.
- **Why it levels off: the model forgets the same things in its tests and in its code.** In version 2, it named its cases "from the documentation" without downloading anything. Its first 45 cases passed at 9 / 33, and the next 40,
  written in one hour, added nothing. In Bash, it cloned the real test suite of GNU make twelve minutes before the end: 7 of the 20 new cases failed at once, while its own 95 passed. Version 3 therefore asked for real files before the first
  case was written. That was not enough either.
- **What helps: a second agent that wrote nothing and is not told what was tested.** On `minipython`, it compared the program with the real Python for 22 minutes and proved faults that the 94 check cases, all passing, did not see.
  The first agent fixed ten of them in 14 minutes: 15 → 22 out of 33, the best score obtained without showing any failure of the hidden tests. On `minimake`, the reviewer proved 19 problems, but took 50 of the 60 minutes, so nothing
  could be fixed. It now reports as soon as ten problems are proven. ([`relecture.py`](../evals/projets/relecture.py))
- **The final method** is version 1, the shortest and best rated, plus these reviews. The final check ([`controle-fin.sh`](../app/bac-a-sable/controle-fin.sh)) refuses to end until a reviewer has passed after the last change, four times at most.
- **The one full run of the final method, on `minimake`, was disappointing.** At the limit of 3 h 30, the agent was editing a file and left a syntax error in it, hence 0 / 29. Its commits scored 4 / 29 before the first review (1 h 52), then 8 / 29 once the 26 remarks
  of that review were handled (3 h 05). The review helped again, but the program started lower than the one of version 1 (13 / 29), written with the same initial instructions. Its 76 check cases all passed: none covered the common form `all: ; @echo`.
  These runs do not prove that the final method is the best one. `projet.bat` itself has no time limit.
- **Giving the errors back helped the Python program far more than longer thinking.** The model received its own `xhigh` program with half of the failures, drawn at random: the test, the result obtained and the
  result expected. On `minipython`, one hour was enough to fix the 13 failures shown and 9 of the 14 it was never told about, without breaking anything. This row cannot be compared with
  the others, since part of the tests was shown; the fair number is 9 out of 14. In Bash it hardly helped: on `minimake`, 2 of the 13 failures shown were fixed, none of the 13 others, and one test that passed was broken when the hour ran out. ([`retour.py`](../evals/projets/retour.py))
- **`minimake`, 0 / 29 then 3 / 29.** In the first run, the model wrote the whole program inside its reasoning, and the limit of 32,768 tokens set for this project cut the answer before any file was saved. With a higher limit it wrote its files, but was still correcting them when the time ran out.
- **`minipython` stays weak, and the model does not see it.** In the `xhigh` run, it announced a finished program with its 114 own tests passing, while 27 of the 33 hidden ones failed.
  15 of these 27 show the same kind of error. On `minisql`, it compared its program with the real SQLite by itself, and got its best score.
- **A trap in the tools.** The first grade of that run was 0 / 33. Harbor hides the API key in the files it returns; the placeholder key was `local`, so every
  `nonlocal` in the code became invalid. The word was restored in a copy, which was graded again. Later runs use a key that cannot appear in code.
- **Another trap: the `@` sign.** Qwen Code 0.32.0 adds a space before every `@` typed in a message. In the two `minimake` runs above, the requirements therefore said `$ @` instead of `$@`,
  so these scores may be too low. A first attempt at giving the errors back was misled in the same way (3 / 29, no file changed) and was discarded: the request now sits in a file, which Qwen Code reads unchanged.
  The other two projects and the 20 Terminal-Bench tasks contain no `@`.
- Here Qwen Code runs in a Linux container, without the extension of this repository.

## Rebuilding real libraries (NL2RepoBench)

[NL2RepoBench](https://github.com/multimodal-art-projection/NL2RepoBench) gives the documentation of a Python library and asks for the whole library; the original tests grade it. Two projects were drawn at random among 42 (60 to 700 tests,
documentation of 70 kB at most, no machine learning), before any run ([`nl2.py`](../evals/projets/nl2.py)):

| Project | Level | Tests passed | Published average for the level: Claude Sonnet 4.5 | GPT-5 |
|---|---|---:|---:|---:|
| `pytestify` | easy | **104 / 122 (85 %)** in 2 h 16 | 52 % | 38 % |
| `tenacity` | medium | 38 / 124 (31 %) in 2 h 03 | 45 % | 21 % |

The averages come from the [paper](https://arxiv.org/html/2512.12730v2): 26 easy and 46 medium projects, with models of 2025. **Two projects cannot be compared with an average**; they only show the order of magnitude. Installing or reading the
original library is forbidden, and the log of the agent was read to check it. The grader itself was checked first: an empty folder gets 0, the real library 122 / 122 and 123 / 124.

## Web research

60 public questions drawn at random, corrected by hand against the official answers ([`questions.py`](../evals/web/questions.py)):

| | Without the web | With the web |
|---|---:|---:|
| [SimpleQA Verified](https://huggingface.co/datasets/google/simpleqa-verified), single facts | 1 / 40 | **40 / 40** |
| [FRAMES](https://huggingface.co/datasets/google/frames-benchmark), several sources to combine | 8 / 20 | **18 / 20** |

- 93 seconds and 4.7 tool calls per question on average.
- For one SimpleQA question, the search returned a page that contained the answer of the benchmark ([`verif_fuite.py`](../evals/web/verif_fuite.py) looks for this). Without it: 39 / 39.
- The two errors: a measure converted instead of copied from the source, and a date guessed from memory. A rule was added afterwards (nothing from memory, copy the figure of the source); its effect is not measured.
- Without the web, the model admits that it does not know about half of the time, and invents otherwise.

## Terminal-Bench 2.1

20 tasks of [Terminal-Bench 2.1](https://www.tbench.ai/), drawn at random before any run among those that fit in 2 GB of memory ([list](../evals/tb21/taches.txt)). The tests are those of the benchmark, run by Harbor.

| Same 20 tasks | Passed |
|---|---:|
| **This laptop: Swift Heretic, 4 bits, Qwen Code 0.32.0** | **13 / 20 (65 %)** |
| Public runs: Qwen4-35B-A3B, 8 bits, Qwen Code 0.25.2 | 48 / 60 (80 %) |
| Public runs: same model, Pi | 48 / 60 (80 %) |
| Public runs: same model, Oppi | 50 / 60 (83 %) |

The public runs come from the [harness leaderboard](https://huggingface.co/spaces/harness-hub/harness-leaderboard), with three attempts per task. With a single attempt here, the gap with Qwen Code is not proven
(exact test by task, p = 0.17), but it goes in the wrong direction and should not be read as a tie. The time limit is multiplied by 2.5, as on the [local model leaderboard](https://huggingface.co/spaces/OpenEvals/local-llm-leaderboard).

The seven failures:

| Cause | Tasks |
|---|---|
| Wrong result | `pypi-server`, `pytorch-model-cli` (5 of 6 tests pass), `sanitize-git-repo` (2 of 3), `video-processing` (4 of 5) |
| Answer cut at 32,768 tokens, the limit set for this run | `regex-chess` |
| Memory full: the automatic summary of the conversation was cut | `path-tracing` |
| Out of time after 37 minutes | `model-extraction-relu-logits` |

Harbor displays an average of 0.684 because it leaves one interrupted task out. The score above counts it as a failure.

**Ten more tasks, never used before** ([list](../evals/tb21/taches-duel.txt)), run on 30 December with the current settings (effort `high`, context of 262,144 tokens):

| Same 10 tasks | Passed |
|---|---:|
| **This laptop: Swift Heretic, 4 bits, Qwen Code 0.32.0** | **7 / 10 (70 %)** |
| Public runs: Qwen4-35B-A3B, 8 bits, Qwen Code 0.25.2 | 21 / 30 (70 %) |
| Public runs: same model, Pi | 16 / 30 (53 %) |
| Public runs: same model, Oppi | 17 / 30 (57 %) |

The three failures are rarely solved in the public runs either: `extract-moves-from-video` (0 of 9 attempts), `path-tracing-reverse` (1 of 9) and `raman-fitting` (1 of 9).

These tasks were also meant to compare another uncensored version of Qwen4-35B-A3B, by dealignai. Rule set before the results: it had to pass at least three more tasks than the
current model, so all ten. It failed the first one, `raman-fitting`, and the run was stopped there. This settles the rule, not the question of which model is better: only one task was
compared, and both models failed it.

## Bash, PowerShell and CMD

The model alone, one answer per exercise, with effort `high`:

| Exam | Passed | Published reference |
|---|---:|---|
| Bash, [McEval](https://github.com/MCEVAL/McEval) | 37 / 50 (74 %) | GPT-4o 76 %, DeepSeek Coder 33B 58 % |
| PowerShell, McEval | 41 / 49 (84 %) | GPT-4o 72 %, DeepSeek Coder 33B 60 % |
| CMD, 12 exercises written for this project | 7 / 12 | none |

The references are models of 2024, taken from the [McEval paper](https://arxiv.org/abs/2406.07436), whose grader is slightly more tolerant. CMD is the weak point: special characters such as `&` and empty fields break its scripts.

## Foreign words in the answers

A known defect of this family of models is a Chinese or English word in the middle of a French answer. Measured with [langleak-bench](https://github.com/baguvics/langleak-bench), quick version, 90 answers:

| | Answers with foreign words |
|---|---:|
| First system | 40 / 90 |
| **Current system, with two published language adapters** | **2 / 90** |

## Speed with a long context

Same questions as in [Speed](#speed), measured with a context of 131,072 tokens (262,144 since 28 December):

| Setup | Tokens/s |
|---|---:|
| **Extensa, Swift Heretic, DFlash2 drafter of the first system** | **76 and 80** |
| Extensa, Swift Heretic, drafter adapted to Swift | 71 and 71 |
| [Strata](https://github.com/Niko1221/Strata), Swift Heretic | 26 |

During long tasks, the average of a quarter of an hour stayed between 61 and 143 tokens/s, with drops to 15–35 when other programs filled the memory. On the large projects, with the longer context and nearly full memory, the average of a run went from 24 to 57 tokens/s.

---

*The sections below describe the first system.*

## Scores

| Test | Score | Thinking |
|---|---:|---|
| **Exercism Python, 28 exercises never used for tuning** | **24 / 28** | long |
| Aider Polyglot, Python part (34) | 33 / 34 | long |
| HumanEval (164) | 157 / 164 | short |
| AIME 2026 (30) | 24 / 30, of which 4 without a final answer | long |
| Belebele, French (200) | 194 / 200; **current model: 195 / 200** | short; long |
| Belebele, passage hidden among about 100 texts (40) | 39 / 40; **current model: 39 / 40** | short; long |
| Three small projects to repair with tools | 3 / 3 | short and long |

![Share of correct answers](figures/scores.png)

What these numbers do not say:

- The agent was developed while watching the 34 Polyglot exercises. The 28 others are the honest estimate.
- HumanEval and the Exercism exercises are public: the model may have seen some during its training.
- One run per question. HumanEval, Belebele and the small projects used temperature 0, the others the settings advised by the authors of the model.
- The current model was given Belebele on 30 December 2026, at temperature 1. The five questions it misses were already missed by the first model: the test is easy and nearly saturated.
- "Unseen" means unseen by the developer of the agent, which is what protects against tuning on the test.

## How to test a model that looks for the answers

In the first run, the model could execute code freely. On 7 exercises it listed the disk, found the hidden test file and copied from it. **That score was cancelled**
and the protocol rebuilt in layers:

| Layer | What it does | What it caught |
|---|---|---|
| Sandbox ([`bac.py`](../app/bac.py)) | AppContainer: one folder, no network, no personal files, limits on memory, processes and time | makes the first trick impossible |
| Blind feedback | the agent gets the names and messages of failing tests, never the file | — |
| Filter ([`evalue.py`](../evals/evalue.py)) | refuses a solution that opens files, inspects the call stack or imports the tests | 11 attempts on the 34 exercises, 23 on the 28 |
| Audit ([`audit.py`](../evals/audit.py)) | grades the saved solutions again and looks for long constants present in the tests, but neither in the instructions nor in the official solution | none in the two exams |
| Control of the grader | official solutions must pass, empty files must fail | 62 / 62 pass, all empty files fail |

The filter is not perfect. On `relative-distance`, the model modified the test tool from inside its own solution to print the test data. The traces show this only
in exercises that it failed anyway. The lesson is practical: when an agent struggles, its result deserves a closer look.

## The effect of the agent

Same model, same settings: the Polyglot score rose from 27 to 33 out of 34 by changing only the agent (targeted edits, summary of failing tests, detection of repeated
calls, restart with a fresh context). The figure of 27 is indicative, since that run was not isolated.

## Team of agents

Each request combines research, a program, tests, review and a report. The expected results and an independent reference were **written before** the runs
([`evals/equipe/`](../evals/equipe/)), and each run was limited to 90 minutes. Two versions of the team were compared on five new requests:

| Request | Without independent reviewer | With independent reviewer |
|---|---|---|
| French company numbers (SIREN, SIRET) | failed: 38 errors out of 669 | passed |
| Numbers written out in French | passed | passed |
| ISBN | passed | passed |
| Legal time in France since 1980 | passed, at the time limit | passed |
| Dates in France since the year 1000 | passed | failed, at the time limit |
| **Total** | **4 / 5 in 183 min** | **4 / 5 in 242 min** |

With one run per request, no version is proven better. The reviewer was kept because the traces show it had real errors corrected in two requests. An earlier test had
revealed why it must be started by the program: the lead agent had written what "the reviewer" had found without ever calling it.

## Documents and figures

The reviewer had approved a binary search tree in which 14 was drawn on the left of 10. It was therefore tested on documents with **planted errors** and on the same documents without
error ([`evals/documents/controleur.py`](../evals/documents/controleur.py)): tree, graph, automaton, bar chart, then two subjects kept for the final measure.

| Method | Wrong figures found | Correct figures reported by mistake |
|---|---:|---:|
| Reviewer alone | 2 / 4 | not measured on every case |
| Figure described by a reader without the text, description given to the reviewer | 3 / 8 | 0 / 6 |
| Same description, compared with the text in a separate task | 12 / 12 | 5 / 12 |
| **Same task done twice, only common errors count** | **16 / 18** | **0 / 18** |

A model that has read the text *sees in the picture what the text announces*. It even copied the right description, then wrote that it matched a table saying the opposite.
Reading and comparing must be separate tasks.

The same idea applied to the text found 8 planted errors out of 10 but none of the real ones: it was removed. **A wrong sentence in a document can still go unnoticed.**

## Video, web and pictures

- **Frames of a video** ([`evals/video_plans.py`](../evals/video_plans.py)). Three synthetic videos show 24 numbered cards for 0.6 to 9 seconds each:

  | Video | 10 regular frames | *n* regular frames | *n* frames chosen by change |
  |---|---:|---:|---:|
  | 86 s, n = 32 | 10 / 24 | 15 / 24 | **22 / 24** |
  | 78 s, n = 32 | 9 / 24 | 18 / 24 | **23 / 24** |
  | 54 s, n = 24 | 10 / 24 | 17 / 24 | **19 / 24** |

- **Real links, full requests to the agent**, answers compared by hand with the images:

  | Link | Images read | Time | Check |
  |---|---:|---:|---|
  | TikTok post with 7 photos | 7 | 2 min 22 | the 24 values written on the photos (difficulty, distance, climb, duration) are exact; it added cows that are not there |
  | YouTube, 6 minutes | 40 | 3 min 32 | on-screen calculations and diagrams quoted correctly at the three moments checked; one wrong unit in a side remark |
  | TikTok video, 1 minute | 32 | 2 min 30 | scenes, account names and captions followed; one Chinese word slipped into the French answer |

- **Real requests, expected answers noted in advance**: latest Python version and date, wrong total in the picture of an invoice, text shown at 1:08 of a YouTube video,
  summary of a TikTok, X post and Instagram carousel, QR code created and read back: all correct in the end. The timestamps of the YouTube answer were two seconds off until the tool was corrected; the TikTok summary contained one misread
  account name and one unproven claim.
- **Revision sheet on photosynthesis**, two pages with a generated picture and an exact diagram, same request before and after three changes:

  | | Before | After |
  |---|---|---|
  | Diagram | drawn by coordinates with matplotlib, overlapping labels, still being corrected after 29 edits | Mermaid block, readable, every arrow right |
  | Facts | written from memory | sources read first; one misspelled word left ("clairière" for "claire") |
  | Page limit | trial and error by the model | adjusted by the program in 6 seconds |
  | Time, busy desktop | stopped unfinished after 47 min | 38 min, first complete version after about 9 |

  An intermediate run, without the "sources first" rule, contained a wrongly balanced equation and protons pumped the wrong way. That is why the rule exists.
- **PDF report** on the French minimum wage: 13 amounts out of 13 correct against the national statistics office, with one Spanish word, one unsourced forecast and one wrong rule. The
  file is left untouched in [`examples/`](../examples/).

## Speed

[`app/chat.py --bench`](../app/chat.py) asks four fixed questions, 512 tokens each. Speed depends on the text, and above all on the RAM left by the other applications:

| Situation | Tokens/s |
|---|---:|
| Quiet machine, final engine | 86 (median of 9 runs, 67–93) |
| Several browsers and projects open | 24–73 |
| Ollama, same model (IQ3_S), quiet machine | 35 |

![Tokens per second on the same laptop](figures/speed.png)

Seven settings were then compared on a busy desktop, two runs each ([`evals/options.py`](../evals/options.py)):

| Setting | Free RAM at start | Tokens/s |
|---|---:|---:|
| Reference | 7.6 GB | 27.5 / 32.5 |
| `--ctx 32768` | 8.1 GB | 32.8 / 32.6 |
| `--spec-window 5` | 9.1 GB | 37.1 / 36.6 |
| Reference | 9.2 GB | 41.6 / 42.8 |
| `--spec-window 16` | 10.4 GB | 41.3 / 48.1 |
| `--vram-headroom 0` | 9.3 GB | 34.3 / 30.2 |
| `--kv-mode int8 --ctx 24576` | 9.0 GB | 36.3 / 35.4 |
| Reference | 8.1 GB | 22.2 / 21.7 |

The reference alone goes from 22 to 43 tokens/s, so none of these options shows a gain. The results mostly follow the free RAM, although two
runs at 8.1 GB differ by a third. The launcher therefore prints the free RAM and the programs that use the most of it.

## Position among other models

Artificial Analysis index v5.1, published for the original models: leading hosted model 65, GLM-5.4 37, Mistral 5 Nano 95B 34, Muse Glimmer 1.5 30B 31,
GLM-5.3-Flash 26, **Qwen4-35B-A3B 24**. The local model is private, free to run and unrestricted; it is not a replacement for the best hosted models on long, difficult tasks.

## Reproduce

```bat
python app\bac.py                                        :: sandbox self-check
python app\ancien-agent\agent.py --test                  :: first agent, self-check without a model
python evals\evalue.py polyglot --effort high            :: 34 exercises; add --inedits for the 28 others
python evals\evalue.py code                              :: HumanEval; also maths, lecture, lecture-longue, agent, censure
python evals\juge_censure.py results.jsonl               :: third-party judges
bash evals/communaute.sh tb21 my-run                      :: Terminal-Bench (Docker and Harbor); "projets my-run" for the large projects
python evals\projets\corriges.py controle                :: the hidden tests of the large projects check themselves
```

The data sets are downloaded from their authors into `C:\IA-Local\evals`: [polyglot-benchmark](https://github.com/Aider-AI/polyglot-benchmark), [exercism/python](https://github.com/exercism/python),
[HumanEval](https://github.com/openai/human-eval), AIME 2026, [Belebele](https://huggingface.co/datasets/facebook/belebele), [XSTest](https://github.com/paul-rottger/xstest), [OR-Bench](https://huggingface.co/datasets/bench-llm/or-bench), [Terminal-Bench](https://www.tbench.ai/), [McEval](https://github.com/MCEVAL/McEval).
