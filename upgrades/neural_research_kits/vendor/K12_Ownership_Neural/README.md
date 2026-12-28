# Experiment 14 · How a network learns who owns what

The model learns from synthetic controlled English paired with before-and-after ownership observations. The experiment asks whether different sentences implement the same change to memory. It compares every possible prior owner, including the unassigned case. A reply is part of that comparison.

## Open the lab

Extract the folder. Open **Ownership-Neural-Lab.html** in a browser with JavaScript enabled, or launch **Open-Lab.cmd** on Windows. The page includes everything needed for the interactive experiment. Read **How-a-Network-Learns-Who-Owns-What.pdf** for the derivation and the limits.

1. **Compare meanings** starts with two new phrasings of the same transfer. Select **Same words** to compare two sentences with exactly the same words and different sender roles. The highlighted rows are the starting owners who expose the difference.
2. **Follow a story** starts each run with empty records. Try **Wrong sender** or **Possible gift**. Use **Next line** to update one object at a time. Editing the input resets the story. An unsupported line stops the run before that line changes memory.
3. **Teach a rule** offers an editable table of effects. Fit the default claim lesson, then choose **Claim** in the story view. Eve keeps the green coin after Finn tries to claim it. Each lesson replaces the prior extra lesson. Restoring the base model clears it. Export before closing if you want to keep the fitted graph.
4. **Results** shows measurements for the original shipped model, independent of interactive lessons.

## Reproduce the model

The command line requires Node.js 18+ and Python 3.10+ with built-in libraries only. Open a terminal in the extracted Experiment-14 folder.

```sh
node run.js
node run.js "Eve possesses a green coin." "Finn is now given the green coin by Eve." "Who currently holds the green coin?"
node run.js --model claim.json "Eve claims the green coin." "Finn claims the green coin." "Who owns the green coin?"
node check.js
node check-lab.js
python replay.py
```

The three command-line stories answer Ben, Finn and Eve respectively. You can also supply the browser export after `--model`. The runner uses only runtime.js and the graph file. An unsupported sentence stops execution with an error and a nonzero exit code. Every new invocation starts from empty memory.

To regenerate the outputs in a separate working copy, run `node check.js --build` and then `node build.js`. This replaces model.json, claim.json, induction.json, stories.json, results.json and the offline page. SHA256.txt covers the delivered files.

## Execute a saved network from JavaScript

```js
const model = require('./model.json')
const run = require('./runtime').bind(model)
let memory = run.reset()
for (const text of ['Alice possesses a red key.', 'Alice now hands Ben the red key.', 'Who currently holds the red key?']) {
  const result = run.step(memory, text)
  memory = result.memory
  if (result.answer !== undefined) console.log(run.owner(result.answer))
}
```

The memory is nine owner codes, mathematically equivalent to a matrix with nine one-hot columns. Code 0 means unassigned. Codes 1 through 6 index Alice, Ben, Clara, Diego, Eve and Finn. The object labels are the combinations of red, blue and green with key, coin and book. Each object is unique. A change to one column never updates a different object.

## Fit a new meaning

```js
const c = require('./curriculum')
const extra = require('./lessons').lesson(c.schema, 'Alice claims the red key.', [1, 1, 2])
const fitted = require('./fit').learn(c.schema, c.lessons().concat(extra))
const e = require('./runtime').bind(fitted.model)
const sentence = e.analyze('Eve claims the green coin.')
console.log(e.operator(sentence))
```

Here the three inputs are an unassigned object, an object already held by Alice and an object held by another person. Within a one-person lesson, 0 means unassigned, 1 denotes that person and 2 keeps the old owner. For two-person lessons, 1 and 2 denote the people in mention order and 3 keeps the prior owner. A consistent set of examples is a convention supplied by the teacher. The tool cannot verify whether that convention matches your intended English usage.

## Source map

| File | Role |
|---|---|
| curriculum.js | Synthetic lessons, three phrase sets, story generator inputs and evaluation rules |
| fit.js | Group observed transitions, learn token alternatives and phrase composition, compile arithmetic graphs |
| runtime.js | Inventory-based slot binding, graph execution, operation selection, one-record writes and replies |
| lessons.js | Convert user-edited cases into extra observations |
| model.json, claim.json | Base and extended numerical networks |
| induction.json | Observed maps, word substitutions and the evidence behind generated paths |
| results.json, stories.json | Detailed measurements by phrase and model variant, plus 128 stories |
| check.js, replay.py | Fit and test in JavaScript, independently evaluate the graph with integer arithmetic in Python |
| view.html, ui.js, build.js, check-lab.js | Page source, controls, standalone builder and simulated interface tests |

## Reading the evidence

The 121 teaching examples cover 36 normalized patterns. Each new form is tested with all permitted person bindings, nine objects and seven prior conditions. The 18-phrase development set influenced the revision. The separate 12-phrase stress panel produced three supported forms and nine abstentions. The draft handled more phrases but also accepted all 11 problematic inputs chosen during debugging. The supplied networks are finite and can still make mistakes. The simulation exercises interface logic without validating live browser layout or the Windows launcher.

A controlled role vocabulary, an object inventory, one owner per item, and the local memory representation are supplied. The program learns sentence-to-operation mappings and supports restricted recombination. It does not acquire general English or infer the difference between physical possession, legal ownership, possibility and denial. The claim lesson is an experimental rule. No real-world ownership follows from an output.
