"""Shows four mistakes in the 2024 programs, by running them. The web version does not have them."""
import importlib.util, sys, unittest
from pathlib import Path
from unittest.mock import MagicMock

LEGACY = Path(__file__).parent.parent / "legacy" / "operating-systems"
for name in ("tkinter", "tkinter.ttk", "matplotlib", "matplotlib.pyplot", "matplotlib.backends",
             "matplotlib.backends.backend_tkagg"):
    sys.modules[name] = MagicMock()   # no window needed


def load(name):
    spec = importlib.util.spec_from_file_location(name, LEGACY / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


memory = load("memory_management")


class Original(unittest.TestCase):
    def test_buddy_system_rejects_the_first_process(self):
        # the block starts at address 0, and `if allocation:` takes 0 for a failure
        self.assertFalse(memory.BuddySystem(64).allocate(1, 8))

    def test_next_fit_is_first_fit(self):
        # last_index is a local variable, so every search starts at 0 again
        m = memory.DynamicPartitioning(64)
        m.allocate(1, 16, "next_fit"); m.allocate(2, 16, "next_fit"); m.deallocate(1)
        m.allocate(3, 8, "next_fit")
        self.assertEqual(m.processes[3], [(0, 8)])   # next fit would give 32

    def test_best_fit_does_not_take_the_smallest_hole(self):
        # it counts all free cells after a place, not the hole the place is in
        m = memory.DynamicPartitioning(64)
        for process, size in ((1, 8), (2, 8), (3, 8)):
            m.allocate(process, size)
        m.deallocate(2)                              # a hole of 8 at 8, and one of 40 at 24
        m.allocate(4, 8, "best_fit")
        self.assertEqual(m.processes[4], [(56, 64)])   # best fit would give 8

    def test_round_robin_never_reports_its_averages(self):
        # nobody is ever added to customers_served
        source = (LEGACY / "queueRR.py").read_text()
        self.assertNotIn("customers_served.append", source)
        self.assertIn("No customers were served.", source)


if __name__ == "__main__":
    unittest.main()
