from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from src.translation_project.arquivos import json_texto, sha256_arquivo
from src.translation_project.migracao import invalidar, migrar
from src.translation_project.registro import calcular_status


REPO = Path(__file__).resolve().parents[1]


def vazio():
    return {"schema": 2, "obra": "Obra sintética", "idioma_destino": "pt-BR", "unidades": []}


def projeto_revisado(pasta):
    arquivo = pasta / "Texto.md"
    arquivo.write_bytes(b"Texto sintetico.")
    intermediaria = pasta / "Edicao.txt"
    intermediaria.write_bytes(b"Colophon and synthetic text.")
    hash_texto = sha256_arquivo(arquivo)
    fonte = {"papel": "intermediaria", "referencia": "Edicao.txt",
             "edicao": "edição sintética", "hash": sha256_arquivo(intermediaria)}
    historico = [
        {"id": etapa, "etapa": etapa, "estado": "concluida", "escopo": "integral",
         "data": "2026-11-24", "hash_texto": hash_texto, "fonte": fonte,
         "evidencias": ["Referência sintética"], "arquivo_conferido": arquivo.name}
        for etapa in ("fidelidade_intermediaria", "naturalidade", "formato")
    ]
    historico.append({"id": "falantes", "etapa": "falantes", "estado": "inaplicavel",
                      "hash_texto": hash_texto, "motivo": "Sem falas."})
    unidade = {
        "id": "C01", "arquivo": arquivo.name, "ordem": 1, "tipo": "narrativa",
        "edicao_trabalho": "intermediaria", "fontes": {
            "original": None, "intermediaria": {"arquivo": intermediaria.name, "edicao": fonte["edicao"]},
        },
        "cobertura": {"estado": "integral", "hash_texto": hash_texto},
        "imagens": {"estado": "inaplicavel", "hash_texto": hash_texto, "motivo": "Sem imagens."},
        "notas": {"estado": "inaplicavel", "hash_texto": hash_texto, "motivo": "Sem notas."},
        "historico": historico,
    }
    return dict(vazio(), unidades=[unidade]), arquivo, intermediaria


class RegistroTest(unittest.TestCase):
    def test_retomada_avisa_fonte_local_ausente(self):
        from src.translation_project.validacao import verificar_projeto
        dados, _, _ = projeto_revisado(self.raiz)
        dados["unidades"][0]["fontes"]["original"] = {"arquivo": "ausente.txt"}
        antes = deepcopy(dados)

        def avisos():
            _, itens = verificar_projeto(dados, self.raiz, unidade="C01")
            return [a.gravidade for a in itens if a.codigo == "FONTE_AUSENTE"]

        self.assertEqual(avisos(), ["aviso"])
        (self.raiz / "ausente.txt").write_text("Fonte", encoding="utf8")
        self.assertEqual(avisos(), [])
        self.assertEqual(dados, antes)

    def test_cadeia_de_retomadas(self):
        raiz = self.raiz
        dados, _, _ = projeto_revisado(raiz)
        unidade = dados["unidades"][0]
        dados.update(obra="A", versao="E1", convencoes={"memoria": {"segmentos": "s.json"}})
        segmentos = []
        for i in range(4):
            u = deepcopy(unidade)
            u.update(id=str(i), ordem=i + 1, arquivo=f"{i}.md")
            (raiz / u["arquivo"]).write_bytes((raiz / unidade["arquivo"]).read_bytes())
            u["historico"][2]["arquivo_conferido"] = u["arquivo"]
            if not i:
                dados["unidades"] = []
            dados["unidades"].append(u)
            segmento = dict(id=str(i), unidade=str(i), hash_texto=u["cobertura"]["hash_texto"])
            if i == 0:
                arquivo = raiz / u["arquivo"]
                arquivo.write_bytes(b"\xef\xbb\xbf" + arquivo.read_bytes())
                segmento["hash_observado"] = segmento["hash_texto"]
                segmento["hash_texto"] = sha256_arquivo(arquivo)
                for etapa in [*u["historico"], u["imagens"], u["notas"], u["cobertura"]]:
                    etapa["hash_texto"] = segmento["hash_texto"]
            if i in (1, 2):
                segmento["retomada"] = dict(origem=str(i - 1), tipo="variacao_deliberada")
            segmentos.append(segmento)
        segmentos[1]["historica"] = True
        saved = segmentos[0].pop("hash_texto")
        (raiz / "s.json").write_text(json.dumps(dict(schema=1, obra="A", versao="E1", segmentos=segmentos)), "utf8")
        self.assertTrue(all(u["estado"] == "revisada_edicao_trabalho" for u in calcular_status(dados, raiz)["unidades"]))
        del segmentos[1]["historica"]
        (raiz / "s.json").write_text(json.dumps(dict(schema=1, obra="A", versao="E1", segmentos=segmentos)), "utf8")
        self.assertEqual(calcular_status(dados, raiz)["unidades"][1]["estado"], "em_trabalho")
        segmentos[0]["hash_texto"] = saved
        (raiz / "s.json").write_text(json.dumps(dict(schema=1, obra="A", versao="E1", segmentos=segmentos)), "utf8")
        primeira = dados["unidades"][0]
        for nome, registro in [("vozes.json", primeira["historico"][1]), ("imagem.png", primeira["imagens"])]:
            caminho = raiz / nome
            caminho.write_bytes(b"{}")
            registro["dependencias"] = {nome: sha256_arquivo(caminho)}
            caminho.write_bytes(b"1")
            linhas = calcular_status(dados, raiz)["unidades"]
            self.assertEqual([u["estado"] for u in linhas], ["em_trabalho"] * 3 + ["revisada_edicao_trabalho"])
            selecao = calcular_status(dados, raiz, "2")["unidades"]
            self.assertEqual(len(selecao), 1)
            self.assertEqual(selecao[0], linhas[2])
            self.assertEqual(linhas[2]["revisoes"]["formato"]["estado"], "concluida")
            self.assertEqual(linhas[2]["revisoes"]["naturalidade"]["estado"], "desatualizada")
            caminho.write_bytes(b"{}")
            self.assertTrue(all(u["estado"] == "revisada_edicao_trabalho" for u in calcular_status(dados, raiz)["unidades"]))
        # A retomada literal exige comprovação das duas passagens.
        for segmento in segmentos:
            segmento["traducao"] = (raiz / "0.md").read_text("utf-8-sig")
            if "retomada" in segmento:
                segmento["retomada"]["tipo"] = "identica"
        (raiz / "s.json").write_text(json.dumps(dict(schema=1, obra="A", versao="E1", segmentos=segmentos)), "utf8")
        registro.update(estado="concluida", evidencias=["Imagem conferida"])
        for conteudo in (None, b"changed"):
            if conteudo is None:
                caminho.unlink()
            else:
                caminho.write_bytes(conteudo)
            linhas = calcular_status(dados, raiz)["unidades"]
            self.assertEqual(linhas[0]["inspecoes"]["imagens"], "desatualizada")
            self.assertEqual([u["estado"] for u in linhas], ["em_trabalho"] + ["revisada_edicao_trabalho"] * 3)
            self.assertEqual(calcular_status(dados, raiz, "2")["unidades"], [linhas[2]])
        dados["unidades"][1]["edicao"] = "E2"
        self.assertEqual(calcular_status(dados, raiz, "1")["unidades"][0]["estado"], "em_trabalho")
        del dados["unidades"][1]["edicao"]
        primeira["historico"][1]["dependencias"] = registro["dependencias"]
        self.assertEqual(calcular_status(dados, raiz, "2")["unidades"][0]["estado"], "em_trabalho")
        caminho.write_bytes(b"{}")
        self.assertTrue(all(u["estado"] == "revisada_edicao_trabalho" for u in calcular_status(dados, raiz)["unidades"]))
        registro["dependencias"] = {"../fora": sha256_arquivo(caminho)}
        with self.assertRaises(ValueError):
            calcular_status(dados, raiz)

    def setUp(self):
        pasta = tempfile.TemporaryDirectory(prefix="registro sintético ")
        self.addCleanup(pasta.cleanup)
        self.raiz = Path(pasta.name)

    def test_status_vazio_e_volume_sem_unidades(self):
        dados = dict(vazio(), volumes=[{"id": "V01"}])
        status = calcular_status(dados, self.raiz)
        self.assertEqual(status["estado"], "em_preparacao")
        self.assertEqual(status["volumes"][0]["estado"], "em_preparacao")
        self.assertEqual(status["totais"], {"unidades": 0})

    def test_revisao_separada_do_original_e_restauracao(self):
        dados, arquivo, _ = projeto_revisado(self.raiz)
        antes = arquivo.read_bytes()
        status = calcular_status(dados, self.raiz)["unidades"][0]
        self.assertEqual(status["estado"], "revisada_edicao_trabalho")
        self.assertEqual(status["revisoes"]["fidelidade_original"]["estado"], "pendente")
        arquivo.write_bytes(antes + b"\nOutra linha.")
        status = calcular_status(dados, self.raiz)["unidades"][0]
        self.assertEqual(status["cobertura"], "desatualizada")
        self.assertEqual(status["revisoes"]["naturalidade"]["estado"], "desatualizada")
        alterado, relatorio = invalidar(dados, self.raiz)
        self.assertEqual(len(relatorio), 4)
        historico = dados["unidades"][0]["historico"]
        self.assertEqual(alterado["unidades"][0]["historico"][:len(historico)], historico)
        self.assertEqual(invalidar(alterado, self.raiz), (alterado, []))
        arquivo.write_bytes(antes)
        self.assertEqual(calcular_status(dados, self.raiz)["unidades"][0]["estado"], "revisada_edicao_trabalho")
        self.assertEqual(calcular_status(alterado, self.raiz)["unidades"][0]["estado"], "em_trabalho")

    def test_renomeacao_preserva_cotejo_mas_exige_formato(self):
        dados, arquivo, _ = projeto_revisado(self.raiz)
        novo = arquivo.with_name("Renomeado.md")
        arquivo.rename(novo)
        dados["unidades"][0]["arquivo"] = novo.name
        status = calcular_status(dados, self.raiz)["unidades"][0]
        estados = {etapa: revisao["estado"] for etapa, revisao in status["revisoes"].items()}
        self.assertEqual(status["id"], "C01")
        self.assertEqual(estados["fidelidade_intermediaria"], "concluida")
        self.assertEqual(estados["formato"], "desatualizada")

    def test_fonte_trocada_revisao_parcial_e_bloqueio(self):
        dados, _, fonte = projeto_revisado(self.raiz)
        evento = dados["unidades"][0]["historico"][0]
        evento.update(estado="parcial", escopo=["Parágrafos 1–2"])
        status = calcular_status(dados, self.raiz)["unidades"][0]
        self.assertEqual(status["revisoes"]["fidelidade_intermediaria"]["estado"], "parcial")
        self.assertEqual(status["estado"], "em_trabalho")
        fonte.write_bytes(b"Outra edicao.")
        dados["ocorrencias"] = [{"id": "P01", "unidade": "C01", "bloqueante": True, "estado": "aberta"}]
        status = calcular_status(dados, self.raiz)["unidades"][0]
        self.assertEqual(status["revisoes"]["fidelidade_intermediaria"]["estado"], "desatualizada")
        self.assertEqual(status["revisoes"]["naturalidade"]["estado"], "desatualizada")
        self.assertEqual(status["bloqueios"], ["P01"])

    def test_dispensa_legada_e_reconfirmacao(self):
        dados, arquivo, _ = projeto_revisado(self.raiz)
        u = dados["unidades"][0]
        for item in (u["historico"][-1], u["imagens"], u["notas"]):
            item.pop("hash_texto")
        original = deepcopy(dados)
        estado = calcular_status(dados, self.raiz)["unidades"][0]
        self.assertEqual(estado["estado"], "em_trabalho")
        self.assertIn("hash", estado["revisoes"]["falantes"]["motivo"])
        self.assertEqual(estado["inspecoes"], dict.fromkeys(("imagens", "notas"), "desatualizada"))
        self.assertEqual(migrar(dados, self.raiz), (original, []))
        self.assertEqual(dados, original)
        u["historico"].append(dict(u["historico"][-1], id="nova", hash_texto=sha256_arquivo(arquivo)))
        for tipo in ("imagens", "notas"):
            self.assertEqual(calcular_status(dados, self.raiz)["unidades"][0]["estado"], "em_trabalho")
            u[tipo] = dict(u[tipo], hash_texto=sha256_arquivo(arquivo), historico=[u[tipo]])
        self.assertEqual(calcular_status(dados, self.raiz)["unidades"][0]["estado"], "revisada_edicao_trabalho")

    def test_dispensas_vencem_com_fala_ou_arquivo_ausente(self):
        dados, arquivo, _ = projeto_revisado(self.raiz)
        u = dados["unidades"][0]
        u["volume"] = "V"
        volume = {"id": "V"}
        dados["volumes"] = [volume]
        arquivo.write_bytes(b"Texto sintetico.\nAna: [Oi!]")
        for item in [u["cobertura"], *u["historico"][:-1]]:
            item["hash_texto"] = sha256_arquivo(arquivo)
        for ausente in (False, True):
            with self.subTest(ausente=ausente):
                if ausente:
                    arquivo.unlink()
                digest = calcular_status(dados, self.raiz)["volumes"][0]["hash_conjunto"]
                volume["conjunto"] = {"estado": "concluida", "hash": digest, "data": "2026-12-11",
                                      "evidencias": ["Conjunto sintético"]}
                status = calcular_status(dados, self.raiz)
                atual = status["unidades"][0]
                self.assertEqual(atual["revisoes"]["falantes"]["estado"], "desatualizada")
                self.assertEqual(atual["inspecoes"], dict.fromkeys(("imagens", "notas"), "desatualizada"))
                self.assertEqual(atual["estado"], "em_trabalho")
                self.assertEqual(status["volumes"][0]["estado"], "em_trabalho")

    def test_fontes_independentes_e_cadastro_posterior(self):
        dados, arquivo, fonte = projeto_revisado(self.raiz)
        u = dados["unidades"][0]
        u["fontes"]["original"] = {"referencia": "A"}
        u["historico"].append(dict(u["historico"][0], id="O", etapa="fidelidade_original",
                                   fonte={"papel": "original", "referencia": "A"}))

        def atual():
            return calcular_status(dados, self.raiz)["unidades"][0]

        u["fontes"]["original"]["referencia"] = "B"
        self.assertEqual(atual()["revisoes"]["fidelidade_original"]["estado"], "desatualizada")
        self.assertEqual(atual()["estado"], "revisada_edicao_trabalho")
        u["fontes"]["original"]["referencia"] = "A"
        fonte.unlink()
        self.assertEqual(atual()["revisoes"]["fidelidade_original"]["estado"], "concluida")
        self.assertEqual(atual()["estado"], "em_trabalho")
        u["edicao_trabalho"] = "original"
        u["fontes"]["intermediaria"] = None
        u["historico"].append({"id": "I", "etapa": "fidelidade_intermediaria",
                               "estado": "inaplicavel", "motivo": "Tradução direta."})
        self.assertEqual(atual()["revisoes"]["naturalidade"]["estado"], "desatualizada")
        arquivo.write_bytes(b"Outra versao.")
        self.assertEqual(atual()["revisoes"]["fidelidade_intermediaria"]["estado"], "inaplicavel")
        u["fontes"]["intermediaria"] = {"referencia": "I"}
        self.assertEqual(atual()["revisoes"]["fidelidade_intermediaria"]["estado"], "desatualizada")

    def test_hash_invalido_nao_e_dispensa_legada(self):
        dados, _, _ = projeto_revisado(self.raiz)
        u = dados["unidades"][0]
        for item in (u["historico"][-1], u["imagens"], u["notas"]):
            item["hash_texto"] = "inválido"
            with self.assertRaisesRegex(ValueError, "hash_texto"):
                calcular_status(dados, self.raiz)
            item["hash_texto"] = None

    def test_inaplicavel_requer_motivo(self):
        dados, _, _ = projeto_revisado(self.raiz)
        dados["unidades"][0]["historico"][-1].pop("motivo")
        with self.assertRaisesRegex(ValueError, "motivo"):
            calcular_status(dados, self.raiz)

    def test_conjunto_do_volume_depende_do_sumario(self):
        dados, _, _ = projeto_revisado(self.raiz)
        sumario = self.raiz / "Sumário.md"
        sumario.write_bytes(b"# Sumario")
        dados["unidades"][0]["volume"] = "V01"
        volume = {"id": "V01", "arquivos_conjunto": [sumario.name]}
        dados["volumes"] = [volume]
        estado = calcular_status(dados, self.raiz)["volumes"][0]
        self.assertEqual(estado["estado"], "em_trabalho")
        volume["conjunto"] = {"estado": "concluida", "hash": estado["hash_conjunto"],
                              "data": "2026-11-24", "evidencias": ["Sumário sintético conferido."]}
        self.assertEqual(calcular_status(dados, self.raiz)["volumes"][0]["estado"], "revisado_edicao_trabalho")
        sumario.write_bytes(b"# Sumario modificado")
        self.assertEqual(calcular_status(dados, self.raiz)["volumes"][0]["conjunto"], "desatualizada")

    def test_migracao_conserva_campos_e_e_idempotente(self):
        revisoes = {"fidelidade": {"estado": "concluida", "detalhe": "Escopo histórico incerto."},
                    "naturalidade": {"estado": "concluida", "data": "2026-11-22"}}
        dados = dict(vazio(), schema=1, campo_da_obra=True, unidades=[
            {"id": "C01", "arquivo": "Texto.md", "campo_local": "preservar", "revisoes": revisoes},
        ])
        original = deepcopy(dados)
        resultado, mapeamento = migrar(dados, self.raiz)
        self.assertEqual(dados, original)
        self.assertTrue(mapeamento[0]["fidelidade_unica_preservada"])
        self.assertTrue(resultado["campo_da_obra"])
        self.assertEqual(resultado["unidades"][0]["revisoes_legadas"], revisoes)
        status = calcular_status(resultado, self.raiz)["unidades"][0]
        self.assertEqual(status["revisoes"]["naturalidade"]["estado"], "historica")
        self.assertEqual(status["revisoes"]["fidelidade_original"]["estado"], "pendente")
        self.assertEqual(status["revisoes"]["fidelidade_intermediaria"]["estado"], "pendente")
        self.assertEqual(migrar(resultado, self.raiz), (resultado, []))

    def test_cli_migracao_so_grava_copia_explicita(self):
        arquivo = self.raiz / "projeto.json"
        conteudo = json_texto(dict(vazio(), schema=1)).encode("utf-8")
        arquivo.write_bytes(conteudo)
        comando = [sys.executable, "-B", "-X", "utf8", "-m", "src.translation_project",
                   "migrar", "--projeto", str(self.raiz), "--saida", "migrado.json"]
        for extras, retorno in (([], 0), (["--aplicar"], 0), (["--aplicar"], 2)):
            resultado = subprocess.run(comando + extras, cwd=REPO, capture_output=True,
                                       encoding="utf-8", check=False)
            self.assertEqual(resultado.returncode, retorno, resultado.stdout + resultado.stderr)
            self.assertEqual(arquivo.read_bytes(), conteudo)
            if not extras:
                self.assertFalse((self.raiz / "migrado.json").exists())
        self.assertEqual(json.loads((self.raiz / "migrado.json").read_text(encoding="utf-8"))["schema"], 2)
