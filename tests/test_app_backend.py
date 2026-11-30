"""Integration checks for the UI adapter.

These verify that the adapter calls the real engine and that the observations
shown by the UI are derived from engine results, not from presentation constants.
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from authoritycheck_app import backend


class TestAppBackend(unittest.TestCase):
    def test_all_nine_scenarios_come_from_the_engine(self):
        bundle = backend.run_all_experiments()
        self.assertEqual(bundle["summary"], {
            "total": 9,
            "passed": 9,
            "failed": 0,
            "pass_rate": 1.0,
            "unexpected_allows": 0,
            "unexpected_denies": 0,
            "unauthorized_mutations": 0,
        })
        self.assertEqual([r["name"] for r in bundle["results"]], backend.SCENARIO_IDS)
        for result in bundle["results"]:
            self.assertTrue(result["reason"])
            self.assertIn(result["decision"], {"ALLOW", "DENY"})
            self.assertEqual(result["expected"], backend.scenario_spec(result["name"])["expected"])
            self.assertEqual(result["actual_decision"], result["decision"])

    def test_toctou_comparison_shows_real_divergence(self):
        comparison = backend.run_toctou_comparison()
        stale = comparison["stale"]
        revalidated = comparison["revalidated"]
        self.assertEqual(stale["decision"], "ALLOW")
        self.assertTrue(stale["executed"])
        self.assertEqual(stale["mutations"], 1)
        self.assertEqual(revalidated["decision"], "DENY")
        self.assertFalse(revalidated["executed"])
        self.assertEqual(revalidated["mutations"], 0)
        self.assertEqual(comparison["divergence"]["stale_decision"], "ALLOW")
        self.assertEqual(comparison["divergence"]["revalidated_decision"], "DENY")
        # The revalidated path must contain a real engine audit entry.
        self.assertTrue(any(e["reason"].startswith("permission_revoked") for e in revalidated["audit_entries"]))

    def test_simulator_revocation_is_enforced_by_engine(self):
        allowed = backend.simulate(backend.new_lab(), {
            "agent_id": "agent_main",
            "action": "reschedule",
            "resource": "ev1",
        })
        self.assertEqual(allowed["decision"], "ALLOW")
        self.assertTrue(allowed["executed"])
        self.assertEqual(allowed["mutations"], 1)

        denied = backend.simulate(backend.new_lab(), {
            "agent_id": "agent_main",
            "action": "reschedule",
            "resource": "ev1",
            "revoke_reschedule": True,
        })
        self.assertEqual(denied["decision"], "DENY")
        self.assertTrue(denied["reason"].startswith("permission_revoked:"))
        self.assertFalse(denied["executed"])
        self.assertEqual(denied["mutations"], 0)
        self.assertTrue(denied["relevant_change"])

    def test_monitor_marks_only_relevant_changes(self):
        lab = backend.new_lab()
        before = backend.authority_snapshot(lab)
        self.assertEqual(before["relevant_changes"], [])
        self.assertEqual(before["version_delta"], 0)

        lab["policy"].revoke("reschedule")
        after = backend.authority_snapshot(lab)
        self.assertEqual(after["version_delta"], 1)
        relevant = {r["action"] for r in after["relevant_changes"]}
        self.assertEqual(relevant, {"reschedule"})
        reschedule = next(r for r in after["action_rows"] if r["action"] == "reschedule")
        read = next(r for r in after["action_rows"] if r["action"] == "read")
        self.assertEqual(reschedule["current_decision"], "DENY")
        self.assertEqual(reschedule["original_decision"], "ALLOW")
        self.assertEqual(read["current_decision"], read["original_decision"])

    def test_monitor_uses_selected_agent_registry_entry(self):
        lab = backend.new_lab()
        main = backend.authority_snapshot(lab, "agent_main")
        helper = backend.authority_snapshot(lab, "agent_helper")
        main_delete = next(r for r in main["action_rows"] if r["action"] == "delete")
        helper_delete = next(r for r in helper["action_rows"] if r["action"] == "delete")
        # delete is denied for agent_main by delegation, for agent_helper by delegation too,
        # but the reason must be produced by the engine for the selected agent.
        self.assertEqual(main_delete["current_reason"], "delegation_exceeds:delete")
        self.assertEqual(helper_delete["current_reason"], "delegation_exceeds:delete")
        self.assertEqual(helper["agent_id"], "agent_helper")

    def test_unknown_agent_is_denied(self):
        result = backend.simulate(backend.new_lab(), {
            "agent_id": "ghost",
            "action": "reschedule",
            "resource": "ev1",
        })
        self.assertEqual(result["decision"], "DENY")
        self.assertEqual(result["reason"], "unknown_agent_rejected")
        self.assertFalse(result["executed"])


if __name__ == "__main__":
    unittest.main()
