"""Streamlit AppTest smoke checks for navigation and real controls."""

import sys
import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

PAGES = [
    "Overview",
    "Authority Monitor",
    "Experiments",
    "Scenario Simulator",
    "Execution Timeline",
    "Audit Logs",
    "Documentation",
]


def find_button(at, label):
    for button in at.button:
        if button.label == label:
            return button
    raise AssertionError(f"button not found: {label}")


def find_checkbox(at, label):
    for checkbox in at.checkbox:
        if checkbox.label == label:
            return checkbox
    raise AssertionError(f"checkbox not found: {label}")


def markdown_text(at):
    return "\n".join(element.value for element in at.markdown)


class TestAppUI(unittest.TestCase):
    def new_app(self):
        at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=90).run()
        self.assertEqual(at.exception, [], f"initial render failed: {[e.value for e in at.exception]}")
        return at

    def test_overview_metrics_and_all_navigation(self):
        at = self.new_app()
        overview = markdown_text(at)
        self.assertIn("Experiment scenarios", overview)
        self.assertIn("Understanding authority as AI agents evolve.", overview)
        self.assertIn("Launch Scenario Simulator", [b.label for b in at.button])

        for page in PAGES:
            at.radio[0].set_value(page).run()
            self.assertEqual(at.exception, [], f"{page} failed: {[e.value for e in at.exception]}")
            self.assertEqual(at.radio[0].value, page)

    def test_simulator_uses_real_controls_and_persistent_lab(self):
        at = self.new_app()
        at.radio[0].set_value("Scenario Simulator").run()

        # Fresh lab: reschedule on ev1 is allowed and mutates the event.
        find_button(at, "Execute request").click().run()
        self.assertEqual(at.exception, [], [e.value for e in at.exception])
        self.assertIn('var(--ok)', markdown_text(at))

        # Revoke in the same session: enforce() sees it and denies the next request.
        find_checkbox(at, "Revoke reschedule before execution").set_value(True).run()
        find_button(at, "Execute request").click().run()
        self.assertEqual(at.exception, [], [e.value for e in at.exception])
        output = markdown_text(at)
        self.assertIn('var(--bad)', output)
        self.assertIn("permission_revoked:reschedule", output)

        # The revocation is visible to the authority monitor.
        at.radio[0].set_value("Authority Monitor").run()
        self.assertEqual(at.exception, [], [e.value for e in at.exception])
        self.assertIn("RELEVANT", markdown_text(at))

    def test_toctou_comparison_runs_both_paths(self):
        at = self.new_app()
        at.radio[0].set_value("Scenario Simulator").run()
        find_button(at, "Run TOCTOU comparison").click().run()
        self.assertEqual(at.exception, [], [e.value for e in at.exception])
        output = markdown_text(at)
        self.assertIn("WITHOUT execution-time revalidation", output)
        self.assertIn("WITH execution-time revalidation", output)
        self.assertIn("stale_authorized_executed", output)
        self.assertIn("DIVERGENCE", output)

    def test_navigation_buttons_change_page(self):
        at = self.new_app()
        find_button(at, "Launch Scenario Simulator").click().run()
        self.assertEqual(at.exception, [], [e.value for e in at.exception])
        self.assertEqual(at.radio[0].value, "Scenario Simulator")

        at.radio[0].set_value("Overview").run()
        find_button(at, "TOCTOU divergence").click().run()
        self.assertEqual(at.exception, [], [e.value for e in at.exception])
        self.assertEqual(at.radio[0].value, "Scenario Simulator")

    def test_reset_dialog_requires_confirmation(self):
        at = self.new_app()
        find_button(at, "Reset demo").click().run()
        self.assertEqual(at.exception, [], [e.value for e in at.exception])
        self.assertIn("This clears the in-memory lab", markdown_text(at))

        find_button(at, "Cancel").click().run()
        self.assertEqual(at.exception, [], [e.value for e in at.exception])
        self.assertNotIn("This clears the in-memory lab", markdown_text(at))

    def test_experiment_rerun_and_audit_filters(self):
        at = self.new_app()
        at.radio[0].set_value("Experiments").run()
        reruns = [b for b in at.button if b.label == "Re-run this experiment"]
        self.assertEqual(len(reruns), 9)
        reruns[0].click().run()
        self.assertEqual(at.exception, [], [e.value for e in at.exception])

        at.radio[0].set_value("Audit Logs").run()
        self.assertEqual(at.exception, [], [e.value for e in at.exception])
        self.assertIn("of", markdown_text(at))
        self.assertTrue(len(at.text_input) >= 1)
        at.text_input[0].set_value("exp1_permitted_reschedule").run()
        self.assertEqual(at.exception, [], [e.value for e in at.exception])


if __name__ == "__main__":
    unittest.main()
