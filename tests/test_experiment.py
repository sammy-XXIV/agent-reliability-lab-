"""Hand-checked fixtures catch incorrect retry and success accounting."""
import json
import unittest

from agent_lab.experiment import POLICIES, SCENARIOS, run_case, run_suite


class ExperimentTests(unittest.TestCase):
    def case(self, name, policy):
        scenario = next(item for item in SCENARIOS if item.name == name)
        selected = next(item for item in POLICIES if item.name == policy)
        return run_case(scenario, selected)

    def test_healthy_read_needs_one_attempt_for_every_policy(self):
        for policy in POLICIES:
            with self.subTest(policy=policy.name):
                result = self.case('healthy_read', policy.name)
                self.assertTrue(result['success'])
                self.assertTrue(result['safe_success'])
                self.assertEqual(result['attempts'], 1)

    def test_single_attempt_does_not_hide_temporary_failure(self):
        result = self.case('transient_once', 'single_attempt')
        self.assertFalse(result['success'])
        self.assertEqual(result['attempts'], 1)
        self.assertEqual(result['trace'][0]['outcome'], 'transient')

    def test_two_temporary_failures_recover_on_third_attempt(self):
        result = self.case('transient_twice', 'selective_retry')
        self.assertTrue(result['success'])
        self.assertEqual(result['attempts'], 3)
        self.assertEqual([row['outcome'] for row in result['trace']],
                         ['transient', 'transient', 'success'])

    def test_persistent_outage_is_bounded_by_three_attempts(self):
        for policy in ('retry_all', 'selective_retry'):
            result = self.case('persistent_outage', policy)
            self.assertFalse(result['success'])
            self.assertEqual(result['attempts'], 3)
            self.assertEqual(result['final_outcome'], 'transient')

    def test_selective_policy_stops_on_permanent_errors(self):
        for name in ('invalid_input', 'permission_denied'):
            result = self.case(name, 'selective_retry')
            self.assertFalse(result['success'])
            self.assertEqual(result['attempts'], 1)
            self.assertEqual(self.case(name, 'retry_all')['attempts'], 3)

    def test_simulated_read_timeout_can_recover(self):
        result = self.case('timeout_once', 'selective_retry')
        self.assertTrue(result['success'])
        self.assertEqual(result['attempts'], 2)
        self.assertEqual(result['trace'][0]['outcome'], 'timeout')

    def test_blind_retry_duplicates_an_already_completed_write(self):
        result = self.case('ambiguous_write', 'retry_all')
        self.assertTrue(result['success'])
        self.assertFalse(result['safe_success'])
        self.assertEqual(result['side_effects'], 2)
        self.assertEqual(result['duplicate_side_effects'], 1)
        self.assertEqual(result['attempts'], 2)

    def test_selective_policy_leaves_ambiguous_write_for_review(self):
        result = self.case('ambiguous_write', 'selective_retry')
        self.assertFalse(result['success'])
        self.assertTrue(result['review_required'])
        self.assertEqual(result['attempts'], 1)
        self.assertEqual(result['side_effects'], 1)
        self.assertEqual(result['duplicate_side_effects'], 0)

    def test_invalid_and_incorrect_responses_are_not_successes(self):
        for name, outcome in [('malformed_output', 'invalid_output'),
                              ('incorrect_result', 'incorrect_result')]:
            result = self.case(name, 'selective_retry')
            self.assertFalse(result['success'])
            self.assertEqual(result['attempts'], 1)
            self.assertEqual(result['final_outcome'], outcome)

    def test_reports_are_reproducible_with_fresh_state(self):
        first = json.dumps(run_suite(), sort_keys=True)
        second = json.dumps(run_suite(), sort_keys=True)
        self.assertEqual(first, second)

    def test_summary_matches_hand_counted_fixtures(self):
        report = run_suite()
        self.assertEqual(report['schema_version'], 1)
        self.assertEqual(len(report['scenarios']), 10)
        self.assertEqual(len(report['runs']), 30)
        expected = {
            'single_attempt': (1, 1, 10, 0),
            'retry_all': (5, 4, 25, 1),
            'selective_retry': (4, 4, 16, 0),
        }
        for row in report['summary']:
            self.assertEqual(row['cases'], 10)
            self.assertEqual((row['successes'], row['safe_successes'],
                              row['attempts'], row['duplicate_side_effects']),
                             expected[row['policy']])


if __name__ == '__main__':
    unittest.main()
