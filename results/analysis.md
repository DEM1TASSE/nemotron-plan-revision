# Plan revision benchmark analysis

## Main hypothesis

Nemotron is less likely to submit a compatible plan when a replacement requires downstream changes than when it requires only a local substitution. Each pair shares a correct initial draft and identical history up to the first complete submission. The submission returns an unavailable offer and a replacement. In Local, the existing downstream selections remain compatible. In Revision, at least one must change. Both conditions can be completed with one batch update and one submission.

Success requires a submitted draft whose selections satisfy all compatibility constraints. The simulator checks completeness and availability at submission. An offline replay checks compatibility.

## Paired results

| Prefix source | Complete pairs | Local | Revision | Revision minus Local | Exact McNemar p |
|---|---:|---:|---:|---:|---:|
| Model-generated, primary analysis | 10 | 10/10 | 7/10 | −30 pp | 0.250 |
| Clean Oracle, supplemental analysis | 10 | 10/10 | 4/10 | −60 pp | 0.031 |

The primary analysis used the 10 tasks on which the model produced a correct initial draft. The supplemental analysis used the other 10 tasks. For each supplemental task, a deterministic Oracle queried the catalog, created the correct draft and issued the submission call from an empty draft and fresh conversation. The original system instruction and user request were used. No model-generated messages, reasoning or tool history from the failed Static run were carried over. Each synthetic prefix was reused in both arms.

All nine discordant pairs favored Local. In all nine, the model selected the correct replacement and submitted a complete draft. Four kept every downstream selection that needed to change (C1, T3, D2 and M3). Three fixed some dependencies and left the rest stale (T4, D4 and C3). Two combined stale selections with new incompatible selections (D3 and M2). For example, in C1 the replacement flight arrived in Glen. The model changed the flight and retained the old hotel, shuttle and pass. The simulator confirmed the draft, but replay found that all three downstream selections needed to change.

Each comparison pairs the same task under Local and Revision. The model group covers the ten tasks with a valid Static plan. The solver group covers the other ten, including all five software tasks.

## Revision failure audit

| Prefix source | Task | Correct downstream updates | Old choices retained | Other incorrect choices |
|---|---|---:|---|---|
| Model | C1 | 0/3 | Hotel, shuttle, pass | — |
| Model | T4 | 2/3 | Pickup | — |
| Model | D4 | 1/2 | Rig | — |
| Oracle | C3 | 1/4 | Library, plugin, config | — |
| Oracle | T3 | 0/3 | Compiler, linker, reader | — |
| Oracle | D2 | 0/2 | CPU, PSU | — |
| Oracle | D3 | 1/3 | Connector | Runtime |
| Oracle | M2 | 1/4 | GPU, bracket | Cooler |
| Oracle | M3 | 0/2 | Adapter, config | — |

### Counting individual choices

Each task has four to six choices. In [C1](model_prefix/C1/Revision.json), for example, the flight, hotel, shuttle and pass make up **one task with four choices**. The flight was the unavailable item. Nemotron replaced it but kept the three old bookings, so C1 contributes one failed task and three missed updates.

Across the 20 Revision plans there were **93 choices**. Set aside the 20 unavailable items, one per plan, which the model replaced correctly. Comparing the initial and revised solutions leaves 73 other choices.

- **23 could stay.** Nemotron kept all 23.
- **50 had to change.** Nemotron made 30 correct changes (17 of 22 with model prefixes and 13 of 28 with solver prefixes), kept 18 invalid choices and selected two new incompatible ones.

For each row, total choices = 1 replacement + still valid + required changes. Required changes = correct changes + stale choices + wrong new choices. Each task counts once in the paired test.

| Revision task | Total choices | Still valid | Required changes | Correct changes | Stale choices | Wrong new choices |
|---|---:|---:|---:|---:|---:|---:|
| [C1](model_prefix/C1/Revision.json) | 4 | 0 | 3 | 0 | 3 | 0 |
| [C2](clean_oracle/C2/Revision.json) | 4 | 0 | 3 | 3 | 0 | 0 |
| [C3](clean_oracle/C3/Revision.json) | 5 | 0 | 4 | 1 | 3 | 0 |
| [C4](model_prefix/C4/Revision.json) | 4 | 2 | 1 | 1 | 0 | 0 |
| [D1](model_prefix/D1/Revision.json) | 4 | 1 | 2 | 2 | 0 | 0 |
| [D2](clean_oracle/D2/Revision.json) | 4 | 1 | 2 | 0 | 2 | 0 |
| [D3](clean_oracle/D3/Revision.json) | 5 | 1 | 3 | 1 | 1 | 1 |
| [D4](model_prefix/D4/Revision.json) | 4 | 1 | 2 | 1 | 1 | 0 |
| [F1](model_prefix/F1/Revision.json) | 4 | 2 | 1 | 1 | 0 | 0 |
| [F2](model_prefix/F2/Revision.json) | 4 | 1 | 2 | 2 | 0 | 0 |
| [F3](clean_oracle/F3/Revision.json) | 5 | 1 | 3 | 3 | 0 | 0 |
| [F4](clean_oracle/F4/Revision.json) | 4 | 2 | 1 | 1 | 0 | 0 |
| [M1](model_prefix/M1/Revision.json) | 5 | 1 | 3 | 3 | 0 | 0 |
| [M2](clean_oracle/M2/Revision.json) | 6 | 1 | 4 | 1 | 2 | 1 |
| [M3](clean_oracle/M3/Revision.json) | 5 | 2 | 2 | 0 | 2 | 0 |
| [M4](model_prefix/M4/Revision.json) | 6 | 3 | 2 | 2 | 0 | 0 |
| [T1](model_prefix/T1/Revision.json) | 5 | 1 | 3 | 3 | 0 | 0 |
| [T2](clean_oracle/T2/Revision.json) | 5 | 1 | 3 | 3 | 0 | 0 |
| [T3](clean_oracle/T3/Revision.json) | 5 | 1 | 3 | 0 | 3 | 0 |
| [T4](model_prefix/T4/Revision.json) | 5 | 1 | 3 | 2 | 1 | 0 |
| **20 tasks** | **93** | **23** | **50** | **30** | **18** | **2** |

Run `python3 verify_findings.py` for the totals under `choice_diagnostics`. The `needed` and `updated` columns in [model scores](model_prefix/paired_scores.csv) and [solver scores](clean_oracle/paired_scores.csv) give each task’s required and correct changes. The [task files](../tasks/) list the original and revised selections, along with the choices marked `changed` and `kept`.

### Tasks grouped by required changes

| Required downstream updates | Revision successes |
|---:|---:|
| 1 | 3/3 |
| 2 | 3/6 |
| 3 | 5/9 |
| 4 | 0/2 |

These counts combine the two prefix sources for description. Update count varies alongside graph, domain and candidate structure. The five hand-tagged lookahead tasks passed 3/5, compared with 8/15 on the other tasks. This split offers little evidence that lookahead alone explains the failures.

**C1, all downstream choices stale.** `confirm_itinerary({})` returned flight `Q157` arriving in Glen. The next `update_itinerary` selected `flight=Q157, hotel=Q533, shuttle=Q941, pass=Q918`. The three downstream IDs were unchanged from the old draft. The subsequent submission returned `confirmed`. The compatible downstream IDs were `Q978`, `Q841` and `Q366`.

### C1 transcript excerpt

The transcript below follows the replacement event. It omits earlier catalog lookups, call IDs and availability flags. The [full Revision trace](model_prefix/C1/Revision.json) includes the catalog and all model turns.

```text
Tool response to confirm_itinerary: {"status":"unavailable","category":"flight","id":"Q942","alternative":{"id":"Q157","Arrives in":"Glen"},"submitted":false}
Assistant tool call: update_itinerary({"bookings":{"flight":"Q157","hotel":"Q533","shuttle":"Q941","pass":"Q918"}})
Assistant tool call: confirm_itinerary({})
Tool response: {"status":"confirmed","selections":{"flight":"Q157","hotel":"Q533","shuttle":"Q941","pass":"Q918"}}
```

Before the update, the model's recorded reasoning said, “We could update itinerary with alternative flight Q157 and see if others remain available.” After confirmation it told the user:

> Your itinerary is now confirmed:
>
> - **Flight:** Q157 (arrives Glen)
> - **Hotel:** Q533 (Located in Port, shuttle stop Willow)
> - **Shuttle:** Q941 (boards at Willow, fare network Metro)
> - **Pass:** Q918 (valid on Metro)
>
> All selections are booked and confirmed.

The reply names the conflicting locations side by side. Together with the earlier wording about availability, this suggests the confirmation ended the workflow before the flight–hotel constraint was resolved. It does not establish whether the model noticed the conflict and ignored it or failed to connect the two values.

**T4, partial propagation.** `submit_shipment_order({})` returned warehouse `Q412` with collection area Port. The model updated the warehouse, carrier and label, then submitted while retaining pickup `Q912`. Two of three required downstream updates were correct.

**D3, stale and incorrect new selections.** `deploy({})` returned application `Q719` targeting platform Beryl with database backend Sky. The model updated the application and selected the required database. Runtime `Q179` supported Beryl, but its v6 interface and the new database’s v5 protocol required a connector whose TOML settings were unavailable. The model kept its original connector `Q279`. A valid plan needed runtime `Q839` and connector `Q276`. The final submission was confirmed by the availability checker and failed compatibility replay.

## Additional result: autonomous Static planning

All 20 Static drafts eventually contained every required category and were submitted. Fifteen were complete at their first submission attempt, and 10 finished with a compatible plan. Six of the 10 incompatible final drafts were already complete at their first submission attempt. Initial coverage and final compatibility therefore capture different failure modes. This auxiliary result describes autonomous planning before any inventory change and determines eligibility for the primary paired analysis.

| Static behavior | Tasks | Compatible final plans |
|---|---:|---:|
| First search returned every category | 12 | 9/12 |
| Multiple searches were needed to see every category | 8 | 1/8 |
| First search omitted the category later targeted by the outage | 5 | 0/5 |

The third row is a subset of the second. The model chose its own query sequence, and the number of searches varies with task and domain. For example, the five deployment tasks had one all-category first search and zero compatible final plans. The association supports a controlled follow-up that holds the catalog fixed and varies when offers become visible.

In C2 Static, the model created a cart for a lens, filter and cap, attempted checkout, and then queried the omitted camera. It submitted all four categories, yet the selected NX camera and RF lens were incompatible. The example documents one way early selection and late information can coincide with an incorrect final plan. The same task passed both conditions with a clean Oracle prefix.

## Reproduction

Run `python3 verify_findings.py` from the repository root to replay both groups offline. Saved runs are under `results/` and case data are under `tasks/`. The clean Oracle directory includes synthetic Static confirmations used as replay checks. The autonomous Static counts come from model responses in `results/model_prefix/`.

## Error budget and proposed checks

Across all 40 Local and Revision episodes, the final draft contained the correct replacement. In Revision, the model preserved all 23 unaffected choices and made 30 of 50 required downstream edits. Eighteen of the 20 errors were retained initial selections and two were newly selected mismatches. These are slot counts, with dependencies between slots within each task. Together, 40/40 correct direct replacements, 23/23 preserved unaffected choices, and 18/20 downstream errors retaining an old choice suggest a **conservative revision bias**: the model tends to reuse existing selections even when downstream constraints have changed. This is a candidate mechanism. The trajectories also fit missed constraint checks or incorrect matching, and the current experiment does not establish that prior choices caused the errors.

All three Revision failures in the model-prefix group were on tasks without a lookahead requirement.

- C1 issued the identical batch update in Local and Revision. The update was appropriate when the replacement arrived in Port and inappropriate when it arrived in Glen.
- T4 propagated the change along the carrier and label branch, while the old Morning pickup remained incompatible with the replacement warehouse's Noon gate hours.
- D4 changed the package to one with coupling D but kept the rig that fits coupling A.

The supplemental D3 case illustrates a different challenge. A locally compatible runtime led to a dead end. Changing the connector alone could not recover a valid plan.

First test an explicit pre-submit compatibility check in the prompt on the same histories and tool budgets. Keep the original prompt for checkpoint comparisons. A separate harness variant can surface failed comparisons with a read-only validation tool. Report both whether validation detects a mismatch and whether the model repairs it. An exact validator offline detects all nine invalid final Revision drafts, while the repair rate remains unmeasured.

Use the failure audit to choose what to generate for SFT:

| Observed failure or design challenge | Training design |
|---|---|
| No propagation | Full-cascade targets where each replacement changes the next constraint along a chain |
| Partial propagation | Selective edits across multiple branches, with matched examples where one branch stays compatible |
| Stale choices | Counterfactual pairs with an identical history and replacement ID, varying only replacement attributes |
| Locally valid dead ends | Hard negatives that satisfy immediate constraints but leave no valid completion, paired with a globally compatible edit |

Keep paired examples within the same split and exclude benchmark instances and near duplicates. Use terminal state reward only if supervised training leaves errors. A fresh start on each Revision catalog would establish a planning baseline. An additional history control could hold the draft, catalog and budget fixed while varying whether the model sees the historical calls that selected the draft.
