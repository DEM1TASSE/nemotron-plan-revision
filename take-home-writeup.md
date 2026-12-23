# Evaluating Dependency-Aware Replanning in Nemotron

## 1. Explore & Form a Hypothesis

I started with several small-scale experiments exploring Nemotron’s tool use, state tracking and multi-step planning.

In one pilot, I asked Nemotron to book a train, a hotel near the arrival station and luggage delivery to the hotel. When the original train became unavailable, Nemotron switched to a train arriving at Garden and selected a nearby hotel. However, the hotel’s reception was located in Brook. Nemotron chose a courier serving Garden instead of Brook, making the delivery impossible.

I therefore focused on a narrower question: given a correct initial plan, how reliably can Nemotron update other decisions affected by a change?

**I believe Nemotron is more likely to fail when a replacement requires updating dependent decisions than when it requires only a local change.**

## 2. Measure It

I built [20 tasks](results/analysis.md#task-and-trajectory-index) by combining four domains (travel, shopping, software deployment and logistics) with five dependency structures (chain, fork, tree, diamond and mixed DAG). Each node represents a decision, and each directed edge captures how one decision constrains another. For example, a laptop’s power requirements determine which chargers are compatible.

Some changes affect only one branch, while others propagate through several dependent decisions. In five Revision tasks, two candidates satisfied the immediate constraint, but only one led to a globally compatible plan. I randomized category and candidate order, exposed candidate attributes through tools and kept the dependency graph hidden. I also verified through exhaustive enumeration that each task had exactly one valid solution per condition.

**Static.** Nemotron planned from scratch. All 20 plans were complete, but only 10 satisfied all compatibility constraints. I reused the conversation and tool history from these 10 runs as model-generated prefixes. For the remaining 10 tasks, a solver generated prefixes with valid initial plans.

I branched each prefix at submission. Both branches shared the same history and unavailable item, differing only in the replacement’s attributes. **Local** required a single substitution, while **Revision** required updating one to four additional downstream decisions. Both conditions could be completed in two tool calls.

I evaluated `nvidia/nemotron-3.5-lightning:free` once per condition at temperature 0, allowing up to eight model turns after the disruption. I replayed the tool calls and counted a submission as successful only if it satisfied every constraint.

| Prefix source | Local failures | Revision failures | Exact McNemar p |
|---|---:|---:|---:|
| Model-generated | 0/10 | 3/10 | 0.250 |
| Solver-generated | 0/10 | 6/10 | 0.031 |
| **Overall** | **0/20** | **9/20** | **0.004** |

Across all 20 paired tasks, the failure rate increased from 0% in Local to 45% in Revision (two-sided exact McNemar test, p = 0.004). Both prefix groups showed the same direction of effect, although the evidence was weaker for model-generated prefixes.

## 3. Diagnose

Nemotron correctly replaced the unavailable item in all 40 dynamic runs. The [nine Revision failures](results/analysis.md#revision-failure-audit) fell into three groups.

| Failure mode | Tasks | Example |
|---|---:|---|
| Changed only the unavailable item | 4 | C1 kept the original hotel, shuttle and pass after the flight changed. |
| Missed some updates | 3 | T4 changed the carrier and label but retained a morning pickup despite the warehouse opening at noon. |
| Missed updates and made new errors | 2 | M2 retained an incompatible GPU and selected the wrong cooler. |

**Most errors involved reusing outdated choices.** Across the 20 Revision tasks, 50 downstream choices needed to change. Nemotron updated 30 correctly, made two incorrect replacements and retained 18 outdated choices. In 17 of these 18 cases, Nemotron explicitly included the outdated ID in its update call. Only one outdated selection persisted because the corresponding field was omitted. The model also preserved all 23 choices that remained valid.

I reviewed the recorded reasoning across all 64 post-disruption turns in the 20 Revision runs. In four of the nine failures, Nemotron never explicitly identified a compatibility conflict and changed only the unavailable item. In the other five, it identified at least one conflict but still missed a required change.

**Tool wording may matter.** The system prompt explicitly required compatible selections, while the submission tool’s description stated that “Compatibility is not checked.” Seven of ten failed Static runs referred to this statement, compared with one of ten successful runs. For example, in T3’s Static run, Nemotron identified a version mismatch but proceeded because the tool would accept it. This suggests that Nemotron may have misinterpreted the absence of automatic validation as permission to ignore a task requirement.

## 4. Propose Improvements

**First, test two prompt interventions independently.** (1) Clarify the tool description with “The tool checks availability. You must check compatibility.” (2) Add a self-verification prompt reminding Nemotron to reassess affected decisions and follow dependencies after each change. Comparing both interventions against the original harness using identical prefixes would help determine whether clearer instructions or explicit self-verification improves recovery.

**If prompting is insufficient, fine-tune on paired repairs.** Since 18 of the 20 incorrect downstream choices involved retaining outdated choices, I’d train Nemotron to recognize when a change should propagate and where it should stop. Inspired by [ToolMaze](https://arxiv.org/pdf/2606.05806#page=4), I’d generate diverse graphs and catalogs by varying dependency depth, branching, constraint types and disruption locations. I’d introduce paired disruptions, verify feasibility and solution uniqueness through enumeration, then generate natural-language tasks. I’d also validate semantic consistency and ensure that all information needed to solve each task is accessible through tools.

Each [training record](code/training_examples.jsonl) pairs `messages` and `tools` with `expected_tool_calls` and `expected_final_state`. In both examples, a replacement train requires a new hotel. If the hotel stays in pickup zone N1, keep the shuttle. If it moves to W2, replace the shuttle too.

**If errors persist, try reinforcement learning.** An independent verifier would replay the agent’s actions and award 1 only for a complete submission with available items that satisfy every dependency. All other outcomes score 0.

**Preventing reward hacking.** To prevent repeated guessing, I’d end each episode at the first accepted submission or after eight turns, whichever comes first. Tool confirmations alone earn no reward, nor do additional edits or tool calls. I’d randomize IDs and candidate order and use a greedy string-matching baseline to identify and eliminate shortcuts in the task generator.

**Preventing contamination.** Before generating tasks, I’d split graph templates and domains into training, development and test sets, keeping all counterfactual variants of each base task together. I’d exclude benchmark trajectories from training and screen for structural near-duplicates by comparing dependency graphs and compatibility constraints after removing surface identifiers. I’d tune exclusively on the development set and reserve the test set for final evaluation.

**Verification.** I’d compare each intervention with the baseline on identical held-out prefixes over repeated runs and rerun Static from scratch. I’d look for higher Revision success and fewer missed updates without increasing unnecessary edits or reducing Local and Static performance.

**Limitations and next steps.** Each prefix group contained ten tasks with one rollout per condition. With more time, I’d repeat the paired experiments, isolate the effect of tool descriptions through ablation, and evaluate fresh planning on the revised catalogs to separate constraint-solving difficulty from the effect of an existing plan.

**AI use.** I used ChatGPT and Codex to brainstorm potential weaknesses, run pilot experiments, generate task candidates, implement the evaluation harness, analyze trajectories and draft the report. I chose the research direction, refined the hypothesis, guided the experimental design, reviewed task validity and failure cases, and made the final decisions on how to interpret the results.
