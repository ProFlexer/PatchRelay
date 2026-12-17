import copy
import unittest
from patchrelay import (Model, audit, candidates, implement, load_scenario,
                        offline, plan_work, transition, NAMES)


class PatchRelayTests(unittest.TestCase):
    def setUp(self):
        self.s = load_scenario()
        self.plan = plan_work(self.s, Model("planner", False))
        self.result = implement(self.s, self.plan, Model("builder", False))

    def test_exact_matching(self):
        self.assertEqual(set(candidates(self.s)), {"D1", "D2", "D3", "D4"})

    def test_slot_capacity_and_deferral(self):
        self.assertEqual([x["deployment"] for x in self.plan["scheduled"]], ["D1", "D2", "D3"])
        self.assertEqual([x["deployment"] for x in self.plan["deferred"]], ["D4"])
        self.assertEqual(audit(self.s, self.plan, self.result), [])

    def test_stale_version_rejected(self):
        faulty = implement(self.s, self.plan, Model("builder", False), True)
        self.assertIn("D1: incorrect source/target version", audit(self.s, self.plan, faulty))

    def test_overlap_rejected(self):
        bad = copy.deepcopy(self.plan)
        bad["scheduled"][1]["offset_minutes"] = 0
        self.assertTrue(any("overlapping" in e for e in audit(self.s, bad, self.result)))

    def test_missing_rollback_rejected(self):
        bad = copy.deepcopy(self.result)
        bad["runbook"][0]["operations"].remove("rollback_if_failed")
        self.assertTrue(audit(self.s, self.plan, bad))

    def test_unauthorized_state_rejected(self):
        bad = copy.deepcopy(self.result)
        bad["predicted_versions"]["D5"] = "9.9.9"
        self.assertIn("Predicted versions differ from approved targets", audit(self.s, self.plan, bad))

    def test_happy_path(self):
        final, trace = offline(verbose=False)
        self.assertEqual(final["status"], "APPROVED_SIMULATION")
        self.assertEqual([e["stage"] for e in trace], ["PLAN", "IMPLEMENTED", "REVIEWED", "FINAL"])

    def test_correction_loop(self):
        final, trace = offline(repair=True, verbose=False)
        self.assertEqual(final["status"], "APPROVED_SIMULATION")
        self.assertEqual(final["revision"], 1)
        self.assertEqual([e["stage"] for e in trace], ["PLAN", "IMPLEMENTED", "REWORK", "IMPLEMENTED", "REVIEWED", "FINAL"])
        self.assertEqual(trace[2]["review"], "REJECTED")

    def test_wrong_role_ignores_start(self):
        self.assertIsNone(transition("builder", "user", "START", Model("builder", False)))


if __name__ == "__main__":
    unittest.main()
