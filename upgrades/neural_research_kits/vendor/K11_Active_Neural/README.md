# Experiment 12 · How a network chooses its next experiment

The lab builds a recurrent neural circuit from answers to trials chosen by the learner. It starts with the visible calculation from Experiment 10. Experiment 11 supplies synthetic teaching worlds and one frozen comparison graph. Neither the comparison graph nor a state-machine verifier is available to the learner.

## Start here

Extract the whole folder. Open **Active-Neural-Lab.html** in a browser with JavaScript enabled, or use **Open-Lab.cmd** on Windows. The lab works offline. For the derivation, read **How-a-Network-Chooses-Its-Next-Experiment.pdf**.

- **Two indistinguishable rules** runs a four-symbol search. Compare the q2 rows under K. Allow five symbols, then run the separating test.
- **A fourth state** runs the search and audit. Inspect the four response rows that prove three states cannot suffice.
- **A missed effect** shows the failure of the bounded audit. Check the suggested trial MMMMMK. The rule fails and the lab disables graph export. Undo retracts your latest observation.
- **Supply your own answers** accepts observations manually. Reset your own rule before each trial. The lab asks only questions that still have competing answers. A unique result is conditional on the candidate family.

Every M supplies just the Beacon map, every dot supplies an empty board and every K supplies just the Beacon key. The final answer is 1 if Atlas lists a key after the final K. Each symbol supplies a complete fresh input board. Only the hidden memory carries over. The search sees one terminal bit per trial.

## Run the compiled networks

Use Node.js 18+ and Python 3.10+ from a terminal inside this folder. Both use only standard modules.

```sh
node run.js MMKMK
node run.js MM..K twice.json
node run.js 512,512,512,2 thrice.json
node check.js
node check-lab.js
python replay.py
```

The final Atlas bits in the first three runs should be 0, 1 and 1. The evaluator uses only network.js and a graph JSON file. You can substitute a graph exported by the lab. The CLI also accepts decimal boards between 0 and 4095. Bits 0–3 hold keys, 4–7 coins and 8–11 maps, each in Atlas, Beacon, Cedar and Delta order.

### Fit a new rule by observation

Save the following as example.js next to learner.js, expand.js and network.js and run `node example.js`. Replace the callback with a deterministic resettable data source that returns either 0 or 1. This example toggles its state on M and clears it on K.

```js
const L = require('./learner')
const E = require('./expand')
const N = require('./network')
const S = L.space()
function observe(word) {
  let r = 0
  for (const symbol of word.slice(0, -1)) {
    if (symbol === 'M') r = 1 - r
    if (symbol === 'K') r = 0
  }
  return r
}
const study = E.study(S, observe, {policy: 'balance'})
console.log(study.reason, study.queries.length)
if (study.model) {
  const graph = N.compile(require('./base-model.json'), study.model)
  const step = N.bind(graph)
  console.log(step(0, 512))
}
```

For a bounded search, call `L.session(S, observe, {limit: 4, budget: 12})`. The limit is the maximum initial word length. The budget counts initial trials. When more than one behavior survives, `L.witness(S, sessionResult.ids)` returns two disagreeing models and a separating test within the five-symbol pool. The optional audit in E.study can ask longer follow-up questions beyond both initial limits. Use `audit: false` for a strict initial budget.

## What ships

| Files | Purpose |
|---|---|
| learner.js | Enumerate behavior classes, score tests, eliminate inconsistent rules and produce witnesses |
| expand.js | Challenge the provisional result and complete a four-state machine when four distinct signatures exhaust the raised bound |
| network.js, run.js | Compile columns to arithmetic nodes and execute graphs |
| base-model.json, frozen-11.json | Preserved visible circuit and post-learning comparison network |
| oracle.js, worlds.js | Prior teaching simulator and additional test fixtures |
| plain.json, once.json, twice.json, toggle.json, thrice.json | Saved graphs for the five verified worlds |
| results.json | Query transcripts, failures, model tables, state certificates, measurements and benchmarks |
| benchmark.js, check.js | Traverse decision trees and test the compiled circuits |
| replay.py | Independent full enumeration, decision replay and integer evaluation |
| view.html, ui.js, build.js, check-lab.js | Offline page sources, builder and simulated interface tests |

Run `node check.js --build` in a working copy to regenerate the five graph files and results.json. Then run `node build.js` to rebuild the HTML. SHA256.txt covers the original files. The two negative test worlds have no packaged graph. One needs at least five states. The other passes the audit and fails the longer challenge.

## Scope of the result

The search starts with 42,042 behaviors derived from 157,722 labeled controllers. The three input categories, reset semantics, output gate and initial state cap are assumptions. The bounded audit repeats symbols up to four times and appends K. The expansion routine addresses failures whose prefixes and suffixes distinguish four states under a new four-state bound. It is a limited repair procedure. A candidate outside the family may remain indistinguishable or trigger an unresolved contradiction.

The decision-tree benchmark counts one copy of each behavior and excludes auditing, candidate generation, memory use and computation time. Question count measures observations, not training speed. This finite experiment does not establish language competence or unrestricted discovery of new models.
