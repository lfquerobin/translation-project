from io import BytesIO
import unittest
from unittest.mock import patch
from zipfile import ZIP_DEFLATED, ZipFile

from src.translation_project.epub import Limites, Pacote


class LeituraEpubTest(unittest.TestCase):
    def setUp(self):
        self.zip = ZipFile(BytesIO(), "w", compression=ZIP_DEFLATED)
        self.addCleanup(self.zip.close)
        self.dados = b"abcd" * 16384 + b"fim"
        self.zip.writestr("dados", self.dados)
        self.zip.writestr("vazia", b"")
        self.pacote = Pacote(self.zip, Limites(bytes_entrada=len(self.dados)))

    def test_ordem_visual_sem_inverter_o_texto(self):
        from src.translation_project.epub import extrair_pagina

        with ZipFile(BytesIO(), "w") as livro:
            livro.writestr("a.xhtml", '<html><head><style>p{writing-mode:vertical-rl}</style>'
                           '<link rel="stylesheet" href="a.css"/></head>'
                           '<body><p>月</p><p dir="rtl">باب 12</p></body></html>')
            eventos, avisos = extrair_pagina(Pacote(livro, Limites()), "a.xhtml")
            self.assertEqual(eventos, [("texto", "月"), ("texto", "باب 12")])
            self.assertEqual({a for a, _ in avisos}, {"DIRECAO_TEXTO", "ESCRITA_VERTICAL", "ESTILO_EXTERNO"})

    def test_leitura_normal_no_limite_e_repetida(self):
        for _ in range(2):
            resultado = self.pacote.read("dados")
            self.assertIsInstance(resultado, bytes)
            self.assertEqual(resultado, self.dados)
        self.assertEqual(self.pacote.read("vazia"), b"")
        with self.assertRaises(KeyError):
            self.pacote.read("ausente")

    def test_blocos_limitados_com_leituras_parciais(self):
        pedidos = []

        class FluxoParcial(BytesIO):
            def read(self, tamanho):
                pedidos.append(tamanho)
                return super().read(min(tamanho, 32768))

        fluxo = FluxoParcial(self.dados)
        with patch.object(self.zip, "open", return_value=fluxo):
            self.assertEqual(self.pacote.read("dados"), self.dados)
        self.assertEqual(pedidos, [65536, 32771, 3, 1])
        self.assertTrue(fluxo.closed)

    def test_rejeita_fim_prematuro_e_excesso(self):
        for nome, dados in (("dados", self.dados[:-1]), ("dados", self.dados + b"x"),
                            ("vazia", b"x")):
            with self.subTest(nome=nome, tamanho=len(dados)):
                fluxo = BytesIO(dados)
                with patch.object(self.zip, "open", return_value=fluxo):
                    with self.assertRaisesRegex(ValueError, nome):
                        self.pacote.read(nome)
                self.assertTrue(fluxo.closed)
