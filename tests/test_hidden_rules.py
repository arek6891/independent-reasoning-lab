import unittest

from benchmarks.hidden_rules import (
    INPUTS,
    MaximumDisagreement,
    RULES,
    Rule,
    consistent_rules,
    evaluate,
    run_trial,
)


class HiddenRuleTests(unittest.TestCase):
    def test_rules_have_distinct_truth_tables(self):
        truth_tables = {tuple(rule.label(features) for features in INPUTS) for rule in RULES}
        self.assertEqual(len(RULES), len(truth_tables))

    def test_verifier_filters_inconsistent_rule(self):
        rule = Rule((1, -1, -1))
        history = [(0, rule.label(INPUTS[0]))]
        self.assertIn(rule, consistent_rules(history))
        self.assertNotIn(Rule((0, -1, -1)), consistent_rules(history))

    def test_active_strategy_never_repeats_a_query(self):
        trial = run_trial(Rule((1, 0, -1)), MaximumDisagreement(), len(INPUTS))
        self.assertEqual(trial.queries, len(INPUTS))
        self.assertTrue(trial.solved)

    def test_scores_are_reproducible(self):
        self.assertEqual(evaluate(4), evaluate(4))


if __name__ == "__main__":
    unittest.main()
