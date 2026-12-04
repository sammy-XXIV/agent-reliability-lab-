"""Exercise the public command, including file output and errors."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class CLITests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, '-m', 'agent_lab', *args],
                              cwd=ROOT, text=True, capture_output=True)

    def test_default_command_prints_a_readable_summary(self):
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('selective_retry', result.stdout)
        self.assertIn('Synthetic fixtures', result.stdout)

    def test_report_creates_missing_parent_and_is_reproducible(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / 'nested' / 'report.json'
            first = self.run_cli('--output', str(target))
            self.assertEqual(first.returncode, 0, first.stderr)
            original = target.read_bytes()
            report = json.loads(original)
            self.assertEqual(len(report['runs']), 30)
            second = self.run_cli('--output', str(target))
            self.assertEqual(second.returncode, 0, second.stderr)
            self.assertEqual(target.read_bytes(), original)

    def test_report_matches_committed_evidence_on_this_platform(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / 'report.json'
            result = self.run_cli('--output', str(target))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(target.read_bytes(),
                             (ROOT / 'results' / 'retry-policies.json').read_bytes())
            self.assertNotIn(b'\r\n', target.read_bytes())

    def test_unknown_option_is_rejected(self):
        result = self.run_cli('--imaginary')
        self.assertEqual(result.returncode, 2)

    def test_output_to_a_directory_has_a_clear_error(self):
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_cli('--output', directory)
            self.assertEqual(result.returncode, 2)
            self.assertIn('cannot write report', result.stderr)
            self.assertNotIn('Traceback', result.stderr)


if __name__ == '__main__':
    unittest.main()
