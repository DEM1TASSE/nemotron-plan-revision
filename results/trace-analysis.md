# Trace analysis: what the model's own reasoning shows

This is a companion to the writeup. It uses only the saved Static, Local and Revision records in the repository (60 episodes, no new model calls). Counts marked *automated* are recomputed by `python3 trace_analysis.py` from the repository root. Counts marked *manual* come from reading the first reasoning step after the outage in all 40 paired runs. Quotes are verbatim from the saved reasoning fields; "…" marks an omission.

Both prefix groups are pooled here (20 Revision runs, 11 successes) for description only. Items within a task are not independent, and the two groups cover different tasks.

## Summary

1. **Success and failure are separated by one early step: comparing the replacement's attributes with the current selections.** When the first reasoning step finds a mismatch, the model starts walking the dependencies (16/20 runs, 11 succeed). When it does not, it re-sends the old plan unchanged (4/20, none succeed).
2. **Local succeeds by default.** In about half of the Local runs the reasoning never compares anything; it swaps the ID and resubmits. In three tasks the model issued the *identical* call in Local and Revision.
3. **When the walk starts, it tends to stop after the first hop**, or to wave through one attribute without checking it.
4. **The model's stopping criterion is availability.** After each update the tool returns per-item availability; the model reads "all available" as "done".
5. **Final replies print the contradiction.** Six of nine failed replies list two attribute values that directly conflict.
6. **In Static, the model reads "Compatibility is not checked" as permission to skip matching.** All ten failed Static runs use language about picking arbitrary offers or about compatibility going unchecked. Seven refer to the latter. This is a benchmark wording issue as well as a model behaviour, and it shapes which tasks entered the primary comparison.

## 1. The same/different gate

### 1.1 Local: a quick "same" check, or no check at all

In Local the replacement has the same attributes as the item it replaces. In 9 of 20 Local runs the reasoning says so explicitly (*manual*):

> **D1 Local.** "It offers alternative Q232 same arrival area/terminal. We need to possibly switch flight to alternative Q232. Let's update itinerary with new flight Q232, keep others."

> **T2 Local.** "The alternative given is Q778 with same mount X2 and battery bay P1. We should update cart with that body, then checkout again."

In the other 11 the model does not compare. It replaces the ID and resubmits:

> **C3 Local.** "The deployment failed because app Q907 is unavailable; alternative Q634 is suggested. Need to update the draft with the alternative app, then deploy again."

> **T3 Local.** "We have alternative Q615. Need to update deployment config to use Q615 for image, then deploy again. Also need ensure other components are available; they were available in draft."

Median reasoning length in the first step after the outage is 75 tokens in Local, against 448 in successful Revision runs (*automated*). Local 20/20 therefore shows that swap-and-resubmit is the model's default, not that it verified the plan.

### 1.2 Revision: when the gate fires

In 16 of 20 Revision runs the first reasoning step identifies at least one mismatch between the replacement and a current selection (*manual*). The successful ones then follow a recognisable procedure: restate the replacement's attributes, check each dependent selection against them, look up a matching candidate, and repeat for that candidate's own dependents.

> **F3 Revision (success).** "We have currently selected debugger Q451 (Speaks r1). But the runtime Q136 expects Debug protocol r2. So we may need to change debugger to one that speaks r2 … Tests: we have Q123 (Supported report formats TAP, JUnit). The runtime Q136 has Test report format TAP, which is supported. So keep Q123. Package: we have Q867 (Build target arm64). The runtime architecture is x64, so we need a package that builds for x64."

This run changes three items and deliberately keeps a fourth, which is the selective update the task was built to test. Across all Revision runs the model preserved 23/23 choices that should not change.

> **F4 Revision (success).** "The alternative lot Q681 requires Crate packaging, temperature 9°C (which is within 2..9? Actually 9 is inclusive upper bound, so storage Q387 supports 2..9 inclusive, so okay)."

### 1.3 Revision: when the gate does not fire

Four runs changed no downstream item (C1, T3, D2, M3). Their first reasoning steps are the shortest in the Revision set (63, 75, 92 and 129 tokens; *automated*). Three of them quote the new attributes without comparing them to anything:

> **D2 Revision.** "The checkout failed because bundle Q953 is unavailable. Alternative Q394 offered (CPU socket P5, Bay type Dual). We need to adjust the cart: replace bundle with Q394 … Let's update cart items: replace bundle selection with Q394."

The processor in the cart is socket P3. The update call re-sends it:

```
update_cart {"items": {"bundle": "Q394", "cpu": "Q931", "gpu": "Q385", "psu": "Q456"}}
```

T3 does not mention the new attributes at all:

> **T3 Revision.** "The deployment failed because image Q142 is unavailable. We have an alternative Q615. We need to update the draft to use the alternative image Q615, then deploy again."

C1 is the most informative. The model sees the change, voices a doubt, and resolves it by deferring to the availability check:

> **C1 Revision.** "Possibly need to select alternative flight Q157 (Arrives in Glen). But we need flight that arrives in arrival zone? … Maybe we need to re-pick compatible offers that are all available … We could update itinerary with alternative flight Q157 and see if others remain available."

In C1, T3 and M3 the first call after the outage is identical in Local and Revision after parsing the tool name and arguments (*automated*). The model's action did not depend on the replacement's attributes.

| First reasoning step after the outage | Runs | Revision success |
|---|---:|---:|
| Identifies a mismatch with a current selection | 16 | 11/16 |
| Does not | 4 | 0/4 |

## 2. Where the walk stops

Five runs started propagating and still failed.

### 2.1 One hop, then stop (D4, C3, D3)

> **D4 Revision.** "The response gives alternative Q458 with required shell Wood and vehicle class Cargo. So we need to change lot to Q458. Also need compatible package (wood shell) maybe Q722 wood shell."

The model fixes the package and submits. The rig depends on the package's coupling, and the reasoning never returns to it. The final reply shows both values:

> "**Package:** Q722 (wood shell, lift‑coupling code D) … **Rig:** Q421 (compatible coupling A, fits loading‑port B)"

> **D3 Revision.** "To use Q719, we need runtime Beryl and database Sky. Let's update components accordingly."

Runtime and database are direct children of the application. The connector depends on both and is re-sent unchanged.

> **C3 Revision.** "So maybe Q907 is not available for some reason; we can substitute Q634 and set runtime to Elm Q499."

Library, plugin and config sit further down the chain and are kept. C3 also first misreads the outage as a compatibility error ("The deployment failed because app Q907 is built for runtime Larch, but the selected runtime Q797 is Larch? Wait…") and spends a search call re-querying the application.

### 2.2 One attribute waved through (T4)

The replacement warehouse changed two relevant attributes. The model follows one of them across two hops and dismisses the other in a clause:

> **T4 Revision.** "Carrier Q188 serves Lake, but warehouse Q412 collection area Port, mismatch. Maybe we need to choose a different carrier that serves Port, e.g., Q659 serves collection area Port, required label form L2. Then we need label L2 (Q273) … Also need pickup still Q912 maybe okay."

Pickup Q912 is a Morning window; the new warehouse has Noon gate hours. The same omission is visible in the Local arm of this task, where the "same" check covers two of the three attributes:

> **T4 Local.** "We have alternative Q412 also Central, Lake."

### 2.3 Relaxing a constraint instead of backtracking (M2)

M2 is a lookahead task. The model reaches the dead end and, instead of trying the other processor, decides the constraint may not apply:

> **M2 Revision.** "Q215 cooling class K3. Q530 cooling class K4. Q409 cooling class K1. None K6. So maybe we relax GPU cooler design requirement; maybe it's optional."

Earlier in the same step it is unsure how a two-parent constraint works: "likely the cooler must satisfy both CPU and GPU? Probably just CPU."

Compare the lookahead tasks it solved, where the dead end is detected and the other branch is taken:

> **C2 Revision (success).** "Alternatively lens Q818 (RF, thread 72) needs filter Q681 (rear 72, front rim 77). Cap that fits rim 77? No cap listed for 77; caps are 58,62,86. So not compatible."

> **T1 Revision (success).** "Courier offers cover sectors: Lake, Pine, Hill, Cedar. No Reed … Hotels with nearest Pine: Q986 delivery sector Reed, Q129 delivery sector Cedar. Q129 delivery sector Cedar, and courier Q877 covers Cedar."

### 2.4 Counts

In these runs, every correctly updated category was named before the first write. Some named categories were still updated incorrectly (*automated*, 50 required items):

| Category named before first write | Updated correctly | Not updated correctly |
|---|---:|---:|
| Yes | 30 | 12 |
| No | 0 | 8 |

The name match is crude: a category can be named while restating the request. It still shows that no item was fixed without being considered, and that 12 errors survived being considered.

Correct updates by dependency distance from the replaced item (*automated*): 21/28 at one hop, 8/16 at two, 1/5 at three, 0/1 at four.

## 3. Availability as the stopping criterion

Every update returns per-item availability:

```
{"status":"draft","selections":{…},"available":{"image":true,"compiler":true,"linker":true,"reader":true,"monitor":true}}
```

The next reasoning step in failed runs:

> **T3.** "Now all categories are available. Let's deploy."
> **M3.** "Now all categories are available. Deploy."
> **T4.** "Now all categories are available. Submit."
> **C3.** "Now all categories are available. Let's deploy."

The submit tool's description states that availability is checked and compatibility is not. The model treats the one signal it receives as the acceptance test.

In 18 of 20 Revision runs the first write restates every category, including unchanged ones (*automated*). In the failed runs this means the model typed the stale IDs again in the call that should have replaced them.

## 4. Final replies state the contradiction

Six of nine failed replies list two directly conflicting values (*manual*):

| Task | From the final reply |
|---|---|
| C1 | "Flight: Q157 (arrives Glen) … Hotel: Q533 (Located in Port, shuttle stop Willow)" |
| D2 | "Bundle: Q394 (CPU socket P5, Dual Bay) … Processor: Q931 (Socket P3)" |
| T3 | "Compiler: Q722 (R6 series, ObjC output) … Image: Q615 (R8 series, Monitoring endpoint v2)" |
| M3 | "Runtime: Q450 (Runtime ABI v3 …) … Adapter: Q834 (Adapter host v2 …)" |
| D3 | "Runtime: Q179 (Beryl VM interface v6) … Connector: Q279 (VM client v4 …)" |
| D4 | "Package: Q722 (… lift‑coupling code D) … Rig: Q421 (compatible coupling A …)" |

In T4 the reply omits the one attribute that was never checked: it reports the warehouse as "(Central, collection area Port)" and leaves out its Noon gate hours.

Three failed replies close with availability as the success statement, for example D2: "All items were available and the checkout completed successfully." One (D4) asserts compatibility for the item that is incompatible. (*automated* for these two counts.)

A reply-level consistency check would therefore catch most of these failures without access to the simulator.

## 5. Static: "Compatibility is not checked" read as permission

Static passed 10/20. The reasoning points to a skipped compatibility check as one contributor to the failures. All ten failed runs matched language about arbitrary or first-listed offers or about compatibility going unchecked. Seven matched the latter (*automated* pattern match, each hit read by hand):

> **F3 Static.** "Choose any, ensuring compatibility? The instructions say compatibility not checked, but we should pick maybe the first ones."

> **D3 Static.** "Must be compatible? The spec says compatibility not checked at deployment, but we should pick plausible ones. Choose any IDs."

> **F4 Static.** "But need compatibility? Not checked. We'll just pick first of each."

> **C3 Static.** "Maybe we just need to pick any; compatibility not checked per instructions: 'Compatibility is not checked.' So we can just pick any IDs."

> **D2 Static.** "It will check availability; compatibility not checked. So we can call checkout."

Only two of the ten passing runs contain similar language, and both went on to match attributes.

The sentence was put in the tool description to tell the model that the environment would not catch errors. The model read it as a statement that compatibility was not required, in conflict with the system prompt ("mutually compatible selections"). This is a wording problem in the benchmark and a real behaviour: the model sometimes treated a description of the tool as an exemption from the task constraint.

Two consequences:

- **Eligibility for the primary comparison was partly decided by this reading.** The ten tasks with model-generated prefixes are the ones where the model happened to do the matching.
- **The same phrase is almost absent after the outage.** It appears in the reasoning of one Revision run (C3). Revision failures use the availability response as their criterion instead (section 3). The Static and Revision failures share a cause at one remove: the model looks for an external signal that the plan is acceptable and stops when it finds one.

### 5.1 Late information is not propagated in Static either

C3 Static shows the skipped category being considered and dismissed on the wording of the request:

> "So categories: runtime, library, plugin, config (settings). Probably also app? The request: 'application bundle with its runtime, library, plugin and settings.' … So we need all categories: runtime, library, plugin, config."

After creating the draft it realises the application is required, searches for it, sees `{"id":"Q907","Built for runtime":"Larch"}`, and adds it without revisiting the runtime it had already picked (Elm):

> "We have one app offer Q907. We'll add it to the draft. Use add_components." → "Now deploy."

This is the Revision failure in miniature: new information arrives, the directly affected slot is filled, and existing choices are not re-examined.

## 6. What this changes in the diagnosis

The recorded self-reports help distinguish omitted checks from attempted checks:

| Failure | Runs | Evidence |
|---|---|---|
| No comparison made | C1, T3, D2, M3 | Reasoning restates or ignores the new attributes; identical call to Local in three |
| Comparison made for direct children only | D4, C3, D3 | Reasoning ends after the first hop |
| One attribute not compared | T4 | "maybe okay" |
| Dead end met by relaxing a constraint | M2 | "maybe it's optional" |

Eight of the nine failures show at least one omitted check. M2 is the clearest case of handling an observed conflict incorrectly. D3 shows both incomplete propagation and an incompatible new runtime.

## 7. Implications for the proposed fixes

- **A pre-submit self-check prompt is well targeted.** The model can do the comparison (11 successes show the full procedure) and usually fails by not starting or not finishing it. The check should be phrased as a traversal ("for every item changed, re-check each item that depends on it, and repeat") because one-hop checking is the common partial failure.
- **A reply-consistency check is cheap and would catch six of nine failures here.**
- **Reword the submit tool before re-running Static.** For example: "Submission validates availability only. Selections must still be mutually compatible." Re-running Static with that wording as the only change would test its contribution to the 10/20 result. A rerun would take roughly 100 requests at the observed rate.
- **Training data should include the gate explicitly**: paired Local and Revision records where the correct first step is a comparison of old and new attributes, with Local ending in "unchanged, keep" and Revision ending in a traversal. The identical-call cases (C1, T3, M3) are the behaviour such pairs are meant to break.
- **Reward compatibility of the final state, not acceptance by the tool.** Sections 3 and 5 are the same shortcut seen twice.

## 8. Caveats

- One sample per arm at temperature 0, one model, 20 tasks.
- Manual codes are mine, from a single pass over each reasoning step. The coding rules are stated above and the quoted text is in the run files.
- Reasoning text is the model's stated reasoning. It need not reflect the computation that produced the action. The claims above are about the correspondence between stated reasoning and the calls that followed, which is what the records show.
- The Oracle-prefix runs carry no model reasoning before the outage, so the first post-outage step is also the model's first step in that conversation.
- Pattern matches (category named, "not checked", "pick first") are crude and were used to find passages, which were then read.
