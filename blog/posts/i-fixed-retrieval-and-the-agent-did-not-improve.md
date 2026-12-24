---
title: "I Fixed Retrieval and the Agent Did Not Improve"
subtitle: "A textbook retrieval fix, measured end-to-end through the agent, that moved the product metric by exactly zero"
date: 2026-12-24
reading_minutes: 6
tags: [retrieval, evaluation, rag, cfdi-copilot]
---

My retrieval eval said the lexical half of hybrid search was broken: 66 of my 85 golden questions matched nothing at all. I implemented the named fix, re-ran the whole pipeline, and measured it end-to-end through the agent. Correctness went from 0.812 to 0.812.

Zero. Here's what that taught me about eval discipline.

## The broken half

[cfdi-copilot](https://github.com/PabloIb21/cfdi-copilot) is a grounded Q&A agent over Mexico's official CFDI/SAT invoicing docs — 418 passages in Postgres + pgvector, hybrid retrieval fusing BM25-in-Postgres with vector search via RRF (k=60). Both halves run on every query.

The retrieval eval measures recall of gold chunks over the 85 answerable golden questions, and the lexical half was honestly weak:

| system | recall@10 | recall@20 | MRR@10 |
| --- | --- | --- | --- |
| lexical (BM25, spanish) | 0.129 | 0.129 | 0.118 |
| vector (qwen3-embedding-8b, 1024d) | 0.894 | 0.965 | 0.538 |
| hybrid (RRF k=60) | **0.894** | **0.965** | **0.546** |

The cause was precise: `plainto_tsquery` ANDs every token. A real Spanish question — ten-plus content words — becomes a conjunction that no single passage satisfies, so 66/85 questions matched nothing and lexical recall@10 sat at 0.129 against the vector half's 0.894. The named fix was `websearch_to_tsquery`, which or-tokens the query instead. Standard, well-documented, obviously right at the retrieval layer.

## Measuring it the only way that counts

Here's where it's tempting to stop: deploy the fix, re-run the retrieval eval, watch lexical recall climb, ship. I didn't do that. The retrieval metric is a proxy; the product is the agent's answers, graded by an LLM-as-judge (minimax-m3, model-separated from the answerer glm-5.3, anchored to labeled key points). So the websearch fix went in and the *full agent eval* ran over the same golden set, same corpus, same judge, same scoring rules.

Every row below is one full run:

| run | config | correctness | tokens/case | Δ correctness |
| --- | --- | --- | --- | --- |
| t6-base | glm-5.3, k=5 | **0.812** | 10,524 | — |
| t6-websearch | lexical=websearch | 0.812 | 10,896 | +0.000 |
| t6-flash | glm-5.3-flash | 0.729 | 8,546 | −0.082 |
| t6-k3 | glm-5.3, k=3 | 0.835* | 10,044 | +0.024 |

\* noise: 21 per-case verdicts flipped on that delta; k=5 kept.

The flash row is the decision aid it exists to be — the smaller model costs 8.2 correctness points for −21% input tokens, −67% output tokens and −39% latency — but the row that matters here is websearch: a real, verified retrieval improvement that changed agent correctness by exactly nothing.

## The twist: churn underneath a flat mean

The flat 0.812 hides motion. Comparing the base and websearch runs case by case, 27/85 per-case verdicts flipped — 13 worse, 14 better. Same model, same corpus, same judge, same scoring rules; the aggregate is identical and nearly a third of the individual verdicts disagree.

That's pure LLM run-to-run variance. The agent is nondeterministic, the judge is nondeterministic, and the per-case surface between two runs is noisy even when the distribution is stable. The mean can't see it; only the churn can. So the honest way to read these tables is: single-run deltas under ~0.03 are within run-to-run variance, and any before/after claim needs per-case churn reported alongside the means, not just the headline number. This is also why the k=3 row, +0.024, wasn't adopted — 21 flipped verdicts under a delta smaller than the noise floor is not evidence of improvement; k=5 stayed.

Small slices swing the same way, if you let them: the held-out set is 12 questions, and the flash run scored 0.917 on it — *higher* than the base's 0.875 — while scoring 8.2 points lower overall. Never narrate a 12-case slice against an 85-case one.

## Lesson one: the subsystem metric lied about where the failures were

Why didn't a genuine retrieval fix move the agent? Because the vector half of hybrid search was already carrying the recall: 0.894 recall@10, 0.965 recall@20. The gold chunk was in front of the model's context in the overwhelming majority of cases, through the vector path. The lexical half was broken, yes — but it wasn't the bottleneck. The agent's actual failures live downstream, in synthesis and citation: answers that had the right passage and fumbled the key points, partial answers, occasionally a judge-inconclusive counted as zero.

Retrieval metrics told me where retrieval was weak. They didn't tell me the product was weak *because of retrieval*. Only the end-to-end number could say that, and it said no.

## Lesson two: report the change you did NOT adopt

The `websearch_to_tsquery` fix works, is implemented, and is not shipped — and the before/after table documents exactly that, with the zero delta. I think that row is worth more than a hundred-point correctness gain claimed loosely. It's the difference between an eval suite that exists to confirm what you built and one that exists to decide what you ship. Negative results are evidence too. If your blog post, README, or report only contains the changes you adopted, your readers should wonder what else you ran.

## Limits

All of these are single-run-per-configuration numbers with no repetition or variance estimate; the judge is anchored to the golden set's labeled key points and not calibrated against independent human review — documented limitations in every run report, not footnotes I'm hiding. The 0.812 baseline held up at 0.875 on the 12 held-out cases, which is the closest thing I have to an out-of-sample check.

## The lesson

When you improve a subsystem and the product metric doesn't move, you've learned two things for the price of one run: the subsystem wasn't the bottleneck, and your measurement pipeline is honest enough to tell you so. Fix the thing the end-to-end metric implicates, not the thing the subsystem metric embarrasses. And when you publish the result, publish the flat row, the flipped verdicts, and the change you rejected — [the repo](https://github.com/PabloIb21/cfdi-copilot) has all of it, reports and artifacts, exactly as it ran.
