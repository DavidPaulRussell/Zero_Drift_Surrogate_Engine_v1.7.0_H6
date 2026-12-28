# Experiment 13 · How a network discovers its own variables

Start with **Neural-Variable-Lab.html** in a browser with JavaScript enabled. The page is self-contained. On Windows you can also use **Open-Lab.cmd** after extracting the folder. The eight-page paper explains the construction. The graph files execute without fitting or querying any teacher.

## A two-minute experiment

1. Start in **Two signals together**. The selected board is 132, a Cedar key (4) plus a Delta coin (128). Apply it twice. The state changes from empty to pending to ready.
2. Load 32, which lists just a Beacon coin. Apply it. The output is 48 because Atlas gains a coin (16). Memory returns to empty.
3. Select **Compare AND and XOR** to replay the same sequence under a different learned equation. Exactly one signal must be present to arm the new network. With both present, the output stays at 32.
4. Select **Expose a missed input**. Compare 8, 8, 2, 32 with 8, 8, 0, 32. Board 2 erases the earned permission. It falls into a five-bit pattern deliberately absent from the initial sample.
5. Open the evidence panels to see the isolated bit changes and the expanded indicator polynomials.

Each symbol supplies a complete new input. Only memory persists. Input bits 0 through 3 are keys, 4 through 7 coins and 8 through 11 maps. Within each group the order is Atlas, Beacon, Cedar, Delta. The graph outputs all twelve visible bits and a two-bit memory code. Valid states are 0, 1 and 2.

## Run exported graphs

Use Node.js 18 or later in this extracted folder. No dependencies need installation.

```sh
node run.js 132,132,32 pair.json
node run.js 132,132,32 xor.json
node run.js 8,8,2,32 rare.json
node run.js 8,8,0,32 rare.json
node run.js 512,512,0,0,2 original.json
```

The last output boards are 48, 32, 32, 48 and 3. Supply a graph from the lab in place of a packaged one. The runtime accepts only whole input boards from 0 through 4095. For integration, use the following JavaScript.

```js
const graph = require('./pair.json')
const step = require('./runtime').bind(graph)
let q = graph.initial
for (const board of [132, 132, 32]) {
  const result = step(q, board)
  q = result.state
  console.log(result.board, q)
}
```

## Fit from a resettable source

The callback receives an array of 12-bit snapshots and must return one 12-bit final output. Each call starts from reset. A graph is admitted only after the complete board sweep, agreement with the supplied reset graph, and a supported single corrected channel. The teaching-world import below supplies a runnable example. The learner does not import it.

```js
const I = require('./induce')
const C = require('./compiler')
const G = require('./graph')
const base = require('./base-model.json')
const prior = require('./controller-12.json')
const pool = require('./designs.json')[4]
const observe = require('./worlds').make('pair')
const f = I.learn(pool, observe, {resetGraph: G.bind(base)})
console.log(f.status, f.support, f.trials)
if (f.status === 'complete') {
  const {net, alignment} = C.attach(base, f, prior)
  console.log(net.nodes.length, alignment)
}
```

Use `audit: false` only to inspect the provisional result. The compiler rejects provisional graphs. The replayable arithmetic instruction stream uses input, linear and square operations. The graph includes a list of indicator node positions for inspection. Runtime execution needs no lookup table of raw board answers.

## Independent checks

```sh
node check.js
node check-lab.js
python replay.py
```

The last command uses Python 3.10+ and only the standard library. It recomputes all six world equations separately, executes the graphs with integer arithmetic, verifies each indicator partition and checks 73,728 state and board transitions. It also compares the original task to the Experiment 12 graph across all 12,288 combinations. The simulated interface test exercises controls and exports. It does not render a browser.

To regenerate the outputs in a working copy, use `node check.js --build` followed by `node build.js`. This replaces the six fitted graphs, memory-block.json, results.json and the offline lab. SHA256.txt covers the delivered files.

| Source | Purpose |
|---|---|
| induce.js | Choose distinguishing histories, identify successor states and output changes, isolate raw inputs and discover classes |
| discover.js, designs.json | Earlier experiment’s covering design, projections and finite differences |
| graph.js, base-model.json | Original 39-node visible circuit and evaluator |
| controller-12.json, frozen-12.json | Prior transition table and complete graph for comparison |
| compiler.js, memory-block.json | Reusable controller, feature arithmetic and output wiring |
| runtime.js, run.js | Graph evaluator and command line |
| oracle.js, worlds.js | Resettable synthetic observation sources |
| original.json, moved.json, pair.json, xor.json | Four graphs using the same recurrent block |
| clear.json, rare.json | Two graphs requiring a fourth class |
| check.js, replay.py, results.json | Verification programs, measured counts, state evidence, witnesses and intermediate fits |
| view.html, ui.js, build.js, check-lab.js | Offline lab sources, builder and simulated tests |

## Boundaries

The procedure assumes deterministic resets and a three-state ceiling. It looks for repeated-board histories that certify three distinct states. The first proof of a fourth state blocks compilation. If it cannot expose three, this implementation also withholds the graph. Bounded observations alone cannot exclude states hidden by longer untested histories. The 47-board seed covers all four-position patterns. That coverage alone does not guarantee recovery of an arbitrary function. The full sweep can feed mismatches back to the learner. Results after repair report checked agreement.

Numbers of relevant bits refer to the state and correction interface. Other inputs can still affect ordinary visible outputs. The 24 permutations are rotations and reflections of the wire positions in the paired world. These binary experiments do not establish unrestricted variable discovery or language understanding.
