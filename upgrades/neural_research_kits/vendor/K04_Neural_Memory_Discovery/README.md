# Experiment 07 · How a network learns to remember

Open **Neural-Memory-Discovery-Lab.html** locally in a browser with JavaScript enabled. Windows users can also open **Open-Lab.cmd** after extracting the whole archive. The lab is self-contained. See **How-a-Network-Learns-to-Remember.pdf** for the equations, diagrams, proof and limits.

## See why hidden state matters

1. Choose **Same answers, different future** and keep all five questions. Compare `L.` and `L..`. Both entries are listed and both starts are recent. They give identical answers today.
2. Append the suggested idle step to both histories. Only the first start is still recent. The circuit had to keep the two histories distinct even before this step.
3. Choose **Erased listing**. Ask **Ever listed**. Then keep only **Listed now** in the learned model and ask again. The circuit reports the missing output as unavailable.

The history editor keeps text so you can change examples or fit another question set. Once a circuit has processed a stream, the reader uses the saved state code alone with the same graph. Changing the compiled graph may change the meaning of a code.

## Reproduce the experiment

Use Node.js 18 or later and Python 3.10 or later. The supplied programs use only built-in modules. In a terminal opened in this folder, run

```text
node demo.js LE 1
node demo.js L 1 2
node check.js
node check-lab.js
python replay.py
```

The first command learns a two-question machine and processes a listing followed by an erasure. It ends in decimal state 2, binary 10. The second command resumes from 2 and lists the item again. The remaining commands exercise the full model suite, simulate the interface with a minimal document implementation and check the exported graphs independently in Python. The interface test does not measure browser rendering.

### Inputs and outputs

The command format is `node demo.js EVENTS [mask] [starting-code]`. Each event advances one tick. L lists, E erases, and a period advances time. Repeating L while present does not start another episode. E only removes a present listing. Each stream starts empty unless supplied a code from the same graph.

The default mask is 15. Add the option values below to select history outputs. For example, 9 asks about current presence, prior presence and a recent start. The last column describes the integer returned by the Python reader. Sum the contributions of the selected true answers to reproduce it.

| Question | Option value | True when | Answer value |
|---|---:|---|---:|
| Listed now | Always on | The entry is present | 1 |
| Ever listed | 1 | At least one episode started | 2 |
| Ever erased | 2 | At least one removal took effect | 4 |
| Relisted | 4 | At least two episodes started | 8 |
| Recent start | 8 | An episode started in the last three ticks, including this one | 16 |

The lab can download the numerical graph for the current question set. With mask 1, copy the exported graph into this folder and run `python replay.py memory-1.json L 2`. The graph, selected questions and code assignment must match the run being resumed. A zero bit in the answer for an omitted question conveys no information.

## Follow the implementation

- **answers.js** labels complete histories. **learn.js** builds and corrects candidate state machines using example answers and continuations.
- **compile.js** converts the state transitions and readouts into arithmetic graphs, shares products and searches for a smaller graph by swapping state codes. **verify.js** checks state distinctions and reachable pairs against separate event rules.
- **check.js** runs all 16 selections, negative tests, all 531,441 histories of length 12 for the joint circuit, and integration with 17 prior actions. **previous-events.js**, **grow.js**, **previous-circuits.json** and **previous-rows.json** supply the earlier models.
- **machines.json**, **graphs.json**, **witnesses.json**, **handoffs.json** and **results.json** hold the learned machines, arithmetic graphs, distinguishing continuations, saved codes with follow-up tests and measured results. **replay.py** evaluates the graphs with integer arithmetic and an independent reference.
- **view.html** and **ui.js** are the lab sources. Use `node build.js` to rebuild the standalone page. Use `node check.js --json` to print the measured results or `node check.js --build` to replace the five generated JSON files listed above. **SHA256.txt** covers the original files as packaged.

## What the result establishes

For one initially absent entry, these five questions require 15 distinct states. The current listing bit and three additional bits suffice. That is a logical state count per entry. It excludes code, graph storage, editing history and runtime overhead. The finite verification covers every valid continuation under these event rules. The graph does not preserve the full story. The experiment supplies structured events and question choices and does not evaluate natural-language understanding or native Q20 storage.
