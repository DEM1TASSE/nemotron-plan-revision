# Can Nemotron revise a working plan?

## 1. Explore & form a hypothesis

In a [travel pilot](../results/pilot/README.md), Nemotron replaced an unavailable train and booked a hotel near Garden station. It chose a luggage courier serving Garden, but the hotel received bags in Brook. It made the same mistake when planning from scratch. I decided to start each test with a valid plan and vary what needed fixing.

**I believe Nemotron is more likely to fail when a change requires updating dependent decisions than when it requires only a local replacement.**

## 2. Measure it

I built [20 tasks](../tasks/) by crossing four domains (travel, shopping, software deployment and logistics) with five dependency graphs. Nodes are choices. Edges show which choices constrain others.

| Graph | What the agent has to track |
|---|---|
| Chain | A change can pass through several choices in sequence. |
| Fork | One choice affects several others. Some can stay as they are. |
| Tree | A change can travel farther down one branch than another. |
| Diamond | Two branches meet at a choice that must satisfy both. |
| Mixed DAG | Several branches split and merge, sometimes starting from different choices. |

I hid the graphs and shuffled categories and offers. The tools returned attributes with exact values, ranges or lists of supported values. I verified by enumeration that each condition had one solution.

**Static.** Nemotron planned from scratch and produced 10 valid plans in 20 tasks. I used those 10 runs to generate prefixes, each containing the tool history and conversation through the first complete submission. For the other 10 tasks, a solver generated correct prefixes.

**Paired test.** I branched each prefix twice. The same item became unavailable. Only the replacement’s attributes differed.

- **Local** required changing that item alone.
- **Revision** required changing one to four other choices. In five tasks, two options met the immediate requirement but only one worked with later choices.

One batch update and one submission were sufficient in either branch. The tool checked availability and completeness. I replayed the calls to check that each submitted plan satisfied every constraint.

| Starting plan | Local failures | Revision failures | Exact McNemar p |
|---|---:|---:|---:|
| Model’s own plan (primary) | 0/10 | 3/10 | 0.250 |
| Solver plan (supplemental) | 0/10 | 6/10 | 0.031 |

Each row compares the same tasks under both conditions. All five software tasks fell in the solver group. I ran `nvidia/nemotron-3.5-lightning:free` once per condition at temperature 0, allowing up to eight turns after each disruption.

## 3. Diagnose

**Nemotron replaced the unavailable item in all 40 runs.** All 20 Local plans passed, compared with 11 of 20 Revision plans. I grouped the [nine failures](../results/analysis.md#revision-failure-audit) by the choices Nemotron submitted.

| What Nemotron submitted | Tasks | Example |
|---|---:|---|
| Changed only the unavailable item | 4 | C1 kept the old hotel, shuttle and pass after the flight changed. |
| Left some outdated choices in place | 3 | T4 changed the carrier and label but kept a morning pickup despite noon gate hours. |
| Kept an outdated choice and made a new error | 2 | M2 kept the old graphics card and chose a cooler that failed the new requirements. |

In [C1](../results/model_prefix/C1/Revision.json), the user wanted a hotel in the arrival area. The model’s confirmation showed the mismatch.

> Flight: Q157 (arrives Glen)
>
> Hotel: Q533 (Located in Port, shuttle stop Willow)

I [read the model’s explanation](../results/trace-analysis.md) in its first response to each replacement offer. When Nemotron named a conflict with an existing choice, 11 of 16 Revision plans passed. In the other four runs it mentioned no conflict, changed only the unavailable item and failed.

**Static revealed a possible source of confusion.** The tool said “Compatibility is not checked.” This meant the agent had to check compatibility itself. In F4 it wrote, “But need compatibility? Not checked. We'll just pick first of each.” Seven of ten failed Static runs mentioned the tool’s limitation, compared with one of ten successes.

## 4. Propose improvements

1. **Test two prompts separately.** Rerun Static with “The tool checks availability. You must check compatibility.” On the saved prefixes, prompt the model to follow each change through every affected branch before submitting. Measure how many Revision failures it fixes and how many Local plans it breaks.
2. **Train on paired repairs.** Generate valid plans and vary one replacement attribute. Each [training example](../code/training_examples.jsonl) contains `messages`, `tools`, `expected_tool_calls` and `expected_final_state`. In one example, the new hotel stays in pickup zone N1, so keep the shuttle. In the other, it moves to W2, so change the shuttle too.
3. **Evaluate on held-out tasks.** Reserve entire graph templates and domains, keep paired variants together and exclude near duplicates. If errors persist, try reinforcement learning. Award one point only if the first accepted submission passes all constraints. Incompatible plans, timeouts and refusals score zero.

I’d next repeat the ten primary pairs and check whether the same errors occur when planning from scratch with the revised catalogs.

**[Reproduce](../README.md#reproduce)** from the repository root with Python 3.10+. Score and verify the saved runs offline.

```sh
python3 eval.py results
python3 verify_findings.py
python3 trace_analysis.py
```

For a new sample, set `OPENROUTER_API_KEY` and run both commands.

```sh
python3 rerun_benchmark.py --out new-rollouts
python3 eval.py new-rollouts
```

**AI use.** I used Codex to draft tasks, test for shortcuts in the catalogs, implement the simulator and scoring scripts, and compare saved tool calls with the final plans. It also helped review the model’s explanations and edit this report. I chose the paired comparison and kept the solver results separate.
