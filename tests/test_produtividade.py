"""Testa o comando isolado e sem escrita de produtividade."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


COMANDO = Path(__file__).resolve().parents[1] / "tools/produtividade.py"
BASE = dict(id="s", unidade="C1", metodo="direta", estado="concluida", palavras=100,
            aprovadas=50, aceitas=2, rejeitadas=1, danos=0, segundos=10, segundos_humanos=3.5,
            tokens=800, custo=0.21)


class TestesProdutividade(unittest.TestCase):
    def executar(self, linhas, falha=False, moeda="BRL"):
        bruto = json.dumps(dict(schema=1, moeda=moeda, sessoes=linhas)).encode()
        with TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "dados.json"
            caminho.write_bytes(bruto)
            proc = subprocess.run([sys.executable, "-I", "-S", "-B", COMANDO, caminho],
                                  cwd=pasta, capture_output=True)
            self.assertEqual(caminho.read_bytes(), bruto)
            self.assertEqual(list(caminho.parent.iterdir()), [caminho])
        self.assertEqual(proc.returncode, 2 if falha else 0, proc.stderr)
        if falha:
            self.assertFalse(proc.stdout)
            self.assertNotIn(b"Traceback", proc.stderr)
        else:
            return json.loads(proc.stdout)

    def test_ponderacao(self):
        linhas = [BASE, dict(BASE, id="b", unidade="C2", aprovadas=100, palavras=180,
                           danos=1, custo=0.09)]
        for metodo in ("completa", "seletiva", "dirigida", "especialistas"):
            linhas.append(dict(BASE, id=metodo, metodo=metodo))
        dados = self.executar(linhas)
        self.assertEqual(len(dados["por_unidade"]), 6)
        self.assertEqual(len(dados["por_metodo"]), 5)
        item = next(x for x in dados["por_metodo"] if x["metodo"] == "direta")
        self.assertEqual([item[k] for k in ("palavras", "aprovadas", "aceitas", "rejeitadas", "danos")],
                         [280, 150, 4, 2, 1])
        self.assertEqual(item["por_mil"]["custo"], 2)
        self.assertEqual(item["segundos_humanos"], 7)

    def test_parciais(self):
        outra = dict(BASE, id="b", tokens=None, segundos_humanos=0)
        del outra["custo"]
        linhas = [BASE, outra, dict(BASE, id="c", unidade="C2", estado="interrompida"),
                dict(BASE, id="d", unidade="C3", aprovadas=0)]
        dados = self.executar(linhas)
        a, b, c = dados["por_unidade"]
        self.assertNotIn("custo", a)
        self.assertNotIn("tokens", a)
        self.assertEqual(a["por_mil"], {"segundos": 200, "segundos_humanos": 35})
        self.assertEqual(b["interrompidas"], 1)
        for item in (b, c, dados["por_metodo"][0]):
            self.assertNotIn("por_mil", item)

    def test_invalidos(self):
        for linhas in ([BASE, BASE], [dict(BASE, custo=float("nan"))], [dict(BASE, palavras=True)],
                     [dict(BASE, aprovadas=101)], [dict(BASE, tokens=-2)], [dict(BASE, segundos=1e999)]):
            self.executar(linhas, falha=True)
        self.executar([BASE], falha=True, moeda=None)


if __name__ == "__main__":
    unittest.main()
