#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Regression tests for BitPat wildcard handling."""

import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


SCRIPT = Path(__file__).with_name("bootcamp-notebooks.py")
SPEC = importlib.util.spec_from_file_location("bootcamp_notebooks", SCRIPT)
CHECKER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECKER)


class BitPatTests(unittest.TestCase):
    def check_cell(self, source, expected, cell_type="code"):
        notebook = {
            "cells": [{"cell_type": cell_type, "source": [source]}]
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "2.7_example.ipynb"
            path.write_text(json.dumps(notebook), encoding="utf-8")
            self.assertEqual(CHECKER.blanks(path), expected)

    def test_instruction_patterns_are_complete(self):
        self.check_cell(
            'val ADDI = BitPat("b?????????????????000?????0010011")\n'
            'val ADD = BitPat("b0000000??????????000?????0110011")',
            [],
        )

    def test_real_blank_is_reported(self):
        self.check_cell("io.out := ???", [0])

    def test_blank_beside_pattern_is_reported(self):
        self.check_cell(
            'val pattern = BitPat("b???0011")\nio.out := ???',
            [0],
        )

    def test_comment_is_ignored(self):
        self.check_cell("// io.out := ???\nio.out := 0.U", [])

    def test_markdown_is_ignored(self):
        self.check_cell("Example: ???", [], cell_type="markdown")

    def test_other_question_mark_strings_still_reported(self):
        self.check_cell('val unfinished = "???"', [0])


if __name__ == "__main__":
    unittest.main()
