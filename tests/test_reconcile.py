from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]

class ReconcileTest(unittest.TestCase):
    def reconcile(self, document):
        return subprocess.run(
            [sys.executable, "reconcile.py", "examples/served.csv",
             "examples/billed.csv", f"examples/{document}.csv"],
            cwd=ROOT, capture_output=True, text=True,
        )

    def test_exact_balance_and_trace(self):
        result = self.reconcile("invoice")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("difference=0.00", result.stdout)
        self.assertIn("served.csv:2", result.stdout)
        self.assertIn("billed.csv:3", result.stdout)
        self.assertIn("invoice.csv:2", result.stdout)

    def test_independent_mismatch(self):
        result = self.reconcile("invoice_mismatch")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("difference=3.00", result.stdout)

    def test_document_number_counted_once(self):
        result = self.reconcile("invoice_duplicate")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("unique_documents=1", result.stdout)
        self.assertIn("invoice_total=165.00", result.stdout)
        self.assertIn("DUPLICATE_DOCUMENT SYN-001", result.stderr)
