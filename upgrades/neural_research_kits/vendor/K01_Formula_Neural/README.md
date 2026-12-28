# Neural models from formulas · Experiment 02

Open Formula-Neural-Lab.html locally in a modern browser. The lab is completely self-contained. On Windows, Open-Lab.cmd opens this file with the default HTML application. Read Neural-Models-from-Formulas.pdf for the derivation, sources, worked examples and limitations.

## Three ways to use it

1. Enter a polynomial. The default is 2*x*y + x*y*z - 3*z + 1. For x=2, y=3, z=4 the output is 25. The model uses four square neurons because it reuses xy. Delete x*y*z and rebuild. The result becomes 1 with two square neurons.
2. Supply a complete truth table of three binary inputs. Click a target to recompile an exact multilinear polynomial and click an input to trace the calculation. This is interpolation of eight specified outputs. No evidence for open-domain generalization follows from it.
3. Inspect the network trained on synthetic memory edits and read questions. Test an outdated retraction, a valid retraction, a cycle or an unknown. The adder demonstrates how the same compiler works for an unrelated task. The story network is isolated from edits to the separate truth table.

The equation field accepts distinct x, y, z factors per product, signed integers and +, - and * operations. Integer inputs must be between -32 and 32. Each factor and each term coefficient is bounded in magnitude by 16. The combined coefficient on each product must meet the same bound. Parentheses, repeated-variable powers, floating point, division and arbitrary code are outside the editor grammar. The parser treats the equation as data. The graph implements nonlinear terms with paired square activations and linear recombination. These are small, exact integer-domain examples.

## Reproduce

With Node.js 18 or later, run these commands in the extracted folder. No packages are needed.

```text
node check.js
node check-lab.js
node check.js --json
```

The first command trains the models and runs reference comparisons, long stories, input checks and a deliberate controller mutation. The second exercises the interactive script in a simulated document. It does not test OS file downloads or visual browser layout. The last command prints the structured evidence in results.json.

- network.js contains the parser, polynomial expansion, compiler, graph evaluators, training generators, gate search, memory runner and test suite.
- check.js contains end-to-end checks. The written labels and reference results use the same synthetic task specification. Long histories use seed 2631.
- check-lab.js provides a minimal test harness for the lab logic.
- results.json captures the emitted example, learned coefficients, graph wiring and measured results.
- SHA256.txt inventories the extracted files other than itself.

## Use a saved graph

The equation panel saves a JSON object with formula, terms and net. The complete truth-table panel saves desired and net. The following example assumes the equation graph was exported to the extracted folder. Load only your own trusted files. Treat these exports as experiment data without signatures or authentication.

```js
const {runFormula, fromFormula} = require("./network.js");
const saved = require("./formula-network.json");
console.log(runFormula(saved, [2,3,4]));
console.log(runFormula(fromFormula("x*y + y*z"), [2,3,4]));
```

Slot zero is 1. The input slots follow in displayed order. Each pair contains left and right source slots. The pair appends ((left + right)^2 - (left - right)^2)/4 to the work vector. Each output row is a list of [slot, weight] entries. Each polynomial term is [mask, coefficient] where the low bit selects the first variable. The bit count is the term degree.

## Interpretation

The model generator has a bounded hypothesis space. The lab receives the phrase vocabulary, available variables, host loop, classification of query types and synthetic labels. It discovers the individual update terms and chooses the stop rule from finite candidates. The current implementation does not parse unrestricted language, run an existing LLM, execute through a native UMF host or infer new variable definitions. No speed, security or storage qualification is claimed.
