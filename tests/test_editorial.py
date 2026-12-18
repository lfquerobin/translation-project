from contextlib import redirect_stderr, redirect_stdout
from dataclasses import asdict
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest
import unicodedata

from src.translation_project.__main__ import main
from src.translation_project.arquivos import json_texto
from src.translation_project.editorial import consultar_glossario, ocorrencias_glossario, validar_vozes
from src.translation_project.registro import calcular_status
from src.translation_project.vistas import gerar_vistas
from test_registro import vazio


def termo(**campos):
    return dict({"id": "T1", "original": "語", "idioma": "ja", "traducao": "termo",
                 "estado": "alternativa_contextual", "contexto_busca": ["magia"],
                 "excluir_contexto": ["nome"], "variantes_alerta": [{"forma": "fórmula", "flexoes": ["fórmulas"]}],
                 "referencias": ["Edição sintética, parágrafo 2."],
                 "escopo": {"inicio": 1, "fim": 1}, "edicao": "E1"}, **campos)


class EditorialTest(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.raiz = Path(pasta.name)
        unidades = [
            {"id": f"C{n}", "ordem": n, "arquivo": f"C{n}.md", "fontes": {},
             "historico": [], "cobertura": {"estado": "pendente"}}
            for n in (1, 2)
        ]
        self.dados = dict(vazio(), versao="E1", unidades=unidades, convencoes={
            "glossario": "glossario.json", "vozes": "vozes.json",
        })

    def test_excecao_mantem_alerta_fora_da_cena(self):
        (self.raiz / "C1.md").write_text("Magia fórmula.\nMagia fórmula da escola.", encoding="utf-8")
        regras = [dict(politica="alternativa", forma="fórmula", contexto_busca=["escola"]),
                  dict(politica="preferencial", forma="encanto")]
        reg = dict(schema=1, termos=[termo(politicas=regras)])
        hits = consultar_glossario(reg, self.dados, self.raiz)["ocorrencias"]
        self.assertEqual([(h["linha"], h["preferenciais"]) for h in hits], [(1, ["encanto"])])

    def test_politicas_por_cena(self):
        policies = [
            dict(politica="obrigatoria", forma="guardião", flexoes=["guardiãs"], contexto_busca=["posto"]),
            dict(politica="obrigatoria", forma="norte", contexto_busca=["posto"]),
            dict(politica="protegida", forma="Lua", contexto_busca=["selo"]),
            dict(politica="contextual", forma="Gui", contexto_busca=["irmã"],
                 substitui="guardião", justificativa="Apelido entre irmãos"),
            dict(politica="proibida", forma="Rosa", excluir_contexto=["flor"], escopo={"fim": 1}),
            dict(politica="provisoria", forma="Kaé", flexoes=["Kae"], edicao="E1"),
            dict(politica="historica", forma="conde"),
            dict(politica="preferencial", forma="duque"),
            dict(politica="alternativa", forma="senhor"),
        ]
        body = ("Posto.\nPosto das guardiãs do norte.\nNo posto, a irmã chamou Gui.\nGui!\n"
                "Selo lua.\nSelo Lua.\nRosa.\nFlor rosa.\n“Rosa e conde”.\nConde, duque, senhor.\nKae.")
        (self.raiz / "C1.md").write_text(body, encoding="utf-8")
        reg = dict(schema=1, termos=[termo(politicas=policies, contexto_busca=[], variantes_alerta=[])])
        hits = consultar_glossario(reg, self.dados, self.raiz)["ocorrencias"]
        self.assertEqual([(h["linha"], h["forma"], h.get("ausente", False)) for h in hits], [
            (1, "guardião", True), (1, "norte", True), (3, "norte", True), (4, "Gui", False),
            (5, "Lua", True), (7, "Rosa", False), (11, "Kae", False)])
        self.assertEqual([h["politica"] for h in hits[-4:]], ["contextual", "protegida", "proibida", "provisoria"])
        impacto = consultar_glossario(reg, self.dados, self.raiz, termo_id="T1")["ocorrencias"]
        self.assertIn("Conde", [h["forma"] for h in impacto])
        del policies[3]["justificativa"]
        with self.assertRaises(ValueError):
            consultar_glossario(reg, self.dados, self.raiz)

    def test_variantes_flexao_unicode_contexto_e_escopo(self):
        arquivo = self.raiz / "C1.md"
        arquivo.write_text("\n".join([
            unicodedata.normalize("NFD", "A magia usa FÓRMULAS."),
            "A magia usa uma megaFórmula.",
            "A fórmula está fora do contexto.",
            'A magia usa o nome fórmula.',
            'A magia cita “fórmula”.',
            'A magia usa `fórmula`.',
        ]), encoding="utf-8")
        (self.raiz / "C2.md").write_text("A magia usa fórmula.", encoding="utf-8")
        registro = {"schema": 1, "termos": [termo()]}
        observados = ocorrencias_glossario(registro, self.dados, self.raiz)
        self.assertEqual([(d.unidade, d.localizacao) for d in observados], [("C1", 1)])
        self.assertIn("FÓRMULAS", observados[0].mensagem)
        self.assertEqual(ocorrencias_glossario({"schema": 1, "termos": [termo(sensivel_caixa=True)]},
                                              self.dados, self.raiz), [])

    def test_termo_alterado_lista_candidatas_sem_editar_texto(self):
        arquivo = self.raiz / "C1.md"
        arquivo.write_text("A magia usa cifra e termo.", encoding="utf-8")
        antes = arquivo.read_bytes()
        registro = {"schema": 1, "termos": [termo(historico=[{"forma_anterior": "cifra", "motivo": "Mudança"}])]}
        observados = ocorrencias_glossario(registro, self.dados, self.raiz, termo_id="T1")
        self.assertEqual(len(observados), 2)
        self.assertTrue(all(d.codigo == "GLOSSARIO_AFETADA" for d in observados))
        self.assertEqual(arquivo.read_bytes(), antes)

    def test_citacoes_e_colunas_sem_alterar_a_regra(self):
        linha = 'magia “termo” 「termo」 『termo』 «termo» "termo" `termo` <!-- termo --> termo'
        (self.raiz / "C1.md").write_text(linha, encoding="utf-8")
        registro = {"schema": 1, "termos": [termo()]}
        args = (registro, self.dados, self.raiz)
        todos = consultar_glossario(*args, termo_id="T1", incluir_citacoes=True)
        colunas = [linha.index(c) + 2 for c in '“「『«"'] + [linha.rindex("termo") + 1]
        self.assertEqual([o["coluna"] for o in todos["ocorrencias"]], colunas)
        padrao = consultar_glossario(*args, termo_id="T1")
        self.assertEqual(padrao["ocorrencias"], todos["ocorrencias"][-1:])
        self.assertEqual(padrao["diagnosticos"], [asdict(d) for d in ocorrencias_glossario(*args, termo_id="T1")])
        registro["termos"][0]["incluir_citacoes"] = True
        self.assertEqual(consultar_glossario(*args, termo_id="T1"), todos)

    def test_casefold_e_busca_sem_fronteiras(self):
        linha = "Straße cafe\u0301 a+b ab 月の光"
        (self.raiz / "C1.md").write_text(linha, encoding="utf-8-sig")
        regra = termo(contexto_busca=[], variantes_alerta=["STRASSE", "CAFÉ", "a+b", "月"])
        args = ({"schema": 1, "termos": [regra]}, self.dados, self.raiz)
        resultado = consultar_glossario(*args)
        self.assertEqual([(o["forma"], o["coluna"]) for o in resultado["ocorrencias"]],
                         [("Straße", 1), ("café", 8), ("a+b", 13)])
        regra.update(contexto_busca=["の光"], variantes_aceitas=["strasse"], variantes_alerta=["STRASSE", "月"])
        self.assertEqual(consultar_glossario(*args)["ocorrencias"], [])
        self.assertEqual([o["forma"] for o in consultar_glossario(*args, sem_espacos=True)["ocorrencias"]], ["月"])
        regra["excluir_contexto"] = ["月の"]
        self.assertEqual(consultar_glossario(*args, sem_espacos=True)["ocorrencias"], [])

    def test_cobertura_por_volume_e_arquivo_aplicavel_ausente(self):
        self.dados["volumes"] = [{"id": "A"}, {"id": "B"}]
        self.dados["unidades"][0]["volume"] = "A"
        self.dados["unidades"][1]["volume"] = "B"
        (self.raiz / "C1.md").write_text("Sem alertas.", encoding="utf-8")
        regra = termo()
        args = ({"schema": 1, "termos": [regra]}, self.dados, self.raiz)
        resumo = consultar_glossario(*args)
        self.assertEqual((resumo["selecionadas"], resumo["examinadas"]), (2, ["C1"]))
        self.assertEqual(consultar_glossario(*args, volume="B")["examinadas"], [])
        regra["escopo"]["fim"] = 2
        self.assertEqual(consultar_glossario(*args, volume="A")["examinadas"], ["C1"])
        self.assertEqual(ocorrencias_glossario(*args), [])
        with self.assertRaisesRegex(ValueError, "C2.md"):
            consultar_glossario(*args)
        with self.assertRaisesRegex(ValueError, "Nenhuma unidade"):
            consultar_glossario(*args, volume="inexistente")

    def test_decisao_revogada_so_aparece_na_consulta_de_impacto(self):
        (self.raiz / "C1.md").write_text("magia fórmula sinal termo cifra", encoding="utf-8")
        regra = termo(estado="revogado", variantes_aceitas=["sinal"], historico=[{"forma_anterior": "cifra"}])
        args = ({"schema": 1, "termos": [regra]}, self.dados, self.raiz)
        self.assertEqual(consultar_glossario(*args)["examinadas"], [])
        ocorrencias = consultar_glossario(*args, unidade_id="C1", termo_id="T1")["ocorrencias"]
        self.assertEqual([o["forma"] for o in ocorrencias], ["fórmula", "sinal", "termo", "cifra"])

    def test_cli_volume_citacoes_e_arquivo_ausente(self):
        self.dados["volumes"] = [{"id": "V1"}]
        self.dados["unidades"][0]["volume"] = "V1"
        registro = {"schema": 1, "termos": [termo(variantes_alerta=["月"], escopo={})]}
        (self.raiz / "projeto.json").write_text(json_texto(self.dados), encoding="utf-8")
        (self.raiz / "glossario.json").write_text(json_texto(registro), encoding="utf-8")
        (self.raiz / "C1.md").write_text("magia 「月の光」", encoding="utf-8")
        projeto = ["--projeto", str(self.raiz)]
        opcoes = ["--volume", "V1", "--incluir-citacoes", "--sem-espacos"]
        with redirect_stdout(StringIO()) as saida:
            self.assertEqual(main(["glossario", "verificar", *projeto, *opcoes, "--estrito"]), 1)
        self.assertEqual(json.loads(saida.getvalue())["ocorrencias"][0]["forma"], "月")
        with redirect_stdout(StringIO()) as saida:
            self.assertEqual(main(["glossario", "afetadas", *projeto, *opcoes, "--termo", "T1"]), 0)
        self.assertEqual(json.loads(saida.getvalue())["examinadas"], ["C1"])
        with redirect_stderr(StringIO()) as erros:
            self.assertEqual(main(["glossario", "verificar", *projeto]), 2)
        self.assertIn("C2.md", erros.getvalue())

    def test_homonimas_e_evidencia_confirmada_com_referencia(self):
        exemplo = {"id": "E1", "estado": "hipotese", "unidade": "C1", "original": "例", "traducao": "Exemplo"}
        vozes = {"schema": 1, "vozes": [
            {"id": "V1", "nome": "Ana", "tipo": "personagem", "exemplos": [exemplo]},
            {"id": "V2", "nome": "Ana", "tipo": "personagem"},
        ]}
        self.assertEqual(list(validar_vozes(vozes, self.dados)), ["V1", "V2"])
        exemplo.update(estado="confirmada", edicao="E1")
        with self.assertRaisesRegex(ValueError, "referencia"):
            validar_vozes(vozes, self.dados)
        exemplo.update(referencia="Fonte sintética, seção 1.")
        self.assertEqual(validar_vozes(vozes, self.dados)["V1"]["exemplos"][0]["estado"], "confirmada")

    def test_vistas_retiveram_historico_e_notas(self):
        dados_glossario = {"schema": 1, "termos": [
            termo(nota="Nota editorial.", historico=[{"forma_anterior": "cifra", "motivo": "Decisão anterior"}]),
        ]}
        dados_vozes = {"schema": 1, "vozes": [
            {"id": "V1", "nome": "Ana", "tipo": "personagem", "nota": "Evolução de tratamento.",
             "exemplos": [{"id": "E1", "estado": "hipotese", "situacao": "Chegada."}]},
        ]}
        (self.raiz / "glossario.json").write_text(json_texto(dados_glossario), encoding="utf-8")
        (self.raiz / "vozes.json").write_text(json_texto(dados_vozes), encoding="utf-8")
        status = calcular_status(self.dados, self.raiz)
        vistas = gerar_vistas(self.dados, status, self.raiz)
        self.assertEqual(vistas, gerar_vistas(self.dados, status, self.raiz))
        glossario = vistas["GLOSSÁRIO.md"].decode()
        vozes = vistas["VOZES.md"].decode()
        self.assertIn("Nota editorial.", glossario)
        self.assertIn("Decisão anterior", glossario)
        self.assertIn("Evolução de tratamento.", vozes)
        self.assertIn("Chegada.", vozes)
