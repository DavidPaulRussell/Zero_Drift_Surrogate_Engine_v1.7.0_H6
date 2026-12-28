# Experiment 08 · How a question selects a neural circuit

This kit learns a numerical reader for twelve event memories. The teaching data give short controlled-English questions and eight yes-or-no answers for each. The candidate operations and their memory semantics are supplied. Text-to-operation rules are fitted from the answers. Everything runs locally.

## Explore the result

Open **Question-Circuit-Lab.html** in a browser with JavaScript. On Windows you can also launch **Open-Lab.cmd** after extraction. The HTML includes all required data and code.

1. In scene 1, compare **Listed now** and **Ever listed**. Atlas removed the key. The four-bit record is the same, and the question chooses a different value.
2. Switch to **Single words only** with **Ever listed** selected. Neither word is sufficient in the training set. Switch back to **Words + products**.
3. Try **Swap roles** with the order check enabled and disabled. For **Repair case**, compare **First attempt** with **Repaired check**.
4. Choose **New word**. The original vocabulary lacks “previously.” Flip one of the eight teaching answers. A single error must block the lesson. Restore the sample and teach it. Change Atlas to Beacon in the main question.
5. Export the active reader if desired. A refresh clears edits. The export stores the graphs, terms and repaired word-order rule, excluding edited event histories. Selecting a different order check in the display does not change the export. Only the most recent extra lesson is retained.

For custom lessons, use one item and one notebook in a supported order. The eight proposed answers refer to the original scenes in numerical order, independent of edits. A new lesson must leave all 270 training examples selectable. Consistency alone cannot tell whether the intended interpretation is correct.

## Run without a browser

Use Node.js 18 or later and Python 3.10 or later. The programs use built-in modules only. In the extracted Experiment-08 folder run

```text
node ask.js
node ask.js "Does Atlas still list the key?" 1
node ask.js "Did Atlas ever list the key?" 1
node ask.js "Was the key listed again in Atlas?" 8
node check.js
node check-lab.js
python replay.py
```

The first command loads the fitted model from model.json and uses the first scene. The second argument can be a scene number from 1 through 8 or the filename of a JSON array with twelve history strings. The third argument can be an exported model file. For example, after teaching and saving the export into this folder, run

```text
node ask.js "Did Beacon previously list the key?" 1 question-model.json
```

An example scene containing only one changed record follows.

```json
["..L..E","......","......","......","......","......","......","......","......","......","......","......"]
```

The first four records are for the key in Atlas, Beacon, Cedar and Delta. The next four are for the coin, followed by the map. Start each record empty. Each L lists, E erases, and dot idles. A duplicate listing or an ineffective erasure still advances time. A recent start occurred within the last three ticks. Histories are independent and read at their final ticks.

## Evidence and reproducibility

- **design.js** searches for eight teaching scenes using the reachable outputs of **memory.json** and the Experiment 07 evaluator in **compile.js**. **scenes.json** stores the selected histories. Seven scenes separate 120 possible readings. The eighth makes the total yes count even. Any single flip is detectable, but 3,140 of 3,360 two-flip cases select another reading.
- **teacher.js** generates the controlled examples and scores histories independently. **lessons.json** contains 270 teaching records with text and answer strings. **test-questions.json** contains 330 test records and their expected coordinates. The test file is excluded from the lab.
- **reader.js** matches answer strings to operations and fits a sparse set of detectors. **terms.json** stores the learned terms. **network.js** compiles a numerical graph. **model.json** is the inference bundle. The core reader uses word presence. The **order.js** check is an additional procedure fitted on accepted questions, with the determiner “the” ignored. **order.json** shows the initial check, the added example and the repaired check.
- **check.js** rebuilds and tests the model. **results.json** contains the full measurements. The 330 test questions are distinct strings. Of those, 285 have new unordered word sets. The 128 new scenes reuse those same questions, yielding 42,240 answer evaluations. The separate word-order results report counts accepted for valid and reversed sentences in that order. The repair used information from the failures. Its recheck measures recovery on those examples.
- **snapshots.json** contains sixteen test scenes with twelve state codes each. **replay.py** independently executes the two graphs using exact arithmetic for the supplied coefficients. It checks all 2,160 teaching answers and 5,280 held-out answers and reconstructs the saved states. Only the JavaScript suite evaluates the order rule.
- **view.html** and **ui.js** supply the interface. **check-lab.js** runs the embedded program with a simulated document. It does not check visual layout or operating-system integration.

Run `node check.js --build` to regenerate the experiment JSON files from the supplied memory graph. Run `node build.js` to regenerate the standalone page. **SHA256.txt** covers the original files as packaged.

## Scope

This experiment is restricted to the supplied memories, answer meanings and controlled language. The learned terms may accept invalid word orders, misread out-of-scope combinations or abstain on sensible paraphrases. For example, “Did Atlas ever the key list?” still passes. No general English parser, native Q20 storage, LLM-scale benchmark or biological simulation was evaluated.
