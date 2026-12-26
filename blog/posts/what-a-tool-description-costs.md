---
title: "What a Tool Description Costs"
subtitle: "135 measured runs on an MCP server: +34% tokens bought a disciplined agent"
date: 2026-12-26
reading_minutes: 6
tags: [agents, mcp, evaluation, cfdi-copilot]
---

My agent answers questions about Mexican electronic invoicing with citations to the official SAT documentation. A few weeks ago I stopped assuming that worked and started measuring it. This time the question was different: I had just exposed the agent's three tools — corpus search, passage fetch, citation validation — as an [MCP server](https://modelcontextprotocol.io) that external agents like Claude Desktop or OpenCode can call. Before telling anyone "any agent can now use my tools," I wanted to know something almost nobody measures: **does the way you document your tools change how agents use them?**

The honest answer is yes, and not in the direction I expected. Tool descriptions didn't make the answering model smarter. They made it *disciplined* — and I have the receipts.

## The setup

The server is a thin TypeScript stdio layer that proxies the existing FastAPI backend: one source of truth, zero retrieval logic re-implemented in TS. To measure it, I built a tool-use eval harness over 45 tasks derived verbatim from my [labeled golden set](https://github.com/PabloIb21/cfdi-copilot): 40 answerable CFDI questions with gold passages, plus 5 unanswerable ones the corpus cannot support.

One detail matters more than any other: **the task prompts carry no tool-use instructions.** No "search first", no "cite your sources." If the prompts taught the agent what to do, I'd be measuring prompt compliance, not tool design. The only steering an external agent ever gets from my server is its three tool descriptions.

An external, bounded agent loop (glm-5.3, six steps max) whose *only* tools are the server's runs each task against the live stack. A separate judge model (minimax-m3) grades answers under the same discipline as my agent evals — zero-citation substantive answers fail automatically — plus a mechanical gate that flags any cited passage the tools never surfaced. Fabrication is detectable by construction.

Three variants, three full runs, adopt or revert strictly by the numbers:

| run | variant | completion | tool choice | tokens/run |
| --- | --- | --- | --- | --- |
| mcp-base | descriptions as first written | 0.675 | 0.756 | 15,545 |
| mcp-desc | rich, behavior-explicit descriptions | 0.688 | **0.889** | 21,201 |
| mcp-k10 | "use k=10 for broad questions" hint | 0.738 | 0.667 | 16,459 |

"Tool choice" is the metric I care about: searched before answering, fetched the full passage for every chunk it cited, and never cited an id the tools didn't surface.

## What the descriptions actually bought

The adopted variant rewrote the three descriptions to say the quiet part out loud: the search snippet is 280 characters and *not enough to support an answer*; fetch the full passage before citing anything; validate your citations right before you answer. Common sense, written into the only channel an external agent reads.

Tool choice jumped from 0.756 to 0.889. The agent started **reading passages in full before citing them**, which is the entire point of a grounded corpus. On the five unanswerable tasks it went from 2/5 honest declines to **5/5** — with the richer contract spelled out, it stopped trying to squeeze an answer out of unrelated snippets and said so.

And completion? 0.675 → 0.688. Inside the noise of a single run at n=40, which is exactly why I don't adopt on completion. The price of the discipline was **+34% tokens per run** ($0.0253 → $0.0339 at list price): an agent that reads what it cites simply reads more.

## The row I almost kept

The k=10 hint is the uncomfortable one. It *raised completion* by six points — the headline metric, the one that looks best in a table. And it degraded the metric that matters: tool choice fell to 0.667, because a wider first search tempts the agent into citing from snippets it never fetched.

That's a regression wearing an improvement's clothes. I reverted it; the hint survives only as an explicit `--search-k-hint` knob, off by default. If I had optimized for completion, I would have shipped the variant that makes the agent *look* better while grounding less — the exact failure mode evals exist to catch.

## Limits, stated plainly

One run per variant, so the 1–6pp completion deltas are within noise — my decisions rest on the ±9–13pp tool-choice deltas, not the small ones. The harness's own agent loop is a proxy; a real Claude Desktop session may behave differently. The judge is anchored to my inherited golden labels. Costs are list-price estimates, not bills. Zero fabricated citations across all 135 runs, which I'll take as the structural defenses doing their job.

The lesson I keep from this: **tool descriptions are an API contract that happens to be prose.** Write them like documentation and agents will skim. Write them like the contract they are — what the tool returns, what it doesn't, what you must do before you answer — and external agents behave more like the careful one you designed.

The server, the harness, and the before/after artifact are in [the repo](https://github.com/PabloIb21/cfdi-copilot). There's also a playground where the same trace streams live, tool calls and token cost included — the GIF in the README's MCP section is a real session, not a mock.

