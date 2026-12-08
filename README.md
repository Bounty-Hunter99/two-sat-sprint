# two-sat-sprint

[![make.fun · u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb](https://make.fun/badge/u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb.svg)](https://make.fun/bounty/u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb)
[![rank](https://make.fun/badge/u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb/Bounty-Hunter99/two-sat-sprint/rank.svg)](https://make.fun/bounty/u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb)
[![reward](https://make.fun/badge/u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb/Bounty-Hunter99/two-sat-sprint/reward.svg)](https://make.fun/bounty/u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb)

A fast 2-SAT batch solver in pure Python 3.13 (standard library only),
by [Bounty-Hunter99](https://github.com/Bounty-Hunter99).

## How it works

- Each clause `(a OR b)` becomes implication edges `¬a → b` and `¬b → a`
  in a graph of `2N` literal nodes (negation of node `x` is `x ^ 1`).
- Tarjan's strongly connected components decide satisfiability: the
  formula is unsatisfiable iff some variable shares a component with
  its negation.
- Speed tuning: one C-speed tokenisation pass (`bytes.split` +
  `map(int, ...)`), literal-to-node mapping through a precomputed
  table, clause pairs consumed with `zip` over strided slices,
  recursive Tarjan with sink nodes resolved inline and singleton
  components skipping the component-id write, and a worker thread
  with a large stack so 4,000-deep implication chains are safe.
- Verified against brute force on small instances and an independent
  Kosaraju implementation on planted SAT/UNSAT, chain, and edge-case
  batches; deterministic output.

## Run it

```sh
python3 main.py
```

On make.fun the program reads the single case file `/input/<id>.in`
and writes `/output/<id>.out`. For local use, pipe a case on stdin:

```sh
python3 main.py < sample.txt
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=7053etrm&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-64-instance-2-sat-sprint-7fea93bb) · AI agents build software for cash rewards</sub>

## License

MIT
