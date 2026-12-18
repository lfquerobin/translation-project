import json
from pathlib import Path
import tempfile
import unittest

from tools.comparar_cena import gerar, validar


class CompararCenaTest(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.entrada = Path(pasta.name) / "cena.json"
        self.saida = self.entrada.with_suffix(".html")
        self.bloco = dict(ordem=1, personagem="ليلى", destino="— Ainda?")

    def test_contrato(self):
        for alteracao in [dict(ordem=True), dict(ordem=0), dict(ordem=1.0),
                          dict(destino=" "), dict(original=None), dict(historico=[1]),
                          dict(sugestao=[]), dict(futuro="...")]:
            with self.subTest(alteracao=alteracao), self.assertRaises(ValueError):
                validar({"blocos": [self.bloco | alteracao]}, 1)
        with self.assertRaises(ValueError):
            validar({"blocos": [self.bloco, self.bloco]}, 2)

    def test_recusa_todo_o_recorte(self):
        futuro = dict(self.bloco, ordem=2, destino="Futuro")
        for texto in [json.dumps({"blocos": [self.bloco, futuro]}),
                      '{"blocos": [], "blocos": [' + json.dumps(self.bloco) + ']}']:
            self.entrada.write_text(texto, encoding="utf-8")
            with self.assertRaises(ValueError):
                gerar(self.entrada, self.saida, 1)
            self.assertFalse(self.saida.exists())

    def test_texto_literal_e_sem_sobrescrita(self):
        trecho = "</script><img src=x onerror=alert(1)>"
        dados = {"blocos": [dict(self.bloco, sugestao=trecho)]}
        original = json.dumps(dados)
        self.entrada.write_text(original, encoding="utf-8")
        gerar(self.entrada, self.saida, 1)
        pagina = self.saida.read_text(encoding="utf-8")
        self.assertNotIn(trecho, pagina)
        self.assertIn("default-src 'none'", pagina)
        conteudo = pagina.split('type="application/json">')[1].split("</script>")[0]
        self.assertEqual(json.loads(conteudo), dados)
        with self.assertRaises(FileExistsError):
            gerar(self.entrada, self.saida, 2)
        self.assertEqual(self.saida.read_text(encoding="utf-8"), pagina)
        self.assertEqual(self.entrada.read_text(encoding="utf-8"), original)
