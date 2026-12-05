"""Offline benchmark for query-limited reasoning over hidden Boolean rules.

A world is a conjunction of zero or more literals, such as ``x0 and not x2``.
Each strategy may ask the oracle for the label of a feature vector. The
verifier is deterministic and has access to the world's rule only to score
the strategy; strategies receive labels only through their query history.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from random import Random
from typing import Iterable, Sequence

N_FEATURES = 3
INPUTS = tuple(product((False, True), repeat=N_FEATURES))


@dataclass(frozen=True)
class Rule:
    """-1 means unused, 0 means the feature must be false, 1 means true."""

    literals: tuple[int, ...]

    def label(self, features: Sequence[bool]) -> bool:
        return all(
            literal == -1 or bool(literal) == bool(value)
            for literal, value in zip(self.literals, features)
        )


RULES = tuple(
    Rule(literals)
    for literals in product((-1, 0, 1), repeat=N_FEATURES)
    if literals != (-1,) * N_FEATURES
)


def consistent_rules(history: Sequence[tuple[int, bool]]) -> tuple[Rule, ...]:
    """Return every hypothesis that matches every observed oracle answer."""
    return tuple(
        rule for rule in RULES
        if all(rule.label(INPUTS[index]) == answer for index, answer in history)
    )


class Strategy:
    name = "strategy"

    def choose(self, history: Sequence[tuple[int, bool]]) -> int:
        raise NotImplementedError


class Lexicographic(Strategy):
    name = "lexicographic"

    def choose(self, history: Sequence[tuple[int, bool]]) -> int:
        used = {index for index, _ in history}
        return next(index for index in range(len(INPUTS)) if index not in used)


class RandomUnseen(Strategy):
    name = "random"

    def __init__(self, seed: int) -> None:
        self.rng = Random(seed)

    def choose(self, history: Sequence[tuple[int, bool]]) -> int:
        unused = [i for i in range(len(INPUTS)) if i not in {x for x, _ in history}]
        return self.rng.choice(unused)


class MaximumDisagreement(Strategy):
    """Ask the input whose labels split the remaining hypotheses most evenly."""

    name = "max_disagreement"

    def choose(self, history: Sequence[tuple[int, bool]]) -> int:
        used = {index for index, _ in history}
        candidates = consistent_rules(history)
        best_index, best_balance = -1, -1
        for index in range(len(INPUTS)):
            if index in used:
                continue
            yes = sum(rule.label(INPUTS[index]) for rule in candidates)
            balance = min(yes, len(candidates) - yes)
            if balance > best_balance:
                best_index, best_balance = index, balance
        return best_index


@dataclass(frozen=True)
class Trial:
    rule: Rule
    queries: int
    solved: bool
    candidates_left: int


def run_trial(rule: Rule, strategy: Strategy, budget: int) -> Trial:
    history: list[tuple[int, bool]] = []
    for _ in range(min(budget, len(INPUTS))):
        index = strategy.choose(history)
        if index in {seen for seen, _ in history}:
            raise ValueError(f"{strategy.name} repeated query {index}")
        history.append((index, rule.label(INPUTS[index])))
    candidates = consistent_rules(history)
    return Trial(rule, len(history), len(candidates) == 1 and candidates[0] == rule, len(candidates))


def evaluate(budget: int, seeds: Iterable[int] = range(20)) -> dict[str, float]:
    """Fraction of (world, seed) trials uniquely identified within a budget."""
    results: dict[str, list[bool]] = {"lexicographic": [], "random": [], "max_disagreement": []}
    for seed in seeds:
        for rule in RULES:
            for strategy in (Lexicographic(), RandomUnseen(seed), MaximumDisagreement()):
                results[strategy.name].append(run_trial(rule, strategy, budget).solved)
    return {name: sum(values) / len(values) for name, values in results.items()}


def main() -> None:
    print("Hidden-rule benchmark (26 worlds, 20 fixed random seeds)")
    print("budget  lexicographic  random  max_disagreement")
    for budget in range(len(INPUTS) + 1):
        scores = evaluate(budget)
        print(
            f"{budget:>6}  {scores['lexicographic']:>13.1%}"
            f"  {scores['random']:>5.1%}  {scores['max_disagreement']:>16.1%}"
        )


if __name__ == "__main__":
    main()
