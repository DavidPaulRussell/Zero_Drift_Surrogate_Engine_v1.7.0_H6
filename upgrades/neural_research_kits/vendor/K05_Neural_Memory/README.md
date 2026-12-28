# Executable neural memory · experiment 01

The starting question is whether an ability can be represented as a program that survives a change in the story. Read the paper for the derivation, memory bound and limitations. The implementation uses no hosted model, remote API, user data or downloaded dependencies.

## Run the lab

Open Neural-Memory-Lab.html in a modern web browser with JavaScript enabled. On Windows, Open-Lab.cmd opens the same local file. The entire model trains on opening and stays in the tab. There is no background service or persistent session. Use the model JSON export to retain the actual trained factors.

1. Start with the pouch. The answer two links from the key is crate.
2. Move the pouch to the safe. The new answer is safe.
3. Start with the box. Move the pouch again. The answer remains crate.
4. Edit any sentence, the start or the link count. Run the network. Expand the state trace to see the links change. Save the unsigned packet for a second implementation to read.
5. Try rank one, train with another seed, change the memory enumeration size or rerun the longer-story benchmark.

Use one statement per line, with a single-word name on either side of one of six phrases. Names are case insensitive. Each begins with an English letter, followed by up to 19 letters, digits, hyphens or underscores. Self-links are rejected. A name can have one direct container. A later assignment replaces an earlier one. The relation is an abstract directed map, so cycles are permitted. A query reads exactly the requested number of links. A missing edge gives unknown. Stories are limited to 64 statements, 6,000 characters, eight names including the query and eight reads. The default grammar and link traversal are supplied. The predicate-specific updates are learned.

## Reproduce the evidence

Run the following from this extracted folder. Each check uses only the standard library of its indicated runtime.

```text
node reproduce.js
node test_ui.js
python verify.py
```

- Node.js 18 or later runs the training, rank ablation, 1,200 test cases, state partitions, mutation checks and packet comparisons. The second command tests the embedded script with a minimal DOM stand-in. It does not test browser layout or OS download behavior.
- Python 3.10 or later verifies all 12 saved unsigned U bodies using Fraction arithmetic, a separate dictionary specification and the expected trace. It also rejects four malformed bodies. To replay an exported file, run `python verify.py story.u`. The answer is the final vector, in name encounter order as shown in the lab. A raw U body has no name dictionary.
- The scripts read local files without modifying them. The tests are designed for this package and do not authenticate arbitrary data. The HTML file can be used by itself. It has the same computational core as network.js.

## What is in this package

| File | Role |
|---|---|
| Executable-Neural-Memory.pdf | Eight-page explanation, equations, theorem, observations, caveats and sources |
| Neural-Memory-Lab.html | Self-contained, readable source, trainer, compiler, trace viewer and tests |
| Open-Lab.cmd | Windows convenience launcher |
| network.js | Model, training set generator, optimizer, reference specification, checks, U compiler and execution, partition enumeration |
| reproduce.js | Regenerates and compares results, including 30 single-coefficient changes |
| test_ui.js | Exercises the lab logic without a browser |
| verify.py | Independent reader for the generated unit-integer subset of U bodies |
| results.json | Seed 47 model and curve, 10 training runs, controls, test totals and example |
| packets.json | Ten generated fixtures, one worked example, one 64-statement boundary case and all expected output vectors |
| story.u | Unsigned worked example, five slots in order key, pouch, crate, box, safe |
| sources.txt | Provenance and SHA-256 of the locally inspected code archives |
| SHA256.txt | Byte integrity inventory of the package contents, excluding itself |

## Test design

Training enumerates the 36 directed three-slot statements and every ordered pair of statements. There are 3,996 final one-link questions, each supervised with a three-component target. The training routine specializes backpropagation to the one- or two-step case. A blank initial matrix makes the first write a single possible insertion per cell. No hidden-state labels are used. Ground truth comes from the hand-written task specification. The seed generator uses a 32-bit linear congruential recurrence. Randomness is for repeatable experiments only.

The raw decoder picks the first maximum above 0.5 or reports unknown. The candidate rounds the product of the learned factors to its nearest integer, requires a maximum change of 0.00001 and checks 1,152 local cases. The validation code may veto a result. It never supplies a replacement answer. The reference rule also labels the test distribution, so this is a controlled compositional test and not an independent natural-language corpus.

The 1,200 tests use seed 2026, four to eight slots and two to seven reads. Each has 3 to 24 random events. Every other example also adds a randomly ordered chain with a known final answer and one distractor. The synthetic benchmark works on slot numbers. The interface tests cover the separate text parser. The test generator reuses familiar relations but goes beyond the learned history lengths and query depths. The rank-one comparison is deliberately restrictive. No advantage over a symbolic solver, transformer or commercial model is claimed.

The packet compiler emits raw U text. It does not produce a native signed model, invoke a PNRG1 host, or implement the RFC's checkpoint, identity, freshness or deployment requirements. The trained network is a bounded research example. It is not a reproduction of a specific LLM or a biological brain.
