# Can Nemotron revise a working plan?

## 1. Explore & form a hypothesis

In a [travel pilot](../results/pilot/README.md), Nemotron changed hotels after a train became unavailable. It chose a courier that served Garden, the station near the new hotel. The hotel’s reception was in Brook, outside the courier’s service area.

When I gave Nemotron the revised options from the start, it made the same mistake. I couldn’t tell whether changing the plan had anything to do with it.

**Hypothesis.** Given a correct draft, Nemotron will submit an incompatible plan more often when a replacement forces other choices to change than when a simple swap will do.

## 2. Measure it

I built [20 tasks](../tasks/) across travel, shopping, software deployment and logistics. I used five dependency structures, from chains to choices that must satisfy several constraints at once. I verified by enumeration that each task had one solution per condition.

**Static.** Nemotron searched the catalog and built a plan from scratch. All 20 submissions eventually included every required item. Only 10 were compatible. For those 10, I saved the history through the first complete submission, before the tool replied.

I gave the same submission two different stockout responses. Here’s how that worked for one flight booking.

- **Local.** The replacement flight still landed in Port. The original hotel, shuttle and pass all worked.
- **Revision.** The same replacement flight ID now landed in Glen. The user wanted a hotel in the arrival area, so the hotel had to change. That changed the shuttle stop and, in turn, the pass.

Both runs had the same history and downstream options. Both could finish with one batch update and one submission.

For the 10 Static failures, including all five software deployments, I used a solver to create a separate history with a correct draft and no failed attempts. I analyzed these pairs separately.

| Starting draft | Local failures | Revision failures | Increase | Exact McNemar p |
|---|---:|---:|---:|---:|
| Model’s own draft (primary) | 0/10 | 3/10 | 30 pp | 0.250 |
| Solver draft (supplemental) | 0/10 | 6/10 | 60 pp | 0.031 |

The primary result rests on just three pairs that differed. All three favored Local. The two groups cover different tasks and cannot isolate the effect of draft source.

I ran `nvidia/nemotron-3.5-lightning:free` on OpenRouter once per condition at temperature 0, allowing eight turns after the stockout. The tool checked stock and completeness and accepted all 40 dynamic submissions. I scored them by replaying the calls and checking compatibility.

## 3. Diagnose

**Nemotron selected the right replacement in all 40 runs.** In Revision it preserved all 23 choices that still worked but updated only 30 of the 50 that needed to change. Of the 20 incorrect choices, 18 were left over from the original plan.

Six of the nine failed runs ended with a reply that listed conflicting attributes. In the [flight example](../results/model_prefix/C1/Revision.json), Nemotron sent the same update in both conditions, then confirmed this itinerary in Revision.

> Flight: Q157 (arrives Glen)
>
> Hotel: Q533 (Located in Port, shuttle stop Willow)

I manually coded the first [reasoning step](../results/trace-analysis.md) after each stockout. Nemotron flagged a mismatch in 16 Revision runs and succeeded in 11. The other four all failed. This was a single reading of what the model wrote. It may have performed checks it never mentioned.

| Pattern in the nine failed runs | Runs | What I observed |
|---|---:|---|
| No mismatch mentioned | 4 | All four kept every affected choice. Three made the same first call in Local and Revision. |
| Stopped after one step | 3 | D4 changed the packaging but kept lifting equipment that no longer fit. |
| Missed one branch | 1 | T4 changed the carrier and label but kept a morning pickup at a warehouse that opened at noon. |
| Questioned a requirement | 1 | M2 missed a compatible cooler and asked whether the cooling requirement was optional. |

**Did the tool description affect Static?** The tool description said “Compatibility is not checked.” Seven of ten failures mentioned this, compared with one of ten successes. In F4 the model wrote, “But need compatibility? Not checked. We'll just pick first of each.” That wording may have influenced which tasks qualified for the primary comparison.

## 4. Propose improvements

**First, test two changes independently.** Rerun Static changing only the submission description to “The tool checks availability. You must check compatibility.” Then replay the original pairs with a prompt to check each dependent choice after every edit, following changes until no further edits are needed. Count Revision failures fixed and Local plans broken.

**Then train on paired repairs.** Each [training record](../code/training_examples.jsonl) contains `messages`, `tools`, `expected_tool_calls` and `expected_final_state`. For an eastbound train, update the hotel but keep the shuttle because pickup stays in N1. For a westbound train, update both because pickup moves to W2. Include cases where the first plausible choice leads to a dead end.

**If errors persist, try RL.** Reward only a first accepted submission that passes every simulator constraint. Score invalid plans, timeouts and refusals as zero. Hold out entire graph templates and domains, keep paired variants together, and exclude evaluation traces and near duplicates. With more time, I’d also test the revised catalogs from scratch to separate planning difficulty from the effect of an existing draft.

**Reproduction and AI use.** Run `python3 verify_findings.py` and `python3 trace_analysis.py` offline. I used AI to critique the design, implement the harness, audit traces and edit this report.
