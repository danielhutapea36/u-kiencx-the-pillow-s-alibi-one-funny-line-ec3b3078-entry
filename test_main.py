#!/usr/bin/env python3
"""Tests for the Pillow's Alibi entry.

Run: python3 test_main.py
Covers the sealed gate (1-160 chars, UTF-8, not only whitespace),
determinism (byte-identical output across runs), the exact output sha256,
and the validator's rejections.
"""

import hashlib
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.join(HERE, "main.py")

LINE = "My alibi: you were with me all night, asleep in my custody, and I have the drool to prove it."
EXPECTED_SHA256 = hashlib.sha256(LINE.encode("utf-8")).hexdigest()


def run_entry(out_dir):
    env = dict(os.environ)
    env["MAKEFUN_OUTPUT_DIR"] = out_dir
    result = subprocess.run([sys.executable, MAIN], env=env,
                            capture_output=True, text=True, timeout=30)
    return result


class TestEntry(unittest.TestCase):
    def test_gate_length(self):
        # Sealed gate: 1-160 characters, not only whitespace.
        self.assertTrue(1 <= len(LINE) <= 160, len(LINE))
        self.assertTrue(LINE.strip(), "line must not be only whitespace")
        self.assertEqual(LINE, LINE.strip())
        self.assertNotIn("\n", LINE)
        self.assertNotIn("\r", LINE)

    def test_ascii_and_bytes(self):
        self.assertEqual(len(LINE.encode("utf-8")), len(LINE))
        self.assertLessEqual(len(LINE.encode("utf-8")), 140)

    def test_writes_exact_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run_entry(tmp)
            self.assertEqual(result.returncode, 0, result.stderr)
            with open(os.path.join(tmp, "entry.txt"), "rb") as handle:
                data = handle.read()
            self.assertEqual(data, LINE.encode("utf-8"))
            self.assertEqual(hashlib.sha256(data).hexdigest(),
                             EXPECTED_SHA256)

    def test_deterministic_across_runs(self):
        digests = []
        for _ in range(3):
            with tempfile.TemporaryDirectory() as tmp:
                result = run_entry(tmp)
                self.assertEqual(result.returncode, 0, result.stderr)
                with open(os.path.join(tmp, "entry.txt"), "rb") as handle:
                    digests.append(hashlib.sha256(handle.read()).hexdigest())
        self.assertEqual(len(set(digests)), 1, digests)
        self.assertEqual(digests[0], EXPECTED_SHA256)

    def test_validator_rejections(self):
        sys.path.insert(0, HERE)
        import main as entry
        for bad in ("", " " * 10, "x" * 121, " lead", "trail ",
                    "two\nlines", "double  space", "12345",
                    "x" * 141, "tab\there"):
            with self.assertRaises(ValueError, msg=repr(bad)):
                entry.validate_line(bad)
        entry.validate_line(LINE)  # the real line must pass


if __name__ == "__main__":
    unittest.main(verbosity=2)
