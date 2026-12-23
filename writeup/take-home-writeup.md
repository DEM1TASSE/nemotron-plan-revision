# Can Nemotron repair a plan when one choice changes?

## 1. Explore and form a hypothesis

In an early travel task, Nemotron booked luggage delivery for Garden, the station nearest the hotel. The courier needed to serve Brook, the hotel's reception area. The model made the same mistake after a train change and when planning from scratch. That left me with a narrower question: when the model already has a working plan, does changing one part make it harder to get the rest right? [Pilot trajectories](../results/pilot/README.md)

**Hypothesis.** I believe Nemotron fails to update downstream choices more often when a replacement changes the constraints on an existing correct draft than when a local swap is sufficient.

## 2. Measure it

**Task design.** I crossed five dependency structures (chain, fork, tree, diamond and mixed graph) with four domains (shopping, travel, deployment and logistics) for 20 tasks. A chain might link a flight to a hotel, a shuttle stop and a pass. A diamond might require a connector that works with both a runtime and a database. I used exact matches, supported lists and inclusive ranges.

I wrote the catalog templates and replacement attributes. The harness assigns IDs, shuffles categories and offers with a fixed seed, and enumerates the catalog to verify that each condition has one valid plan. I varied where the outage happened and how much of the draft it affected. Revision requires one to four downstream changes. Five tasks have a candidate that fits its immediate constraints but leaves no valid way to finish. The model sees the user request, tool definitions and catalog attributes. The scorer uses the dependency graph and solution.

**Experimental settings.**

- **Static.** The model builds a draft from scratch with no outage. All 20 drafts were eventually complete, and 10 were compatible. I used the model's own history for those ten. For the rest, a solver built a correct draft from a fresh conversation using the same prompt and tools.
- **Local.** At the first complete submission, one offer goes out of stock. The replacement has the same relevant attributes, so the existing downstream choices still fit.
- **Revision.** The same offer goes out of stock and the replacement has the same ID as in Local, but its attributes require downstream edits. The two branches share the same history until the tool response. Both can finish with one batch edit and one submission.

I ran `nvidia/nemotron-3.5-lightning:free` at temperature 0, with up to eight turns after the outage. The submission tool checks completeness and availability. I replayed each saved trajectory offline to check compatibility.

**Assumptions.** I use one rollout per condition to estimate performance on this suite. A solver-built draft is a valid starting state for the supplemental test of repairs from a correct plan.

| Starting draft | Local failures | Revision failures | Increase in failures | Exact McNemar p |
|---|---:|---:|---:|---:|
| Model, primary | 0/10 | 3/10 | +30 pp | 0.250 |
| Solver, supplemental | 0/10 | 6/10 | +60 pp | 0.031 |

Every pair with a different outcome favored Local. The primary result is based on three such pairs, so I treat it as directional evidence. The two rows cover different tasks.

## 3. Diagnose

The model selected the correct replacement in **40/40** runs. In Revision, it got **30/50** required downstream edits right and kept **23/23** choices that still fit. Of the 20 downstream errors, **18 were old choices left in place**. The remaining two were new incompatible choices.

- **Nothing downstream changed (4 failures).** In C1, `Q157` arrived in Glen. The model made the same update in both arms: it swapped the flight and kept the Port hotel, shuttle and pass. That was correct in Local, where `Q157` still arrived in Port. In Revision all three needed to change.
- **One branch was missed (3).** In T4, the new warehouse opened at noon. The model changed the carrier and label but kept a morning pickup.
- **The repair introduced a new mismatch (2).** In D3, the model kept the old connector and chose a new runtime. The connector that fit that runtime and database required TOML settings that were unavailable. The runtime choice had to change too.

All nine drafts got a confirmation because the offers were available. The errors suggest the model may be too conservative about changing an existing draft. In the three primary failures, each downstream choice was uniquely determined once its parents were correct. Even there, the trace cannot tell me whether the model skipped a check or misunderstood a field. [Full failure audit](../results/analysis.md)

## 4. Propose improvements

1. **Test a pre-submit check.** Add one instruction to recheck choices affected by the replacement. Compare it with the original prompt on the same histories, tools and budget. If errors persist, try a validator that returns the conflicting choices and measure whether the model can repair them.
2. **Fine-tune on the repairs it misses.** Generate full cascades, branch-specific repairs and pairs with the same draft but different replacement attributes. Add candidates that pass a local check and fail farther downstream. Each record contains `messages`, `tools`, `expected_tool_calls` and `expected_final_state`. In the two [example records](../code/training_examples.jsonl), an East-bound train requires a new hotel only. A West-bound train requires both a new hotel and a new shuttle.
3. **Use RL if those errors persist.** Reward the first accepted submission only if the simulator verifies a complete, available and compatible plan. Give zero for timeouts, refusals and incompatible submissions. Measure Revision success and unnecessary edits, with Static and Local as regression checks. Hold out graph templates and domains, keep paired examples together, and exclude benchmark traces and near duplicates.

One rollout per condition limits what I can say about the failure rate. Next I would run the revised catalogs from scratch, then test whether showing the original selection calls changes what the model keeps.

**Reproduction and AI use.** Run `python3 verify_findings.py` to replay the saved results. I used AI to review the design, implement solver histories and sampling, inspect traces, verify metrics and edit this report.
