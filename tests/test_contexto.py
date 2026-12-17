import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.translation_project.contexto import preparar, retomar
from src.translation_project.roteiro import informativa
from src.translation_project.validacao import tem_narrativa
from test_registro import projeto_revisado


class ContextoTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.raiz = Path(temp.name)
        self.dados, self.arquivo, self.fonte = projeto_revisado(self.raiz)
        self.cap = self.dados["unidades"][0]

    def test_primeira_sem_texto_e_nova(self):
        self.arquivo.unlink()
        inicio = preparar(self.raiz, self.dados, "C01")
        self.assertIsNone(inicio["ate"])
        self.assertEqual(len(inicio["checklist"]["passagens"]), 10)
        self.dados["unidades"] = []
        self.assertIsNone(preparar(self.raiz, self.dados, "nova")["fontes"])
        with self.assertRaises(ValueError):
            preparar(self.raiz, self.dados, "C01")

    def test_pesquisa_respeita_ordem_edicao_e_visibilidade(self):
        for i in (4, 3, 2):
            self.dados["unidades"].insert(0, dict(self.cap, id=f"C0{i}", ordem=i, arquivo=f"{i}.md"))
        self.dados["unidades"][2]["edicao"] = "outra"
        self.dados.update(versao="v1", convencoes={"glossario": "g.json", "vozes": "v.json"})
        termo = dict(id="lua", traducao="Lua", original="Moon", idioma="en",
                     estado="preferencia", visivel_apos="C01", nota="Lua crescente")
        termos = [termo, dict(termo, id="futuro", visivel_apos="C02"),
                  dict(termo, id="privado", indexar=False), dict(termo, id="outro", edicao="v2")]
        (self.raiz / "g.json").write_text(json.dumps(dict(schema=1, termos=termos)), "utf8")
        exemplo = dict(estado="confirmada", referencia="cena", edicao="v1", traducao="Lua!",
                       original="Moon!")
        voz = dict(id="sol", nome="Sol", tipo="personagem", exemplos=[
            dict(exemplo, id=uid, unidade=uid) for uid in ("C01", "C02", "C03")])
        voz["exemplos"].append(dict(exemplo, id="segredo", unidade="C01", visivel_apos="C03"))
        vozes = [voz, dict(voz, id="oculta", visivel_apos="C02"), dict(voz, id="privada", indexar=False)]
        (self.raiz / "v.json").write_text(json.dumps(dict(schema=1, vozes=vozes)), "utf8")
        self.arquivo.write_text("Lua!\nLuares.", "utf8")
        self.dados["convencoes"]["memoria"] = {"segmentos": "memoria.json"}
        cena = dict(id="mar", ciclo="1", acontecimento="noite", ponto_de_vista="sol",
                    ordem_interna=1, conhecimento=[])
        trecho = dict(unidade="C01", traducao="Lua!", referencia="p. 1", continuidade=cena, visivel_apos="C01")
        segmentos = [dict(trecho, id="livre", termos=["lua"]),
                     dict(trecho, id="restrito", termos=["futuro"]),
                     dict(trecho, id="posterior", visivel_apos="C02")]
        memoria = dict(schema=1, obra=self.dados["obra"], versao="v1", segmentos=segmentos)
        (self.raiz / "memoria.json").write_text(json.dumps(memoria), "utf8")
        resposta = preparar(self.raiz, self.dados, "C02", "Lua")
        self.assertEqual(resposta["ate"], "C01")
        for chave in ("capitulos", "glossario", "notas_glossario", "vozes", "memoria"):
            self.assertEqual(resposta[chave]["total"], 1, chave)
        self.assertIsNone(preparar(self.raiz, self.dados, "C04")["ate"])

    def test_conferencia_independente_do_status_historico(self):
        def resumo():
            return retomar(self.raiz, self.dados, "C01")["unidades"][0]

        self.assertFalse(resumo()["aprovada_edicao_trabalho"])
        for e in self.cap["historico"][:3]:
            e["evidencias"] = ["Conferi a cena da ponte em " + e["etapa"]]
        self.assertTrue(resumo()["aprovada_edicao_trabalho"])
        self.cap["historico"][0]["evidencias"] = ["Tudo certo."]
        self.assertIn("fidelidade_intermediaria", resumo()["lacunas_evidencias"])
        self.assertFalse(informativa("Português conferido."))
        self.fonte.write_text("Outra edição", "utf8")
        self.assertIn("fidelidade_intermediaria", resumo()["etapas_a_rever"])

    def test_rascunho_e_reacao(self):
        self.arquivo.write_text("# Título\n<!-- comentário -->\n**TODO**\nLia: []", "utf8")
        estado = retomar(self.raiz, self.dados)["unidades"][0]
        self.assertIn("SEM_NARRATIVA", estado["erros_estrutura"])
        self.assertTrue(tem_narrativa("Lia: [!!]", {}))
        self.assertTrue(tem_narrativa("Todo o dia.", {}))
