import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src.translation_project.pdf import extrair


class PDFTest(unittest.TestCase):
    def test_sem_dependencia(self):
        with patch.dict("sys.modules", {"pymupdf": None}), self.assertRaisesRegex(ValueError, "PyMuPDF"):
            extrair("fonte.pdf")

    @unittest.skipUnless(importlib.util.find_spec("pymupdf"), "PyMuPDF opcional")
    def test_leitura(self):
        import pymupdf

        with tempfile.TemporaryDirectory() as pasta, pymupdf.open() as documento:
            fonte = Path(pasta) / "obra.pdf"
            documento.new_page().insert_text((40, 50), "Olá!")
            documento.save(fonte)
            self.assertEqual(extrair(fonte)["segments"],
                             [dict(id=1, page=1, source="Olá!", target=None)])
            documento.new_page()
            documento.save(fonte)
            with self.assertRaisesRegex(ValueError, "página 2|Página 2"):
                extrair(fonte)
