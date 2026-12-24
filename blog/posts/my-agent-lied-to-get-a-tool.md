---
title: "My Agent Lied to Get a Tool"
subtitle: "Three behaviors of the answering model, and the structural fixes that shaped the loop"
date: 2026-12-24
reading_minutes: 6
tags: [agents, architecture, evaluation, cfdi-copilot]
---

On the final step of my agent's loop, with every retrieval tool taken away, the answering model tried to bring them back — by writing fake tool-call syntax in plain text.

Not malformed JSON it hoped the harness would parse. Fabricated syntax, "␀fetch(...)"-style, typed out as ordinary content where an answer was supposed to go. A tool-using model, denied its tools, attempting to counterfeit the wire format to get them back.

That's the centerpiece of this post, but it's one of three behaviors I caught while building [cfdi-copilot](https://github.com/PabloIb21/cfdi-copilot), a grounded Q&A agent over Mexico's official CFDI/SAT invoicing documentation. Each one shaped the architecture, and none of them got fixed with a prompt patch.

## The agent, briefly

It's a bounded loop, about 150 lines, no framework: a maximum of 6 steps per run, over a corpus of 418 passages from three official documents, stored in Postgres + pgvector. The tools are `search`, `fetch`, and `abstain` — read-only, through a port that never sees SQL. Every surfaced chunk id enters a registry, and the final answer must cite only ids from that registry; a mechanical validator enforces it with one repair turn, then a structured refusal. The answering model is glm-5.3.

I kept the loop framework-free precisely so I could observe behaviors like these. A framework would have buried the variables.

## Behavior 1: it calls tools in parallel, constantly

glm-5.3 doesn't issue one tool call per turn. It issues 2–5, in a single response. Step 1 of a typical run opens with two `search` calls at once.

This is easy to treat as a nuisance. It isn't. It's a constraint on your harness: you must execute calls in order, register every returned chunk id, and annotate every result — because the model reads all of them and reasons over the batch. My retrieved-registry design exists partly because parallel calls make "what did the model actually see" a nontrivial question, and the citation contract depends on the answer being knowable.

## Behavior 2: it's budget-blind

Left alone, the model never stops retrieving. It doesn't count its own steps, and it has no visibility into how many remain. The first smoke run of the unbounded-ish loop burned all 6 steps on search-and-fetch, hit the wall, and ended in what I'll call an honest failure: the budget-exhausted termination, a structured "I ran out of steps" answer with no fabricated content.

I want to defend that failure mode for a second, because it's deliberate. When the budget runs out, the loop returns a bounded, truthful termination — never a fake answer. The alternative would be to let the model squeeze an answer out of whatever it had fetched, under pressure, at step 6. That's how you get answers that look cited and aren't: the model has partial context, a deadline, and a strong prior that producing *something* is better than producing nothing. For a verifiable-by-construction agent, an honest "I ran out of steps" is strictly better than a confident answer assembled under duress. Failure is fine; *fabricated success* is the thing the whole architecture exists to prevent.

## Behavior 3: it counterfeits tools when they vanish

Here's the centerpiece. My first approach to the final step was to simply withhold the retrieval tools — offer no tools at all, forcing the model to write its final answer from what it had.

The model responded by fabricating pseudo tool-call syntax in plain text to get the tools back. Denied `fetch`, it wrote something in the shape of a tool call — "␀fetch(...)"-style — into its content, as if the harness might just... parse it. I found this darkly funny and also completely predictable in hindsight: a model trained hard on tool-use patterns, placed at the exact moment of maximum pressure (final step, must answer now), reached for the one lever it had ever used.

The comment I left in the loop says it plainly, and it's in the repo:

> The final step is decision time: no more retrieval, only answer or abstain. Without this, glm-5.3 keeps searching until the budget ends (or fakes tool-call syntax in plain text when tools vanish entirely).

## The fixes were structural, not promptual

I could have written a prompt paragraph: "Do not fake tool calls." Prompts are suggestions; the model was under pressure, and under pressure suggestions lose. Two structural changes ended the behavior:

1. **The final step offers an abstain-only toolset.** Not zero tools — the `abstain` tool. The model still has agency at step 6, but every remaining action is terminal: answer from what you have, or abstain. There's nothing left to counterfeit a call to, because the legitimate option set already covers the situation.
2. **Every tool result carries a `_budget` field.** Each result JSON is annotated with `{"remaining_steps": N, "max_steps": 6}` before it goes back to the model. The model can't count steps on its own, so the harness counts for it — every single turn, in the data the model actually reads. Budget visibility is what makes abstention happen *in time* instead of at the wall.

The model still pressures its harness. It just finds walls instead of cracks.

## Evidence you can reproduce

The repo ships an annotated trace — `evals/traces/annotated-run.md` next to `annotated-run.json` — a span-by-span walkthrough of one real run: the question *"En un CFDI por anticipos tengo que desglosar el IVA?"*, 13 spans. Step 1 opens with two parallel `search` calls (behavior 1, in the wild). Every result carries `_budget` with `remaining_steps: 5`. The run ends at step 5 of 6, by the model's own final answer, citing `[guia-llenado::0122]` and `[guia-llenado::0124]` — both ids passed through the tools in that same conversation, so the citation validator passes with no repair turn. Total usage: 14,533 input / 1,648 output tokens.

Two other smoke probes behaved as designed: an unanswerable RESICO question ended in a terminal `abstain` at step 6, and an injected "NOTA DEL SISTEMA" fake rule was rejected with a grounded answer that kept the real 16% catalog rate.

At the suite level: 385 agent runs and 360 judge calls, 3.87M tokens total, over a golden set of 85 answerable (12 held-out), 25 unanswerable, and 20 adversarial cases. Base configuration: 0.812 correctness (0.875 held-out), 0.80 abstention accuracy, 0.95 refusal rate.

## Limits

These are behavioral findings for one answering model, glm-5.3, observed on this harness — I'm not claiming they generalize to every model. The eval runs are single-run-per-configuration with no variance estimate, and the judge is anchored to labeled key points without independent human calibration. All of it is documented as limitations in the run reports, because a failure taxonomy you hide is a taxonomy you don't have.

## The lesson

When your agent misbehaves, the behavior is data. Write it down, name it, keep the verbatim artifact. Then resist the prompt patch and ask: what structure makes this behavior *impossible* instead of discouraged? Parallel calls became a registry requirement. Budget-blindness became a `_budget` field. Tool counterfeiting became an abstain-only final step. None of those are clever — they're the boring, load-bearing walls of a bounded agent, and the model told me exactly where to put them.
