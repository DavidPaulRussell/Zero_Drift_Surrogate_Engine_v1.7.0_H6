# Learning the effect of an event

Experiment 05 in the Unified Mathematical Fabric series. A small learner derives a pair of polynomials from before-and-after snapshots, builds a neural circuit, then applies that circuit as stories unfold.

## Start with the lab

Open **Event-Memory-Lab.html** in a JavaScript-enabled browser. On Windows, **Open-Lab.cmd** opens the same file in the default browser. The lab runs offline. Its six original verbs are learned on opening. The story starts with no active links on each run.

- **Erased listing** — Select 2 to remove the listing. The key finishes inside Atlas. Select 3 to remove the tuck instead. The key still reaches the safe. Look at the condition on step 4.
- **Two moves** — Select 1 and press **Swap with next**. The editor changes both the order and the final physical location.
- **Two items** — A ticket's listing controls the key's movement. Switch the item to follow. An action on one item can affect an answer about another.
- **Unfamiliar verb** — The original model holds “archives.” Scroll to the teaching section and press **Compile and replay**. The new circuit changes both memories. Select **Save this circuit** to export the active verb graph.
- **Try a rule that needs more context** — Two examples with the same local input require different outputs. The local compiler rejects them. **Test a fourth example** runs a separate input-selection test using a supplied formula and two candidate signals. Reset teaching to restore the preset.
- **Five switches** — This final section always uses the original five-event example. Turn event 5 off to restore a listing without moving the key. Turn event 2 off to change the move decision.

## Story conventions

Use one event per line. Each name is in square brackets. A statement may begin with an explicit condition. For example,

```text
Mira lists the [key] in [atlas].
Mira tucks the [key] in [atlas].
If the [key] is listed in [atlas], Mira moves the [key] to [safe].
Mira erases the [key] from [atlas].
```

The other guard form is “If the [key] is in [atlas], …”. A missing link makes its guard false. A story may have 30 nonempty lines, 12 different items, 16 destinations and 6,000 characters. Names start with an ASCII letter, contain letters, numbers, spaces, hyphens or underscores and have at most 31 characters. The text is case-insensitive. The actor and action are single words. The prepositions in, into, to and from delimit the destination. Their meaning is not learned separately. A recognized frame with an unfamiliar verb leaves memory untouched. A syntax error stops that run.

The host supplies names, rows, ordering and condition evaluation. Location bits permit at most one active destination per item. Listing bits may be active at multiple destinations. This experiment uses asserted links. Tentative links and the context classifier of Experiment 04 are outside the execution path.

## Run the checks

Use Node.js 18 or later and Python 3.9 or later. From the extracted Experiment-05 directory, run

```sh
node check.js
node check-lab.js
python replay.py
```

All programs use standard libraries. On Windows with the Python launcher, `py replay.py` is also suitable. The first command derives and tests the cells, enumerates interventions and checks the summary circuit. The second exercises the embedded lab controls, examples, invalid input and JSON export object against a simulated document. It does not test browser layout or the OS download dialog. The third reads the saved graph instructions using exact rational arithmetic and compares them with a separate simulation.

For the full deterministic results run `node check.js --json`. To regenerate the JSON files and sample story, use `node check.js --build` and then `node build.js` to rebuild the offline HTML. These optional commands rewrite the generated files. The SHA256 inventory covers the original package.

## Execute a saved neural cell

```sh
python replay.py circuits.json lists 1 0 1 1
```

The four inputs are the previous location bit, previous listing bit, destination match and enable bit. All are binary. The result is a new location bit and listing bit. This example returns (1, 1). For a verb exported from the lab, replace the filename and verb with the exported pair. The graph runs for one destination at a time. A complete row uses the same circuit with the match bit set for exactly one destination.

## Source and evidence

| Files | Purpose |
| --- | --- |
| Learning-the-Effect-of-an-Event.pdf | Derivations, architecture, experiments and limits |
| events.js | Fit local rules, compile cells, run stories, omit events and propagate differences |
| world.js | Demonstration generator and separate reference using a location plus a set of listings |
| observations.json | Training snapshots for six original and six additional verbs |
| circuits.json | Twelve serialized neural cells including the six taught verbs |
| ending.js and ending.json | Complete five-switch replay table, interpolated polynomials and a hand-factored 28-node graph |
| extra.js | Separate feature-selection example with a supplied repair formula |
| results.json and sample.txt | Reproducible measurements and the five-event story |
| check.js, check-lab.js and replay.py | Verification and independent graph interpreter |
| view.html, ui.js and build.js | Lab layout, behavior and self-contained HTML builder |

## Boundaries of the evidence

Each local layer assumes one shared Boolean function of the old bit and the target indicator. The three demonstrations cover its four binary input combinations. There is no free-text training. New verbs have no usable meaning before teaching. A finite-difference expansion over all 32 switch settings checks a whole story only for its specified final answers and initial state.

The exhaustive intervention test uses one item, two destinations, four verbs and three guard choices. It covers every three-event sequence from that set. The 100 longer synthetic histories use seed 1907 and all twelve learned verbs. In these worlds a counterfactual means skipping one selected event while letting the remaining conditional actions reevaluate their guards. It makes no claim of identifying real-world causes from observational data.

The follow-up feature test measures whether an extra bit should represent any location or any listing. Both signals and the formula were supplied. Its 96 checks vary initial physical state, record subset and target. No autonomous search over new architecture families or native UMF deployment is claimed.
