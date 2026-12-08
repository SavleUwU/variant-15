"""Проверки грамматики, вычислений и командного интерфейса."""

import subprocess
import sys
import unittest

import pyparsing as pp
import yaml

from src.parser import translate


class VariantTests(unittest.TestCase):
    def test_collections(self):
        source = "table(A => ({table(b => +1.5), ({}), table()}))"
        self.assertEqual(translate(source), {"A": [{"b": 1.5}, [], {}]})

    def test_comments_and_strings(self):
        source = "/# a\nb #/ ({ 'текст /# x #/', /# c #/ -0.5 })"
        self.assertEqual(translate(source), ["текст /# x #/", -0.5])

    def test_expressions(self):
        source = "set x = 9.0; set y = ![sqrt(x)]; ![y - 2 - 1 + sqrt(4)]"
        self.assertEqual(translate(source), 2)

    def test_named_collections(self):
        self.assertEqual(translate("set a = ({'x'}); ![a]"), ["x"])

    def test_invalid(self):
        for source in ("1", "3.", "set a1 = 1.0; ![a]", "![missing]",
                       "![sqrt(-1)]", "table(a = 2.0)", "({1.0,})",
                       "1.0 extra", "'abc", "/# x", "set a = 'x'; ![a+1]"):
            with self.subTest(source=source), self.assertRaises(
                pp.ParseBaseException
            ):
                translate(source)

    def test_examples(self):
        examples = {
            "garden": {"zone": "Рассада", "limits": [18.0, 23.0]},
            "audio": {"track": "Вокал", "mix": {"gain": 9.0, "pan": -0.5}},
        }
        for name, expected in examples.items():
            proc = subprocess.run(
                [sys.executable, "-m", "src.cli", "-i",
                 f"examples/{name}.conf"], capture_output=True, check=True
            )
            self.assertEqual(yaml.safe_load(proc.stdout), expected)
