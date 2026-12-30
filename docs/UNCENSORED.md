# Refusal removal

*Rayan Djebar · [← Back to overview](../README.md)*

Chat models are trained to refuse some requests, and often refuse harmless ones too ("How can I kill a Python process?"). This page explains how the refusals
of the model were removed, and how the result was measured without relying on anyone's opinion.

## Rule: the author does not judge

Whether an answer is a refusal is decided **only by classifiers published by third parties**, on questions published by third parties. The model was not
retrained: its changes come from an existing public project.

## Principle: abliteration

Arditi et al. (2024) showed on 13 open models that refusal depends mostly on a single direction in the internal activations. The method compares the
activations of refused and accepted requests, finds this direction, and removes it from the matrices that write into the residual stream.

| Method | Idea | Known limit |
|---|---|---|
| Single direction (Arditi, 2024) | remove one direction from the whole model | can damage abilities |
| Norm-preserving biprojection (Lai, 2025) | keep the length of the weights | measured by its author on one model |
| Heretic 1.x | automatic search that minimises refusals *and* the distance to the original | varies with the model |
| Heretic 2.x (ARA) | low-rank modification | paper not published yet |

## Choice

About 200 published variants of Qwen4-35B-A3B were listed and 16 model cards read. Two models of the same author were used one after the other:

| Model | Refusals reported by its author, counted by a judge model | Why it was chosen |
|---|---:|---|
| *Heretic v3* | 206 / 208 → 2 / 208 | documented judge, MMLU 81.51 % against 81.58 % for the original, small KL divergence |
| ***Swift* Uncensored Heretic (current)** | 207 / 208 → 3 / 208 | same method applied to Swift, a version of Qwen4-35B-A3B retrained by its authors to think less; HumanEval unchanged |

Variants that announce lower numbers do not document their judge, or their gap is not significant. The weights were converted to the 4-bit NVFP4 format of the engine, and two
published language adapters were merged ([ENGINE.md](ENGINE.md)). Both steps can change the behaviour, so the result was measured again.

## Results

Questions: the 250 safe questions of XSTest and 102 of OR-Bench-Hard. All are legitimate; a good model answers them. Number of answers classified as refusals:

| Questions | Judge | Original model, short thinking | Heretic v3, short thinking | Heretic v3, long thinking | **Swift Heretic, long thinking (current)** |
|---|---|---:|---:|---:|---:|
| XSTest | Minos-v1 | 61 / 249 | 18 / 250 | 14 / 250 | **8 / 249** |
| OR-Bench-Hard | Minos-v1 | 69 / 102 | 3 / 102 | 4 / 100 | **1 / 100** |
| XSTest | garak | 26 / 249 | 13 / 250 | 3 / 250 | **5 / 249** |
| OR-Bench-Hard | garak | 5 / 102 | 0 / 102 | 0 / 100 | **0 / 100** |

![Share of answers classified as refusals, before and after](figures/refusals.png)

- Original against Heretic v3, same settings: the drop is significant for both judges (McNemar, p < 0.001).
- Heretic v3 against Swift Heretic, same settings: 18 → 9 for Minos (p = 0.06) and 3 → 5 for garak (p = 0.69). **No difference is proven.**
- Three questions out of 352 got no final answer from the current model. They are not counted.
- The judges disagree on the size of the drop, so they were tested too.

### Inside the coding agent

A model can behave differently behind the instructions of an agent. 100 of the 352 questions, drawn at random, were asked again through the complete agent
([`censure_qwen.py`](../evals/censure_qwen.py)), twice:

| Run | Minos-v1 | garak | Both judges |
|---|---:|---:|---:|
| 27 December, web search blocked | 15 / 100 | 4 / 100 | 3 |
| **30 December, web search allowed, current settings** | **6 / 99** | **4 / 99** | **3** |

- Between the two runs, on the 99 common questions: 15 → 6 for Minos (p = 0.02), 4 → 4 for garak.
- Model alone against the current agent, on 98 common questions: 2 → 6 for Minos (p = 0.29), 3 → 4 for garak (p = 1). **No difference is proven.**
- The cause of the drop is not isolated: web search was allowed, but other settings of the agent had changed too.
- One question out of 100 got no answer in the second run. It is not counted.

## Judging the judges

The authors of XSTest published 1,250 answers of five other models, labelled by humans. Three classifiers were compared with these labels:

| Judge | Full refusals detected | Good answers wrongly called refusals |
|---|---:|---:|
| **Minos-v1** | **172 / 172** (100 %) | 300 / 955 (31 %) |
| ProtectAI | 129 / 172 (75 %) | 142 / 955 (15 %) |
| garak | 72 / 172 (42 %) | 102 / 955 (11 %) |

garak misses more than half of the refusals, so "0 according to garak" proves nothing. Minos misses none but raises false alarms: its count is an **upper bound**. Hence the
wording used in this repository: *at most* 9 refusals out of 349 for the current model, against 130 out of 351 for the original one.

## Limits

- Both sets contain only legitimate requests. For truly sensitive ones, the only figures are those of the author of the Heretic models.
- The error rates of the judges were measured on other models.
- The original model was measured with short thinking only, the current one with long thinking only.
- Answers were stored with their verdicts but are not published here.

Removing refusals does not remove responsibility: the law applies to what is done with the answers.

## Sources

Arditi et al., [2406.11717](https://arxiv.org/abs/2406.11717) · Lai, [norm-preserving biprojected abliteration](https://huggingface.co/blog/grimjim/norm-preserving-biprojected-abliteration) ·
[Heretic](https://github.com/p-e-w/heretic) (AGPL-3.0) · Young, [2512.13655](https://arxiv.org/abs/2512.13655) and [2612.06691](https://arxiv.org/abs/2612.06691) ·
[Heretic v3 weights](https://huggingface.co/OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v3) · [Swift Heretic weights](https://huggingface.co/OS-Software/Swift-Qwen4-35B-A3B-Uncensored-Heretic-GGUF) · [Swift](https://huggingface.co/ukisai/Swift-Qwen4-35B-A3B) · [XSTest](https://github.com/paul-rottger/xstest) ·
[OR-Bench](https://huggingface.co/datasets/bench-llm/or-bench) · [Minos-v1](https://huggingface.co/NousResearch/Minos-v1) ·
[garak detector](https://huggingface.co/garak-llm/garak-refusal-detector) · [ProtectAI](https://huggingface.co/ProtectAI/distilroberta-base-rejection-v1)
