"""Consultas anteriores ao alvo, com e sem filtro de cena."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from src.translation_project.arquivos import json_texto
from src.translation_project.contexto import preparar
from src.translation_project.memoria import atualizar, buscar
from test_registro import REPO, vazio


class ContextoNarrativoTest(unittest.TestCase):
    def setUp(self):
        pasta = TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.raiz = Path(pasta.name)
        # Só C1 tem texto. Abrir o alvo ou uma unidade posterior causaria falha.
        (self.raiz / "1.md").write_text("Ana chegou.\nCafé na mesa.\nOutra cena.", "utf8")
        unidades = [dict(id=f"C{i}", arquivo=f"{i}.md", ordem=i, fontes={}, historico=[],
                         cobertura={"estado": "pendente"}) for i in (3, 1, 2)]
        self.dados = dict(vazio(), unidades=unidades, versao="E1", convencoes=dict(
            glossario="g.json", vozes="v.json", memoria=dict(segmentos="s.json")))
        self.termo = dict(id="T", estado="preferencia", idioma="en", original="coffee",
                          traducao="Café", visivel_apos="C1")
        self.exemplo = dict(id="EX1", estado="confirmada", unidade="C1", edicao="E1", referencia="p. 1",
                            traducao="Café na mesa.", original="Coffee on the table.", visivel_apos="C1")
        self.voz = dict(id="V1", nome="Ana", tipo="personagem", exemplos=[self.exemplo], visivel_apos="C1")
        self.vozes = [self.voz, dict(self.voz, id="V2", exemplos=[dict(self.exemplo, id="EX2")])]
        self.saber = dict(personagem="V1", ciclo="A", visivel_apos="C1")
        self.cena = dict(id="n", ciclo="A", acontecimento="cafe", ponto_de_vista="V2",
                         ordem_interna=1, conhecimento=[self.saber])
        self.trecho = dict(id="s", unidade="C1", termos=["T"], traducao=self.exemplo["traducao"],
                           referencia="p. 1", continuidade=self.cena, visivel_apos="C1",
                           voz=dict(id="V1", exemplo="EX1"))

    def test_pacote_sem_ponte_por_cena_barrada(self):
        from hashlib import sha256
        from src.translation_project.contexto import pacote_tarefa

        self.trecho["hash_texto"] = sha256((self.raiz / "1.md").read_bytes()).hexdigest()
        self.salvar()
        arquivo = self.raiz / "s.json"
        registro = json.loads(arquivo.read_bytes())
        for sid, cena, fala in [("b", "oculta", "Ana chegou."), ("c", "n", "Outra cena.")]:
            trecho = dict(self.trecho, id=sid, continuidade=dict(self.cena, id=cena), traducao=fala)
            del trecho["voz"]
            registro["segmentos"].append(trecho)
        arquivo.write_text(json_texto(registro), "utf8")
        plano = dict(schema=1, obra=self.dados["obra"], edicao="E1", antes="C2", ciclo="A",
                     ponto_de_vista="V2", personagem="V1", cenas=["n"], origens=["s"],
                     relacoes=[dict(de=a, para=b, tipo="efeito") for a, b in ("sb", "bc", "cs")])

        def obter():
            return pacote_tarefa(self.raiz, self.dados, "C2", plano, 3)

        self.assertEqual(obter(), dict(schema=1, trechos=["Café na mesa."], incompleto=False))
        plano["cenas"].append("oculta")
        self.assertEqual(obter()["trechos"], ["Café na mesa.", "Ana chegou.", "Outra cena."])
        self.saber["visivel_apos"] = "C3"
        self.salvar()
        with self.assertRaises(ValueError):
            obter()

    def salvar(self):
        arquivos = {"projeto.json": self.dados, "g.json": dict(schema=1, termos=[self.termo]),
                    "v.json": dict(schema=1, vozes=self.vozes),
                    "s.json": dict(schema=1, obra=self.dados["obra"], versao="E1", segmentos=[self.trecho])}
        for nome, dados in arquivos.items():
            (self.raiz / nome).write_text(json_texto(dados), "utf8")

    def consultar(self, busca="Café", **filtros):
        self.salvar()
        return preparar(self.raiz, self.dados, "C2", busca, **filtros)

    def test_ultimo_limite_e_classificacao_de_cada_vinculo(self):
        self.assertEqual(self.consultar()["memoria"]["total"], 1)
        for ficha, campo, valor in (
            (self.saber, "visivel_apos", "C3"), (self.termo, "estado", "revogado"),
            (self.termo, "edicao", "E2"), (self.termo, "escopo", {"inicio": 2}),
            (self.exemplo, "estado", "hipotese"), (self.exemplo, "edicao", "E2"),
            (self.exemplo, "traducao", "Outra cena."), (self.voz, "indexar", False),
            (self.voz, "visivel_apos", "C2"), (self.trecho, "visivel_apos", "C2"),
            (self.trecho, "continuidade", {"id": "incompleto"}), (self.cena, "ordem_interna", 0),
        ):
            with self.subTest(campo=campo, valor=valor):
                antes = ficha.copy()
                ficha[campo] = valor
                try:
                    self.assertEqual(self.consultar()["memoria"]["total"], 0)
                finally:
                    ficha.clear()
                    ficha.update(antes)

    def test_homonimas_divergencia_e_unicode(self):
        vozes = self.consultar("Ana")["vozes"]
        self.assertEqual(vozes["identificadores"], [dict(voz="V1", exemplo="EX1"), dict(voz="V2", exemplo="EX2")])
        self.assertEqual(self.consultar("V2")["vozes"]["identificadores"], [dict(voz="V2", exemplo="EX2")])
        self.assertEqual(self.consultar("CAFE\u0301")["memoria"]["total"], 1)
        self.vozes[1]["exemplos"][0]["traducao"] = "Versão antiga"
        vozes = self.consultar("Ana")["vozes"]
        self.assertEqual(vozes["total"], 1)
        self.assertEqual(vozes["exemplos_divergentes"], [dict(voz="V2", exemplo="EX2", unidade="C1")])
        self.assertNotIn("Versão antiga", str(vozes))

    def test_indice_descarta_hipotese_mesmo_antes_de_reconstruir(self):
        self.dados["unidades"] = [u for u in self.dados["unidades"] if u["id"] == "C1"]
        self.trecho["cena"] = "manhã"
        self.salvar()
        atualizar(self.dados, self.raiz, aplicar=True)

        def resultados():
            return buscar(self.dados, self.raiz, "mesa", obra=self.dados["obra"], versao="E1",
                          ate="C1", trabalho=True, ciclo="A", ponto_de_vista="V2")["resultados"]

        self.assertEqual([r["id"] for r in resultados()], ["s"])
        self.exemplo["estado"] = "hipotese"
        del self.exemplo["traducao"]
        self.salvar()
        self.assertEqual(resultados(), [])
        self.assertEqual(atualizar(self.dados, self.raiz)["segmentos_elegiveis"], 0)

    def test_recorte_de_cena_nao_mistura_trechos_sem_classificacao(self):
        filtros = dict(ciclo="A", ponto_de_vista="V2", conhecimento="V1")
        resultado = self.consultar("", **filtros)
        self.assertEqual(resultado["memoria"]["total"], 1)
        self.assertFalse({"transicao", "capitulos", "vozes", "glossario", "notas_glossario"} & resultado.keys())
        for campo in filtros:
            self.assertEqual(self.consultar(**dict(filtros, **{campo: "outro"}))["memoria"]["total"], 0)
        self.cena["conhecimento"] = []
        self.assertEqual(self.consultar(**filtros)["memoria"]["total"], 0)
        self.assertEqual(self.consultar(ciclo="A", ponto_de_vista="V2")["memoria"]["total"], 1)
        self.dados["convencoes"]["memoria"]["excluir_unidades"] = ["C1"]
        self.assertIsNone(self.consultar()["ate"])
        self.assertEqual(self.consultar(**filtros)["memoria"]["total"], 0)

    def test_cli_filtros_sem_escrita(self):
        self.salvar()
        antes = {p: p.read_bytes() for p in self.raiz.iterdir()}
        cmd = [sys.executable, "-B", "-X", "utf8", "-m", "src.translation_project", "contexto",
               "buscar", "C2", "Café", "--projeto", str(self.raiz)]
        for filtros in (["--conhecimento", "V1"], ["--ciclo", "A"], ["--ponto-de-vista", "V2"]):
            erro = subprocess.run(cmd + filtros, cwd=REPO, capture_output=True)
            self.assertEqual(erro.returncode, 2)
            self.assertIn(b"--ponto-de-vista", erro.stderr)
        ordem = cmd + ["--ciclo", "A", "--ponto-de-vista", "V2", "--conhecimento", "V1"]
        resposta = json.loads(subprocess.check_output(ordem, cwd=REPO))
        self.assertEqual(resposta["memoria"]["exemplos"][0]["id"], "s")
        self.assertEqual(antes, {p: p.read_bytes() for p in self.raiz.iterdir()})
