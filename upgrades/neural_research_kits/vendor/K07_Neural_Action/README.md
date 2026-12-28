# Experiment 09 · How a neural circuit learns an action

This experiment asks which record should change. The learner receives twelve controlled sentences with binary before-and-after records. It fits two outputs for each of six verbs, chooses between two grammatical direction rules and builds a shared arithmetic graph. A separate question reader can enable or suppress the proposed write. Both affected records use the same pre-action snapshot.

## Try the interactive experiment

Extract the kit first. Open **Neural-Action-Lab.html** in a browser with JavaScript, or use **Open-Lab.cmd** on Windows. All fitting and simulation run locally. The lab embeds its data.

1. Atlas once listed and then erased a key. The initial question about the past opens the gate for “Atlas copied Beacon.” The first preview replaces the coin with the key and map. The new listing of the key counts as a second episode.
2. Switch to **Listed now**. Atlas lacks the key, so the same action is blocked. Applying a valid step advances time even if the condition is false. An invalid input blocks the entire step.
3. Select **Always**, then **Change voice**. “Beacon was copied by Atlas” has the same result. **Reverse the roles** changes the result. **Apply one step** commits the preview. The next preview is a new computation. **Undo** returns to a saved state.
4. Compare the two training sets in panel 05. All board values match. Only the second sentence changes. One set admits two models. The reworded set identifies a single model within the allowed family.
5. In panel 06, select **Swap example** and **Fit and preview**. The four outputs specify what should happen to one item across the two notebooks. The lab converts those choices to two demonstrations. Try a different four-row table and a new verb. Each extra lesson replaces the previous extra verb. The export contains the active action graph. It excludes the story, reader, memory and teaching data. Reloading clears local edits.

The notebook names are Atlas, Beacon, Cedar and Delta. The bits are ordered key, coin and map. The action parser accepts a name, verb and name, or a name followed by “was”, verb, “by” and another name. Both names must be different. The grammar and names are provided. The fitted graph recovers each verb’s local effect and whether the second form reverses the roles.

## Run directly

Use Node.js 18 or later and Python 3.10 or later. The commands use built-in modules and run in this Experiment-09 folder.

```text
node demo.js
node demo.js "Atlas copied Beacon." "Does Atlas still list the key?"
node demo.js "Beacon was copied by Atlas." "Did Atlas ever list the key?"
node check.js
node check-lab.js
python replay.py
```

The command format is `node demo.js "instruction" "condition" [graph.json]`. Each invocation begins with the lab’s initial story. Omit both arguments for the default demonstration. After adding the swap lesson and saving learned-actions.json in this folder, try

```text
node demo.js "Atlas swapped Beacon." "Did Atlas ever list the key?" learned-actions.json
```

## Inspect or change the model

- **actions.js** contains the parser, consistency search, finite differences, graph compiler and runtime. It has no verb-specific effects. For each bit of an output, the ordered four values determine a unique polynomial in 1, x, y and xy. The graph expands each multiplication using a sum, a difference and two squares.
- **teacher.js** generates demonstrations and implements the independent set-operation reference. **examples.json** and **unlinked.json** differ in one instruction. **action-model.json** holds the fitted base graph. **demo.js** uses that graph directly without the teaching module.
- **world.js** connects the action to the reader and recurrent memory in **previous.json**. The modules **compile.js**, **reader.js**, **network.js** and **order.js** come from Experiments 07 and 08. A change from absent to present produces L, the reverse produces E, and no change produces one idle tick. The copy action affects current presence, leaving independent event histories at each address.
- **questions.json** contains the 330 controlled questions and expected selections from Experiment 08. **check.js** uses a full-history reference and **results.json** records the measurements. **replay-data.json** contains eight stories with 512 steps for **replay.py**. The Python run independently executes the three numerical graphs. The separate word-order guard is exercised in JavaScript.
- **view.html**, **ui.js** and **build.js** produce the self-contained lab. **check-lab.js** runs it in a simulated document. Browser appearance and the Windows launcher need a separate manual check.

Run `node check.js --build` to regenerate the example files, fitted action graph, results and replay data. Run `node build.js` to rebuild the standalone lab. **SHA256.txt** covers the originally packaged files.

## Reading the evidence

The four-notebook test checks all 4,096 starting boards under 144 instructions, including the demonstration strings. The subsets for new strings and new verb forms overlap. The separate Elm and Fjord test uses two supplied addresses and five items. All six operations act independently on each item. Testing all 256 two-bit transformations means fitting 256 separate seventh verbs, one at a time.

The numbers describe this bounded experiment. They do not measure performance on arbitrary natural language, cross-item dependencies or physical model storage. The assumed grammar, shared direction rule and independence of items are part of the design. No native Q20 implementation or general-purpose language model is claimed.
