"""Regression tests for the pure state mapping policy."""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location(
    "binding_logic", Path(__file__).parents[1] / "custom_components/binary_state_binding/logic.py"
)
logic = importlib.util.module_from_spec(spec)
spec.loader.exec_module(logic)


class TestPolicy(unittest.TestCase):
    def test_normal(self):
        for state in ("on", "off"):
            self.assertEqual(logic.desired_state(state), state)

    def test_inverted(self):
        self.assertEqual(logic.desired_state("on", True), "off")
        self.assertEqual(logic.desired_state("off", True), "on")

    def test_unavailable(self):
        for state in (None, "unknown", "unavailable", "unexpected"):
            for invert in (True, False):
                self.assertIsNone(logic.desired_state(state, invert))
                for policy in ("on", "off"):
                    self.assertEqual(logic.desired_state(state, invert, policy), policy)
