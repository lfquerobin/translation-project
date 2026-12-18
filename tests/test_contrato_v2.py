import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from src.translation_project.migracao import migrar

try:
    from jsonschema import Draft202012Validator
except ModuleNotFoundError as erro:
    if erro.name != "jsonschema" or os.environ.get("EXIGIR_CONTRATO") == "1":
        raise
    Draft202012Validator = None


@unittest.skipIf(Draft202012Validator is None, "Instale o extra validacao para testar o schema.")
class ContratoV2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        caminho = Path(__file__).resolve().parents[1] / "schemas/projeto-v2.schema.json"
        schema = json.loads(caminho.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        cls.validador = Draft202012Validator(schema, format_checker=Draft202012Validator.FORMAT_CHECKER)

    def setUp(self):
        self.unidade = dict(id="U", ordem=1, arquivo="u.md", fontes={}, historico=[],
                            cobertura={"estado": "pendente"})
        self.projeto = dict(schema=2, idioma_destino="pt-BR", unidades=[self.unidade])

    def test_minimo_e_extensoes_locais(self):
        self.validador.validate(self.projeto)
        self.unidade.update(titulo="Abertura", arco="A", edicao="E", volume="V", local=1)
        self.projeto.update(
            local=True,
            convencoes=dict(
                vistas=True, painel=True, permitir_html=False, pastas_texto=["Textos"],
                glossario="g.json", vozes="v.json", memoria={"segmentos": "s.json"},
                cabecalhos=["Título", {"nome": "Fonte", "tipo": "link"}, {"nome": "Data"}],
                linhas_cabecalho=5, local=True,
                falas=dict(abertura="[", fechamento="]", rotulos=["A"], rotulo_anonimo="???"),
            ),
            volumes=[dict(id="V", inventario="i.json", local=True)],
            ocorrencias=[dict(id="O", unidade="U", estado="aberta", tipo="local",
                              trecho="Olá", voz=None, candidatos=["A", "B"], local=True)],
        )
        self.validador.validate(self.projeto)

    def test_migracao_preserva_revisoes_e_campos_locais(self):
        legado = dict(schema=1, idioma_destino="pt-BR", unidades=[
            dict(id="U", arquivo="u.md", arco=1, revisoes={"fidelidade": {"estado": "concluida"}})
        ])
        with TemporaryDirectory() as raiz:
            projeto, _ = migrar(legado, Path(raiz))
        self.validador.validate(projeto)

    def test_convencoes_invalidas(self):
        for config in (
            dict(vistas=1), dict(permitir_html="sim"), dict(glossario=" "), dict(vozes=[]),
            dict(pastas_texto=[None]), dict(linhas_cabecalho=0), dict(cabecalhos=[{}]),
            dict(cabecalhos=[dict(nome="Data", tipo="livre")]), dict(falas=dict(abertura="[")),
            dict(falas=dict(abertura="[", fechamento="]", rotulos=[1])),
        ):
            with self.subTest(config=config):
                self.assertFalse(self.validador.is_valid(dict(self.projeto, convencoes=config)))

    def test_campos_opcionais_com_tipos_invalidos(self):
        volume = dict(id="V", epub="v.epub", inventario="i.json")
        ocorrencia = dict(id="O", unidade="U", estado="aberta", candidatos="A ou B")
        evento = dict(id="R", etapa="formato", estado="desatualizada", motivo="Mudança")
        self.unidade["historico"].append(evento)
        self.projeto.update(volumes=[volume], ocorrencias=[ocorrencia])
        self.validador.validate(self.projeto)
        for objeto, campos in (
            (self.unidade, dict(arco=[], titulo=1, edicao={}, revisoes_legadas=[])),
            (self.unidade["cobertura"], dict(escopo=False)),
            (evento, dict(evento_anterior=2)),
            (volume, dict(epub=False, inventario="")),
            (ocorrencia, dict(voz=2, tipo=[], trecho=False, candidatos=[1], motivo={})),
        ):
            for campo, valor in campos.items():
                with self.subTest(campo=campo), patch.dict(objeto, {campo: valor}):
                    self.assertFalse(self.validador.is_valid(self.projeto))
