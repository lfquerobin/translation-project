import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src.translation_project.pdf import extrair


class PDFTest(unittest.TestCase):
    @unittest.skipUnless(importlib.util.find_spec("pymupdf"), "PyMuPDF opcional")
    def test_indicio_de_colunas_preserva_linhas(self):
        import pymupdf

        with tempfile.TemporaryDirectory() as pasta, pymupdf.open() as documento:
            fonte = Path(pasta) / "colunas.pdf"
            documento.new_page().insert_text((20, 35), "Início")
            pagina = documento.new_page(width=360, height=200)
            for x, y, texto in [(20, 35, "A"), (194, 75, "B"), (20, 110, "C")]:
                pagina.insert_text((x, y), texto)
            documento.save(fonte)
            plano = extrair(fonte)
            self.assertEqual(plano["layout_review"], [dict(page=2, left=[2, 4], right=[3])])
            self.assertEqual([s["source"] for s in plano["segments"]], ["Início", "A", "B", "C"])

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
