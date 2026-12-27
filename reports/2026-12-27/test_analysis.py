import copy
import unittest
import analyze


class AnalysisContractTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = analyze.load_rows('selected-attempts.json.gz')
        cls.pair = next(p for p in analyze.pair_rows(cls.rows) if p['B']['outcome'] == p['C']['outcome'] == 'pass' and analyze.complete_tokens(p['B']) and analyze.complete_tokens(p['C']))

    def fresh_pair(self):
        return [copy.deepcopy(self.pair[a]) for a in ('B', 'C')]

    def test_source_mismatch_is_rejected(self):
        rows = self.fresh_pair()
        rows[1]['identity']['execution_source']['repository_revision'] = 'different-source'
        with self.assertRaises(AssertionError):
            analyze.pair_rows(rows)

    def test_challenge_mismatch_is_rejected(self):
        rows = self.fresh_pair()
        rows[1]['identity']['trial_challenge_sha256'] = 'different-challenge'
        with self.assertRaises(AssertionError):
            analyze.pair_rows(rows)

    def test_ineligible_grade_is_excluded(self):
        rows = self.fresh_pair()
        rows[1]['correctness_eligible'] = False
        self.assertEqual(analyze.summarize(rows)['matched_pairs'], 0)

    def test_signed_policy_failure_scores_zero(self):
        rows = self.fresh_pair()
        rows[1]['outcome'] = 'protocol_violation'
        rows[1]['grade']['status'] = 'failed'
        result = analyze.summarize(rows)
        self.assertEqual(result['matched_pairs'], 1)
        self.assertEqual(result['C']['pass_rate'], 0)

    def test_zero_pass_arm_has_undefined_tokens_per_pass_reduction(self):
        rows = self.fresh_pair()
        rows[1]['outcome'] = 'agent_fail'
        rows[1]['grade']['status'] = 'failed'
        result = analyze.summarize(rows)
        self.assertIsNone(result['C']['tokens_per_verified_pass'])
        self.assertIsNone(result['delta']['tokens_per_pass_reduction_percent'])

    def test_budget_mismatch_is_rejected(self):
        rows = self.fresh_pair()
        rows[1]['identity']['budget']['step_limit'] += 1
        with self.assertRaises(AssertionError):
            analyze.pair_rows(rows)

    def test_duplicate_scored_arm_requires_resolution(self):
        rows = self.fresh_pair()
        rows.append(copy.deepcopy(rows[0]))
        with self.assertRaisesRegex(AssertionError, 'multiple scored outcomes'):
            analyze.pair_rows(rows)

    def test_incomplete_usage_does_not_discard_correctness(self):
        rows = self.fresh_pair()
        rows[1]['usage']['token_usage_status'] = 'incomplete'
        result = analyze.summarize(rows)
        self.assertEqual(result['matched_pairs'], 1)
        self.assertEqual(result['token_complete_pairs'], 0)
        self.assertEqual(result['C']['pass_rate'], 1)
        self.assertIsNone(result['C']['mean_total_tokens'])

    def test_failed_work_remains_in_tokens_per_pass(self):
        rows = self.fresh_pair()
        second = self.fresh_pair()
        for row in second:
            row['identity']['trial_id'] += '-fixture'
            row['outcome'] = 'agent_fail'
            row['grade']['status'] = 'failed'
        result = analyze.summarize(rows + second)
        self.assertEqual(result['B']['tokens_per_verified_pass'], 2 * rows[0]['usage']['total_tokens'])

    def test_infrastructure_outcome_is_not_zero_correctness(self):
        rows = self.fresh_pair()
        rows[1]['outcome'] = 'infra_fail'
        rows[1]['grade']['status'] = 'not_scored'
        result = analyze.summarize(rows)
        self.assertEqual(result['records'], 2)
        self.assertEqual(result['matched_pairs'], 0)
        self.assertIsNone(result['B']['pass_rate'])
        self.assertIsNone(result['C']['pass_rate'])

    def test_invalid_complete_token_identity_is_rejected(self):
        rows = self.fresh_pair()
        rows[0]['usage']['total_tokens'] += 1
        self.assertFalse(analyze.complete_tokens(rows[0]))


if __name__ == '__main__':
    unittest.main()
