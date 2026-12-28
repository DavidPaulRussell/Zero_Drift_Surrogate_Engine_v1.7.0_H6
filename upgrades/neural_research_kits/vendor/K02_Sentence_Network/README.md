# When words change neural connections

Experiment 03 in the Unified Mathematical Fabric series. A sentence selects a mathematical operation. The operation changes the working memory that the next sentence will read.

## Run the lab

Extract the archive. Open **Sentence-Network-Lab.html** in a JavaScript-enabled browser. On Windows, **Open-Lab.cmd** opens the same file in your default browser. All examples and code are included. The lab works offline.

Choose **Correction** and set the question to **Direct container**. Click the four numbered steps in order.

| Step | Asserted location of the key | Possible location | Why |
| --- | --- | --- | --- |
| 1 | pouch | none | The story places the key in the pouch. |
| 2 | pouch | safe | A possibility leaves the assertion intact. |
| 3 | safe | none | A new assertion replaces the old location and clears alternatives. |
| 4 | safe | none | Withdrawing the obsolete pouch link changes nothing. |

Try **New word** with the inventory turned off. Show that a sheltering A contains B by choosing **B is inside A**. Compare the seven expressions before and after teaching. The model export saves the learned vocabulary and assignments. Reloading the page rebuilds the original model and clears your examples.

The input expects two distinct bracketed names and the word “is” on each line. Use up to 40 lines and 16 names. Expand **Which words can I use?** to inspect the vocabulary. The reader follows asserted links only. It reports a cycle if a chain returns to a visited name.

## How the model works

The supplied components are the sentence frame, marked names, a split into modifier and relation, two directions, three effects, and the reader. The learner compares six candidate operations and an identity operation against three before-and-after examples per training expression. From 25 expressions it infers 16 relation templates and six modifiers plus the empty prefix. Matching uses exact tokens. No pretrained model is required.

The direction and effect vectors select an operation. Each multiplication uses a pair of square activations and a linear combination. The computation generates the change to a single item's row of asserted and possible links. The change has rank at most one. The complete memory can have higher rank, and this implementation copies and validates both arrays. The paper gives the equations on pages 2 and 3.

## Reproduce the measurements

With Node.js 18 or later, open a terminal in the extracted Experiment-03 folder and run these commands. No packages are needed.

```sh
node check.js
node check-lab.js
node check.js --json
```

- **fabric.js** contains the training examples, learner, runtime and reference operations. The HTML has its own embedded copy. Edits to the standalone source affect the command-line tests only.
- **check.js** verifies routing, row updates, generated stories, ambiguity handling, teaching and deliberately difficult examples. **results.json** records the full deterministic output of the final command.
- **check-lab.js** exercises the HTML's event handlers using a simulated document. It does not test visual rendering or file downloads.
- **SHA256.txt** covers the other files as packaged.

Expect 87 of 87 held-out expressions correct, including 24 reversed possibilities. The transition test compares 360 updates. The story test uses 300 generated histories with 4,910 intermediate states and 600 questions.

The challenge cases expose a limitation. All 12 unfamiliar phrasings are held back, but all 12 abstract uses of “in” create incorrect physical links. The optional list excludes those pairs by construction and admits only 9 of 12 valid physical pairs. This exercise measures composition inside a controlled language. The learner has no knowledge of what the names refer to, and the story's assertions have no independent verification.
