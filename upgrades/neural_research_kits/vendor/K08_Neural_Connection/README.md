# Experiment 10 · How a network learns a connection

The goal is to learn a recurrent graph from controlled changes to a twelve-bit world. The program receives names and observes a next board when it supplies a starting board. No list of affected entries, copy verbs, source roles or gate labels goes into the fit.

## Explore the lab

Extract the kit and open **Neural-Connection-Lab.html** in a JavaScript-enabled browser. On Windows, **Open-Lab.cmd** opens the same page. All simulations run locally. The HTML includes the observation simulator, fitter and runtime. It uses precomputed coverage designs, which the test suite can regenerate.

1. Start with the default map rule. Press **Apply step** twice. Atlas receives the key on the first step. Cedar receives the coin and map on the second. Reset, change the Delta map bit to one and try again.
2. Inspect Atlas.key and Beacon.map. Load boards A and B from the evidence panel. The only input difference is the map. Check the predicted key. Select Reorder to move the same named facts to other positions.
3. Open “Map or decoy coin?” and load the split test. Switch between the first two teaching worlds. The connection into the Atlas key changes. The third world flips the key using the map instead of copying the Beacon key.
4. Choose **Show the failure**. On board 2 the learned network fails to add a coin. Choose **Allow five inputs** and inspect the new edges. The wider search was a deliberate intervention after the failure.
5. Each board edit, reset or loaded example starts a fresh history. Changing the fitted graph keeps the current state. Applying a step commits all updates simultaneously. Undo restores the previous state codes. A query reads the current and proposed states without advancing time. Exports contain the active update graph only.

The prior question reader accepts controlled wording such as “Does Atlas still list the key?” and “Did Cedar ever list the coin?” It is limited to its existing vocabulary and word-order rules.

## Run and verify

Use Node.js 18 or later and Python 3.10 or later in this Experiment-10 folder. The programs require only built-in modules.

```text
node demo.js
node demo.js 2 010001000100 model.json
node demo.js 1 010000000000 expanded.json
node check.js
node check-lab.js
python replay.py
```

The demo takes the number of steps, a twelve-digit board and a JSON graph file. It uses the exported circuit without loading the teaching world. A lab export can replace the graph filename. If you select the four-input model for the hidden exception, that exported graph retains its known error.

Within a board string the first four positions indicate the key in Atlas, Beacon, Cedar and Delta. The next four use the same notebook order for the coin. The final four describe the map. The first digit is the least significant bit in the numerical board ID, so 010000000000 is board 2. The default board contains all three Beacon entries.

## Implementation map

- **scenes.js** defines the resettable synthetic worlds, field names and eight-example decoy comparison. **discover.js** receives an observation callback. It constructs a covering set, isolates necessary inputs through single-bit comparisons, fills local truth tables and takes binary finite differences. Optional gated-copy rewrites require an exact local match.
- **graph.js** compiles the polynomials, shares repeated expressions and executes named inputs and outputs. **model.json** is the 39-node standard graph. **expanded.json** is the 115-node graph for the five-input exception. The graphs use input, linear and square operations.
- **trace.json** records the 75 standard observations, all 20 input witnesses, comparisons and output polynomials. **designs.json** stores the initial 47 and 85 starting boards before extra probes. **results.json** contains all measured counts. **snapshots.json** records twelve autonomous stories for independent verification.
- **integrate.js** applies a learned step, compares conditional copies with the earlier action network and commits listing, removal and idle events. **compile.js**, **reader.js**, **network.js**, **order.js**, **world.js**, **actions.js**, **action-model.json**, **previous.json** and **questions.json** supply the earlier memory, reader, action graph and questions.
- **check.js** regenerates both designs, refits the models, validates individual witnesses, checks every starting board, repeats layout permutations and tests 128 stories. **replay.py** independently evaluates the two main exports on 4,096 boards each and checks the stored evidence and autonomous replay. The separate language order check and action comparison run in JavaScript.
- **view.html**, **ui.js** and **build.js** produce the offline lab. **check-lab.js** tests the embedded page in a simulated document. It covers eight settings, all 20 standard witnesses, stepping, undo, reordering, the failure example, recovery and graph export. It does not inspect visual browser layout or launch Windows applications.

Run `node check.js --build` to regenerate the six JSON result files from the supplied code and earlier models. Then run `node build.js` to rebuild the self-contained page. **SHA256.txt** covers the packaged files before any local modifications.

## Interpretation

The local input bound counts the old output itself if it matters. The standard graph has twelve self-connections and eight other directed connections. The design considers possible boards without seeing their answers. Only queried boards count as training observations. After fitting, the checker enumerates all 4,096 boards, including training boards. Row and column permutations exercise supplied identities. They do not constitute new independent training tasks.

The learning guarantee assumes a deterministic resettable simulator, simultaneous output updates and a correct bound on the number of dependencies per output. The hidden exception was chosen to evade the smaller probe set. A wider search recovers this specific rule. The experiment does not establish unrestricted language understanding, causal inference from uncontrolled text or native Q20 storage.
