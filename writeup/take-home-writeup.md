# Dependency-aware plan revision in Nemotron

## 1. Exploration and hypothesis

In a four-task pilot, the model chose a courier serving Garden, the hotel’s nearest station, instead of Brook, its reception zone. It made this mistake both after a train change and when planning from scratch. This motivated a controlled test of downstream updates after an outage.

**Hypothesis. Given a correct initial plan, Nemotron will submit a compatible plan less often when a replacement requires downstream changes than when a local substitution is sufficient.**

## 2. Task design and coverage

I crossed five dependency graphs (chain, fork, tree, diamond and mixed DAG) with four domains (shopping, travel, deployment and logistics), producing 20 tasks. Chains test changes across successive choices, forks and trees test selective updates, and diamonds test a choice constrained by multiple parents. Nodes are decision categories. Edges constrain compatible values, supported lists or inclusive ranges. Models see business attributes and tools. The graph is evaluator metadata.

I curated graph templates, catalog rows and replacement attributes. A deterministic generator assigns offer IDs, shuffles categories and candidates, and builds the tool catalogs and counterfactuals. An exhaustive solver checks that each catalog has one compatible plan. I varied the outage location, update depth and number of affected choices. Revision requires one to four downstream edits. Five cases include a locally valid candidate that leads to a dead end. Other choices stay valid, so replacing every downstream item is unnecessary.

## 3. Setups and results

- **Static.** The model starts with an empty draft, searches the original catalog, and submits a plan without an outage. All 20 submitted complete drafts and 10 were compatible.
- **Local.** At submission, one selected offer becomes unavailable. Its replacement fits the existing downstream choices.
- **Revision.** The same submission returns a replacement with the same ID and different attributes. At least one downstream choice must change. The two arms share all history up to this tool response and the same remaining offers. Each can finish with one batch update and one submission.

I kept the model's own prefix for the 10 compatible Static drafts. For the other 10, a clean Oracle queried the original catalog and created the correct draft from the same prompt. Each prefix feeds both arms. Nemotron was sampled once per arm at temperature 0. A replay scorer checks the final submitted selections against the unique compatible solution.

| Prefix source | Pairs | Local failures | Revision failures | Success gap | Exact McNemar p |
|---|---:|---:|---:|---:|---:|
| Model-generated | 10 | 0/10 | 3/10 | −30 pp | 0.250 |
| Clean Oracle | 10 | 0/10 | 6/10 | −60 pp | 0.031 |

Success gap is Revision minus Local. The gap favored Local in both groups. The groups cover different tasks, so their difference cannot estimate the effect of prefix source.

## 4. Failure diagnosis

The model selected the correct replacement in all 40 Local and Revision runs. In Revision it made 30/50 required downstream edits and preserved 23/23 unaffected choices. Of the 20 downstream errors, 18 retained an old choice and two introduced a new mismatch. All nine failed drafts were submitted complete.

- **No propagation (4).** In C1, `confirm_itinerary` returned replacement flight `Q157` arriving in Glen. The model changed the flight and kept the Port hotel `Q533`. Moving to a Glen hotel would in turn require a new shuttle and pass. The model kept all three old choices.
- **Missed branch (3).** In T4, warehouse `Q412` required a Noon pickup and service in Port. The model changed the carrier and label but kept Morning pickup `Q912`. The affected branch was directly adjacent to the replacement.
- **Stale and newly incompatible choices (2).** In D3, the model updated the database and selected a new runtime, then retained an incompatible connector. The connector matching the new runtime and database required TOML, which the available settings lacked. Fixing this plan also required choosing another runtime.

The simulator confirmed these drafts because submission checked availability and completeness. The unresolved edges explain why a successful tool response could end the workflow with an incompatible plan. The three failures with model-generated prefixes required no lookahead once parents were fixed. This pattern suggests **conservative revision bias**: the model tends to keep prior choices even after they become incompatible. This is a candidate explanation. The traces cannot distinguish it from missed or incorrect constraint checks. [Per-task audit and Static query analysis](../results/analysis.md)

## 5. Prioritized improvements

1. **Harness first.** Compare the original prompt with a pre-submit self-check instruction on the same histories and budget. Keep the original prompt for checkpoint comparisons. Then test a read-only `validate_draft` tool that surfaces incompatible categories and values. Measure repair rate, extra calls and Local regressions.
2. **SFT for residual errors.** Generate targets that match the errors: full cascades for unpropagated changes, selective edits across branches for missed dependencies, and same-history counterfactuals with different replacement attributes for stale choices. Add hard negatives that fit locally but block a globally valid plan. Store public history, tool schemas, gold edits and final state. [Two example records](../code/training_examples.jsonl) contrast a North replacement that preserves the hotel and shuttle with an East replacement that changes both.
3. **RL if errors persist.** Reward only a complete, compatible committed state verified by the simulator. Set a step cap and give no reward for repeated invalid submissions. Evaluate on held-out graph templates and domains, check for near-duplicate prompts and catalogs, and exclude all benchmark traces from training.

**Limits and next step.** This is a small synthetic suite. A Fresh control on the Revision catalog would help distinguish final-catalog difficulty from effects of the existing draft.

**Reproduction and AI use.** Run `python3 verify_findings.py` from the submission root to replay the saved episodes. I used AI to review the eval design, implement Oracle-prefix generation and sampling, inspect traces, verify metrics, and draft and package the report.
