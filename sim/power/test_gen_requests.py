#!/usr/bin/env python3
"""Drift test: the committed power decks, requests and candidate netlist are what gen_requests.py generates.

No simulator. Run: python3 -I sim/power/test_gen_requests.py
"""
import os
import sys
import unittest
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_requests as G  # noqa: E402


class CommittedFiles(unittest.TestCase):
    def test_committed_files_match_the_generator(self):
        files = G.all_files()
        self.assertEqual(len(files), 52)  # a file dropped from the table would otherwise go unchecked
        for rel, text in files.items():
            with self.subTest(path=rel):
                self.assertEqual((Path(HERE) / rel).read_bytes(), text.encode())


if __name__ == "__main__":
    unittest.main()
