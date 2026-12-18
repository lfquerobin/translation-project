"""Contrato de estado compartilhado com a skill multilíngue."""
from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.translation_project.registro import calcular_status


class EquivalenciaTest(unittest.TestCase):
    def test_unidade_e_conjunto(self):
        dados = json.loads(Path(__file__).with_name("casos-equivalencia.json").read_bytes())
        self.assertEqual(len({c["id"] for c in dados["casos"]}), 14)
        for caso in dados["casos"]:
            with self.subTest(caso=caso["id"]), TemporaryDirectory() as pasta:
                raiz = Path(pasta)
                projeto = deepcopy(dados["projeto"])
                for caminho, valor in caso.get("alterar", []):
                    item = projeto
                    for chave in caminho[:-1]:
                        item = item[chave]
                    item[caminho[-1]] = valor
                for nome, texto in (dados["arquivos"] | caso.get("arquivos", {})).items():
                    if texto is not None:
                        (raiz / nome).write_bytes(texto.encode())

                resultado = calcular_status(projeto, raiz)
                unidade, = resultado["unidades"]
                volume, = resultado["volumes"]
                obtido = {
                    "estado": unidade["estado"], "cobertura": unidade["cobertura"],
                    "volume": volume["estado"], "conjunto": volume["conjunto"],
                    **unidade["inspecoes"],
                    **{etapa.removeprefix("fidelidade_"): revisao["estado"]
                       for etapa, revisao in unidade["revisoes"].items()},
                }
                esperado = caso["esperado"]
                self.assertEqual(esperado, {k: obtido[k] for k in esperado})
