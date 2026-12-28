# Experiment 11 · When a network needs a new memory

Two histories can leave the same twelve saved records and still demand different answers to the same question. This experiment learns which histories must remain distinct, compiles the differences into a recurrent network and checks the result in a small deterministic teaching world.

## Run it locally

Extract the whole folder. Open **Neural-Memory-Growth-Lab.html** in a browser with JavaScript enabled, or use **Open-Lab.cmd** on Windows. The page includes all the data and training code. No installation or network connection is needed. Read **When-a-Network-Needs-a-New-Memory.pdf** for the derivation.

Start with the two-sighting world and compare `M...` with `MM..`. Both old records agree. Apply the same K to both. Only the second history permits Atlas to copy the Beacon key. Apply K again and the permission has been spent. Try the delayed difference example to see why an intermediate state is needed even when the next predictions match.

Each symbol supplies a **fresh complete board**. Only the memory carries over. For instance, a second K starts with the Atlas key absent again. The disappearance on the second K is a consequence of that input.

## Run the exported network

Use a terminal in this folder with Node.js 18 or later. No packages are required.

```sh
node demo.js M...K
node demo.js MM..K
node demo.js MM..KK
node demo.js 512,512,0,0,2 model.json
```

The last boards in these four runs should be 2, 3, 2 and 3 respectively. To test a standalone export from the page, place it in the folder and run `node demo.js MM..K standalone-twice.json`. This command uses a saved network without training. The shared export requires the interface described below.

| Symbol | Board | Entries present |
|---|---:|---|
| . | 0 | None |
| A | 1 | Atlas key |
| K | 2 | Beacon key |
| B | 3 | Both Atlas and Beacon keys |
| D | 8 | Delta key |
| C | 32 | Beacon coin |
| M | 512 | Beacon map |

The command line also accepts a comma-separated list of integers from 0 to 4095. Bits 0–3 hold keys, 4–7 hold coins and 8–11 hold maps. Within each group the order is Atlas, Beacon, Cedar and Delta, starting at the least significant bit.

## How to integrate the model

The standalone graph in model.json uses state codes 0, 1 and 2. Reset to 0 and supply the returned state to the next call. State 3 is invalid.

```js
const step = require('./recurrent').bind(require('./model.json'))
let state = 0
for (const board of [512, 512, 0, 0, 2]) {
  const next = step(state, board)
  state = next.state
  console.log(next.board, state)
}
```

The shared graph in shared.json uses the preceding Beacon map from Experiment 07 and one extra retained bit. With no record manager available, the following example simply carries both bits.

```js
const step = require('./share').bind(require('./shared.json'))
let side = 0
for (const board of [512, 512, 0, 0, 2]) {
  const next = step(side, board)
  side = next.side
  console.log(next.board, next.state)
}
```

With the original record manager, construct the input as `(retainedBit << 1) | (priorCodes[9] & 1)` before each step. Start with retainedBit equal to zero and the old codes at reset. After evaluation, retain `next.side >> 1` and advance all twelve records once from **next.board**. See commit and run in check.js. The one-bit saving assumes those old records already exist.

## Reproduce the tests

The independent reader needs Python 3.10 or later with only the standard library.

```sh
node check.js
node check-lab.js
python replay.py
```

The first command trains and checks all five worlds. The second simulates interface events and compares exported models, without rendering a browser. Python checks both stored graphs against separate equations and replays 128 JavaScript snapshots of 64 steps each. For the main world the expected counts are 12,288 standalone transitions, 16,384 shared combinations and 8,192 continuation steps.

To regenerate the outputs in a working copy, run `node check.js --build` to replace model.json, shared.json, training.json, results.json and checkpoints.json. Run `node build.js` to recreate the HTML page. SHA256.txt lists the original files and their checksums.

## Where to read the source

| Files | Role |
|---|---|
| previous.json, compile.js | Earlier record memory and its evaluator |
| base-model.json, designs.json, discover.js, graph.js | Original visible network, probe boards and local equation machinery |
| oracle.js, grow.js | Generate visible examples and distinguish histories by their future responses |
| recurrent.js, share.js | Compile the state equations, reuse arithmetic and find a saved output bit |
| verify.js | Explore reachable pairs of model and reference states and return failing histories |
| check.js, replay.py, check-lab.js | Check fitting, graph execution, continuation and interface behavior |
| view.html, ui.js, build.js | Source for the standalone lab |

The learner receives final visible boards after resettable trials. Exhaustive checking uses a separate finite reference. This is where the three-sighting example obtains a missing counterexample. The search is bounded to eight states and four current inputs per local output in each state. Agreement is established for these specified worlds. An unknown environment can still contain an untested distinction.
