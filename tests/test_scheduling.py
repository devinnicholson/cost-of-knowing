"""Accounting and policy properties independent of the saved Monte Carlo means."""
from pathlib import Path
import importlib.util
import unittest

SOURCE = Path(__file__).resolve().parents[1] / 'project/cost-of-knowing-research-paper/experiments/study.py'
spec = importlib.util.spec_from_file_location('study', SOURCE)
study = importlib.util.module_from_spec(spec)
spec.loader.exec_module(study)


class SchedulingTests(unittest.TestCase):
    def test_paid_test_and_execution_cost(self):
        machine = study.Machine([0, 2], [2, 2])
        machine.test(0)
        machine.execute(0)
        machine.execute(1)
        self.assertEqual(machine.clock, 3)
        self.assertEqual(machine.cost, 4)
        self.assertEqual(machine.tests, 1)

    def test_empirical_priority_satisfies_stop_loss_equation(self):
        for sample in [[0], [2], [0, 0, 0, 2], [.25, .5, 1.75, 4.5], [0, 1000]]:
            root = study.root_from_sample(sample)
            self.assertAlmostEqual(sum(max(root-p, 0) for p in sample)/len(sample), 1)

    def test_translation_of_priority(self):
        sample = [0, .5, 2, 2]
        self.assertAlmostEqual(study.root_from_sample([p+7 for p in sample]),
                               study.root_from_sample(sample)+7)

    def test_all_schedulers_finish_each_job_once(self):
        lengths, caps, groups, order, supplied = study.make_case('mixed', 2, 16, 2242)
        for method in ['raw', 'test_defer', 'completed', 'deferred', 'pooled', 'known_proportions']:
            with self.subTest(method=method):
                machine = study.run(lengths, caps, groups, order, method, k=4, supplied=supplied)
                executions = [event for event in machine.trace if event[1] != 'test']
                self.assertEqual(len(executions), len(lengths))
                self.assertEqual(len({event[0] for event in executions}), len(lengths))
                self.assertAlmostEqual(machine.cost, sum(event[2] for event in executions))
                self.assertGreaterEqual(machine.cost, study.clairvoyant(lengths, caps))

    def test_independent_exhaustive_accounting(self):
        result = study.check()
        self.assertTrue(result['passed'])
        self.assertEqual(result['exhaustive_trace_cases'], 96)


if __name__ == '__main__':
    unittest.main()
