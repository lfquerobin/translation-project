"""Resultados esperados em ambas as implementações do registro v2."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.translation_project.registro import calcular_status


class CasosCompartilhados(unittest.TestCase):
    def test_vigencia_por_fonte(self):
        dados = json.loads(Path(__file__).with_name("casos-compartilhados.json").read_bytes())
        self.assertEqual(len(dados["casos"]), 5)
        for caso in dados["casos"]:
            with self.subTest(caso=caso["id"]), TemporaryDirectory() as pasta:
                raiz = Path(pasta)
                for nome, texto in caso["arquivos"].items():
                    if texto is not None:
                        (raiz / nome).write_bytes(texto.encode())
                unidade = calcular_status(dados["projeto"], raiz)["unidades"][0]
                etapas = unidade["revisoes"]
                self.assertEqual(caso["esperado"], dict(
                    estado=unidade["estado"],
                    original=etapas["fidelidade_original"]["estado"],
                    intermediaria=etapas["fidelidade_intermediaria"]["estado"],
                ))
