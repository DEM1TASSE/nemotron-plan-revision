# Can Nemotron revise a working plan?

## 1. Explore & form a hypothesis

I explored tool use, state tracking and planning in several pilots. In a [travel task](../results/pilot/T1-revision-pilot.json), Nemotron switched trains and hotels, then chose a luggage courier serving the new station. The hotel received bags in a different area. Nemotron made the same mistake when [planning from scratch](../results/pilot/T1-static-pilot.json). I decided to start each comparison with a valid plan and vary what needed fixing.

**I believe Nemotron is more likely to fail when a replacement requires updating dependent decisions than when it requires only a local change.**

## 2. Measure it

I built [20 tasks](../results/analysis.md#task-and-trajectory-index) across four domains (travel, shopping, software deployment and logistics) and five dependency graphs (chain, fork, tree, diamond and mixed DAG). Each node represents a choice. An edge captures how one choice limits another, such as a laptop’s power requirement limiting which chargers fit.

Some changes affect only one branch. Others propagate through several choices. In five Revision tasks, two options met the immediate requirement but only one worked with later choices. I shuffled the offers and categories, exposed their attributes through tools and kept the graph hidden. I verified by enumeration that each condition had one valid solution.

**Static.** Nemotron planned from scratch. All 20 plans were complete and 10 were compatible. I used those 10 runs as prefixes for the primary comparison. A solver generated valid prefixes for the remaining tasks.

I branched each prefix at submission. Both branches shared the same history and unavailable item. Only the replacement’s attributes differed. **Local** required a single swap. **Revision** required changing one to four other choices. Both could finish in two tool calls.

I ran `nvidia/nemotron-3.5-lightning:free` once per condition at temperature 0, allowing eight turns after the disruption. I [replayed the calls](../README.md#reproduce) and counted a submission as successful only if it satisfied every constraint.

| Prefix source | Local failures | Revision failures | Exact McNemar p |
|---|---:|---:|---:|
| [Model (primary)](../results/model_prefix/paired_scores.csv) | 0/10 | 3/10 | 0.250 |
| [Solver (supplemental)](../results/clean_oracle/paired_scores.csv) | 0/10 | 6/10 | 0.031 |

## 3. Diagnose

Nemotron replaced the unavailable item correctly in all 40 dynamic runs. The [nine Revision failures](../results/analysis.md#revision-failure-audit) fell into three groups. The middle column links to excerpts and the examples link to full trajectories.

| Failure mode | Tasks | Example and full trajectory |
|---|---|---|
| Changed only the unavailable item | 4 · [C1](../results/analysis.md#c1), [T3](../results/analysis.md#t3), [D2](../results/analysis.md#d2), [M3](../results/analysis.md#m3) | [C1](../results/model_prefix/C1/Revision.json) kept the old hotel, shuttle and pass after the flight changed. |
| Missed some updates | 3 · [T4](../results/analysis.md#t4), [D4](../results/analysis.md#d4), [C3](../results/analysis.md#c3) | [T4](../results/model_prefix/T4/Revision.json) changed the carrier and label but kept a morning pickup despite noon gate hours. |
| Missed updates and made new errors | 2 · [D3](../results/analysis.md#d3), [M2](../results/analysis.md#m2) | [M2](../results/clean_oracle/M2/Revision.json) kept an incompatible GPU and selected the wrong cooler. |

**Most errors were omissions.** Across the 20 Revision tasks, [50 other choices needed to change](../results/analysis.md#counting-individual-choices). Nemotron changed 30 correctly, kept 18 outdated choices and made two incorrect replacements. It preserved all 23 choices that still worked.

I [reviewed the recorded reasoning](../results/analysis.md#reasoning-review) across all 64 post-disruption turns in the 20 Revision runs. In four of the nine failures, Nemotron never explicitly identified a compatibility conflict and changed only the unavailable item. In the other five, it identified at least one conflict but still missed a required change.

**[Tool wording may matter.](../results/analysis.md#interpreting-the-tool-description)** The system required compatible selections. The tool said “Compatibility is not checked.” Seven of ten Static failures mentioned this, compared with one of ten successes. In [T3](../results/model_prefix/T3/Static.json), Nemotron noticed a version mismatch and proceeded because the tool would accept it.

## 4. Propose improvements

**First, test two changes independently.** Clarify the tool description with “The tool checks availability. You must check compatibility.” In a separate run, remind Nemotron to check which choices each edit affects and follow those changes through the rest of the plan. Compare each intervention with the original harness using the same prefixes.

**Then fine-tune on paired repairs.** Since 18 of 20 errors involved keeping outdated choices, I’d train Nemotron to recognize when a change should propagate and where it should stop. Adapting [ToolMaze’s approach](https://arxiv.org/pdf/2606.05806#page=4), I’d generate graphs and catalogs, vary one replacement attribute, and solve both versions before writing the user requests. I’d then verify that the facts available through the tools support each solution.

Each [training record](../code/training_examples.jsonl) pairs `messages` and `tools` with `expected_tool_calls` and `expected_final_state`. In both examples, a replacement train requires a new hotel. If the hotel stays in pickup zone N1, keep the shuttle. If it moves to W2, replace the shuttle too.

**If errors persist, try reinforcement learning.** An independent verifier would replay the agent’s actions and award 1 only for a complete submission with available items that satisfy every dependency. All other outcomes score 0.

**Preventing reward hacking.** To prevent repeated guessing, I’d end each episode at the first accepted submission or after eight turns, whichever comes first. Extra edits and tool calls earn no points. I’d randomize IDs and candidate order and use a greedy string-matching baseline to detect shortcuts in the task generator.

**Preventing contamination.** Before generating tasks, I’d split graph templates and domains into training, development and test sets, keeping all counterfactual variants of each base task together. I’d exclude benchmark trajectories from training and screen for structural near-duplicates across splits by comparing dependency graphs and compatibility constraints after removing surface identifiers. I’d tune only on the development set and reserve the test set for final evaluation.

**Verification.** I’d compare each intervention with the baseline on the same held-out prefixes over repeated runs and rerun Static from scratch. I’d look for higher Revision success and fewer missed updates without more unnecessary edits or lower Local and Static success.

**Limitations and next steps.** The primary comparison had ten pairs and one run per condition. I’d repeat it and test the revised catalogs from scratch to separate planning difficulty from the effect of an existing plan.

**AI use.** I used ChatGPT and Codex to explore hypotheses, draft tasks, implement the [harness](../code/harness/), check for shortcuts, analyze traces and edit the report. I chose the comparisons and reviewed the failure cases.
