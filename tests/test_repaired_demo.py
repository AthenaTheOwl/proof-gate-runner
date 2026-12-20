"""Prove the repaired example meets its retry and audit requirements."""
import io
import runpy
import unittest
from pathlib import Path
from unittest.mock import Mock


ROOT = Path(__file__).resolve().parents[1]
read_with_retry = runpy.run_path(str(ROOT / "examples/repaired-demo/src/main.py"))["read_with_retry"]


class RepairTests(unittest.TestCase):
    def test_recovered_timeout_records_both_attempts(self):
        log = io.StringIO()
        read = Mock(side_effect=[TimeoutError(), "receipt"])
        self.assertEqual(read_with_retry(read, log), "receipt")
        self.assertEqual(log.getvalue().splitlines(), ["1 TimeoutError", "2 ok"])

    def test_second_timeout_and_permanent_errors_propagate(self):
        for error, attempts in [(TimeoutError, 2), (FileNotFoundError, 1)]:
            with self.subTest(error=error):
                log = io.StringIO()
                read = Mock(side_effect=error)
                with self.assertRaises(error):
                    read_with_retry(read, log)
                self.assertEqual(read.call_count, attempts)
                self.assertEqual(len(log.getvalue().splitlines()), attempts)


if __name__ == "__main__":
    unittest.main()
