import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run_cli(*args: str) -> str:
    result = subprocess.run(
        [sys.executable, "-m", "src.cli", *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    return result.stdout


class CliQPointTests(unittest.TestCase):
    def test_transfer_command_reports_q_when_bias_values_given(self):
        out = run_cli(
            "transfer", "--idss", "8", "--vp", "-4",
            "--vdd", "15", "--rd", "2", "--rs", "1",
        )
        self.assertIn("Q-point: IDQ = 2.000 mA, VGSQ = -2.000 V", out)
        self.assertIn("Status: VALID", out)

    def test_transfer_command_without_bias_values_has_no_q_line(self):
        out = run_cli("transfer", "--idss", "8", "--vp", "-4")
        self.assertNotIn("Q-point:", out)

    def test_transfer_command_rejects_incomplete_bias_values(self):
        result = subprocess.run(
            [sys.executable, "-m", "src.cli", "transfer", "--idss", "8", "--vp", "-4", "--vdd", "15"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--vdd, --rd and --rs", result.stderr)


if __name__ == "__main__":
    unittest.main()
