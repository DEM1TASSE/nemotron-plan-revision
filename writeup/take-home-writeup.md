# Dependency-aware plan revision in Nemotron

## 1. Exploration and hypothesis

In a four-task pilot, Nemotron chose a courier serving Garden, the hotel’s nearest station, instead of Brook, its reception zone. It made the same mistake after a train change and when planning from scratch. That error alone could not tell me whether updating a plan poses an additional challenge. I therefore compared two repairs starting from the same correct draft.

**Hypothesis.** Given the same correct draft, Nemotron is less likely to submit a compatible plan when replacing an unavailable item requires downstream changes than when a local swap suffices.

## 2. Task design and coverage

I crossed four domains (shopping, travel, deployment and logistics) with five dependency structures to build 20 tasks. Chains test successive changes, forks and trees test selective updates, and diamonds require a choice to satisfy two parents. Mixed directed acyclic graphs combine these demands.

Each node represents a decision category. Edges require matching values, membership in a supported list or a value within an inclusive range. The model sees the request, tools and catalog attributes. Only the evaluator sees the graph and solution.

I curated graph templates, catalog entries and replacement attributes. A seeded generator assigns IDs and shuffles categories and offers. I verified by enumeration that each condition has exactly one solution. I varied the location of the outage and how far changes propagate. Five tasks include a locally valid option that leads to a dead end.

## 3. Setups and results

**Static.** Starting from scratch without an outage, Nemotron submitted 20 complete plans. Ten satisfied every constraint. I used those ten histories for the primary analysis. For the other ten tasks, a solver started a fresh conversation with the same prompt and used the same tools to build a correct draft. Nemotron performed all subsequent repairs.

I branched each history just before the tool answered the first complete submission. Both branches report the same unavailable item and replacement ID. Only the replacement’s attributes differ. All other offers and their order stay fixed.

- **Local.** The replacement preserves the original specifications. Changing its ID suffices.
- **Revision.** The replacement invalidates one to four downstream choices. Both branches can finish with one batch update and one submission.

I sampled `nvidia/nemotron-3.5-lightning:free` once per branch at temperature 0, allowing eight more turns. The tool checks only completeness and availability. I replayed the calls offline and counted a submission as successful only if it matched the unique compatible plan. The model received no compatibility feedback.

| Initial draft source | Pairs | Local failures | Revision failures | Success gap | Exact p |
|---|---:|---:|---:|---:|---:|
| Model (primary) | 10 | 0/10 | 3/10 | −30 pp | 0.250 |
| Solver (supplemental) | 10 | 0/10 | 6/10 | −60 pp | 0.031 |

The gap is Revision minus Local success in percentage points. All three discordant primary pairs favored Local. The direction matches the hypothesis, but the primary result is inconclusive (two-sided exact McNemar test). The two groups cover different tasks, so comparing rows cannot isolate the effect of draft source.

## 4. Failure diagnosis

Nemotron chose the correct replacement in all 40 repairs. That alone solves Local. In Revision, it corrected 30 of 50 affected choices and preserved all 23 that remained valid. **Of 20 downstream errors, 18 retained an obsolete choice and two introduced a new mismatch.** These counts are descriptive because choices within a task are correlated.

All nine failed plans were complete and received confirmation. The tool checked availability, leaving compatibility to the agent. Each excerpt from the [failure audit](../results/analysis.md) condenses a tool observation and the next update.

**No propagation · 4 failures · C1, travel**

```text
Q157 arrives in Glen  ->  update_itinerary(flight=Q157, hotel=Q533, shuttle=Q941, pass=Q918)
```

The agent kept the Port hotel, shuttle and pass. Moving to Glen required changing all three.

**Partial propagation · 3 failures · T4, logistics**

```text
Q412 opens at noon  ->  update_shipment_order(warehouse=Q412, pickup=Q912, carrier=Q659, label=Q273)
```

It updated the carrier and label but kept morning pickup Q912, before the new warehouse opened.

**Old and new errors · 2 failures · D3, deployment**

```text
Q719 needs Beryl and Sky  ->  update_deployment_config(runtime=Q179, database=Q184, connector=Q279)
```

The agent kept the old connector. Its new runtime supports Beryl, but pairing it with Sky requires a connector whose TOML settings are unavailable. The runtime must change too.

**Why might old choices persist?** The pattern suggests a possible **conservative revision bias**. The model may default to preserving earlier choices unless it notices a conflict. None of the three primary failures required lookahead. The traces cannot distinguish a skipped check from a misread constraint, as the pilot illustrates.

## 5. Prioritized improvements

**1. Test self-checking.** Add one instruction to recheck affected choices before submitting. Compare with the original prompt on identical histories, tools and budgets. The model must identify conflicts itself.

**2. Fine-tune on Revision tasks only.** Use full cascades for missed updates and branching tasks for partial repairs. Pair two disruptions of the same draft. Both must change downstream choices, but a specific choice stays valid in only one. Include locally valid options that lead to dead ends.

A solver labels the smallest valid edit. Use `messages` and `tools` as inputs, `expected_tool_calls` as targets and `expected_final_state` for grading. Both [training examples](../code/training_examples.jsonl) start from t1 / h1 / s1 at North. Both require a new hotel, but only the West hotel changes the shuttle stop. Confirm after each edit.

| Replacement | Required edit | Final train / hotel / shuttle |
|---|---|---|
| t2 to East · same stop | train=t2, hotel=h2 | t2 / h2 / s1 |
| t2 to West · new stop | train=t2, hotel=h3, shuttle=s2 | t2 / h3 / s2 |

**3. Use RL for persistent Revision errors.** Sample multiple repairs per Revision draft within a fixed turn budget. Score the first accepted submission once. Award 1 only for a complete, available, compatible plan. All other outcomes, including refusal and timeout, earn 0. Rewarding edits invites needless changes. Rewarding confirmation would credit all nine failed plans.

**Evaluation.** Reserve Static and Local for regression tests. Hold out domains and graph templates, keep pairs together and exclude benchmark traces and near-duplicates. With the original prompt, require higher Revision success and downstream update recall. Check for regressions in preservation accuracy and in Static and Local success.

**Limits and next test.** One rollout per condition on 20 curated tasks limits generalization. Test each revised catalog from scratch. Then fix the draft, catalog and budget and vary only the visibility of earlier selection calls. More obsolete choices with those calls visible would support a history effect.

**Reproduction and AI use.** Run `python3 verify_findings.py` from the repository root to replay saved runs offline. I used AI to review the design, implement solver histories and sampling, inspect traces, verify metrics and prepare this report.
