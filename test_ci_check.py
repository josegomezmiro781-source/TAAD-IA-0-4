"""
test_ci_check.py
Pruebas unitarias para ci_check.py (Python 3 puro).
"""

from pathlib import Path
import unittest
from ci_check import ejecutar_suite


class TestCiCheck(unittest.TestCase):
    def test_suite_completa_en_verde(self):
        self.assertEqual(ejecutar_suite(Path('/content')), 0)
