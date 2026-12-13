"""Portabilidade das evidências e dos modelos."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.translation_project.arquivos import hashes_arquivo, hashes_texto, json_texto, sha256_arquivo
from src.translation_project.inicializacao import iniciar
from src.translation_project.registro import calcular_status
from test_registro import projeto_revisado


class Portabilidade(unittest.TestCase):
    def setUp(self):
        pasta = TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.raiz = Path(pasta.name)

    def test_bytes(self):
        bruto = b"\xef\xbb\xbfA\rB \r\nC\n\xff"
        lf = b"\xef\xbb\xbfA\rB \nC\n\xff"
        self.assertEqual(hashes_texto(bruto)[0], sha256(lf).hexdigest())
        for nome in ("imagem.png", "volume.epub", "outro.bin"):
            arquivo = self.raiz / nome
            arquivo.write_bytes(bruto)
            self.assertEqual(set(hashes_arquivo(arquivo)), {sha256(bruto).hexdigest()})
            self.assertEqual(sha256_arquivo(arquivo), sha256(bruto).hexdigest())

    def test_evidencias_e_volume_legados(self):
        dados, arquivo, fonte = projeto_revisado(self.raiz)
        u = dados["unidades"][0]
        arquivo.write_bytes(b"A\r\nB\r\n")
        fonte.write_bytes(b"X\r\nY")
        for item in [*u["historico"], u["cobertura"], u["imagens"], u["notas"]]:
            item["hash_texto"] = sha256_arquivo(arquivo)
            if "fonte" in item:
                item["fonte"]["hash"] = sha256_arquivo(fonte)
        u["volume"] = "V01"
        dados["volumes"] = [dict(id="V01", arquivos_conjunto=[fonte.name])]
        estado = calcular_status(dados, self.raiz)["unidades"][0]
        legado = dict(unidades=[dict(estado, hash_texto=sha256_arquivo(arquivo))],
                      arquivos_conjunto={fonte.name: sha256_arquivo(fonte)})
        dados["volumes"][0]["conjunto"] = dict(estado="concluida", data="2026-12-01",
            hash=sha256(json_texto(legado).encode()).hexdigest(), evidencias=["Teste"])
        antes = calcular_status(dados, self.raiz)
        self.assertEqual(antes["volumes"][0]["estado"], "revisado_edicao_trabalho")
        fonte.write_bytes(b"X\nY")
        arquivo.write_bytes(b"A\nB\n")
        self.assertEqual(antes, calcular_status(dados, self.raiz))
        for alterado in (b"A\nB", b"A\rB\n", b"A \nB\n", b"\xef\xbb\xbfA\nB\n"):
            arquivo.write_bytes(alterado)
            atual = calcular_status(dados, self.raiz)
            self.assertEqual(atual["unidades"][0]["cobertura"], "desatualizada")
            self.assertEqual(atual["volumes"][0]["conjunto"], "desatualizada")

    def test_modelo(self):
        iniciar(self.raiz, aplicar=True)
        arquivo = self.raiz / ".gitattributes"
        self.assertIn(b"*.md text eol=lf", arquivo.read_bytes())
        arquivo.write_bytes(b"# local")
        iniciar(self.raiz, estruturado=True, aplicar=True)
        self.assertEqual(arquivo.read_bytes(), b"# local")
