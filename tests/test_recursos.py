from pathlib import Path
import tempfile
import unittest

from src.translation_project.fontes import consultar, extrair, medir
from src.translation_project.prontidao import verificar
from src.translation_project.registro import calcular_status
from src.translation_project.vistas import painel
from src.translation_project.qualidade import relatorio, markdown
from test_registro import projeto_revisado


class Recursos(unittest.TestCase):
    def test_fontes(self):
        html = b'<html><div class="corpo"><p>Sim, eu.</p><hr><p>Fim<br>!</p><aside>Nota.</aside></div></html>'
        classes = {"corpo"}
        blocos = extrair(html, classes)
        self.assertEqual(blocos, ["Sim, eu.", "<hr>", "Fim", "<br>", "!", "Nota."])
        base = medir(blocos)

        def avaliar(pagina, anterior=base):
            return consultar(lambda url: pagina, "teste", classes, anterior)[0]

        self.assertEqual(avaliar(html, None)["estado"], "primeira")
        self.assertEqual(avaliar(html)["estado"], "identica")
        outro = html.replace(b"Sim, eu.", b"<nav>ir</nav>Sim,  <i>eu.</i><script>x</script><style>y</style>")
        self.assertEqual(avaliar(outro)["estado"], "identica")
        self.assertEqual(avaliar(html.replace(b"Nota.", b"Nota!"))["passagens"][0]["antes"], [6, 6])
        self.assertEqual(avaliar(html.replace(b"Sim,", b"Sim?"))["estado"], "mudanca")
        for incompleto in (html[:-9], html.replace(b"</div>", b""), b"<html>erro</html>",
                           html.replace(b"<aside>Nota.</aside>", b"")):
            self.assertEqual(avaliar(incompleto)["estado"], "incompleta")

        def falhar(url):
            raise TimeoutError("indisponível")

        self.assertEqual(consultar(falhar, "teste", classes, base)[0]["estado"], "indisponivel")
        self.assertEqual(avaliar(html)["estado"], "identica")

    def test_arco_e_preparo(self):
        with tempfile.TemporaryDirectory() as pasta:
            raiz = Path(pasta)
            dados, arquivo, _ = projeto_revisado(raiz)
            dados["unidades"][0].update(arco=3, titulo="Texto sintetico.")
            dados["ocorrencias"] = [dict(id="O", unidade="C01", estado="anonimato_intencional",
                                         bloqueante=False, trecho="segredo")]
            status = calcular_status(dados, raiz)
            vista = painel(dados, status, raiz).decode()
            self.assertIn("## Arco 3", vista)
            self.assertIn("Anonimatos intencionais: 1", vista)
            self.assertNotIn("segredo", vista)
            self.assertEqual(vista, painel(dados, status, raiz).decode())
            plano = dict(titulo="Livro", idioma="pt-BR", identificador="teste", autor="A",
                         direitos="Exemplo", sumario=["C01"])
            self.assertEqual(verificar(dados, status, raiz, plano)["lacunas"], [])
            arquivo.write_text("Outro\n[^1] ![a](ausente.png) ![b](https://exemplo.org/c.png)", encoding="utf8")
            resultado = verificar(dados, calcular_status(dados, raiz), raiz, {})
            for palavra in ("Metadado", "Sumário", "imagem", "notas", "título", "revisão"):
                self.assertIn(palavra, str(resultado["lacunas"]))

    def test_comparar_sem_repetir(self):
        item = dict(unidade="C1", tipo="voz", gravidade="aviso", evidencia="V1", acao="Rever")
        antes = relatorio({"V1": item, "V2": item})
        depois = relatorio({"V1": item, "V3": dict(item, evidencia="V3")}, antes)
        self.assertEqual(depois["novos"], ["V3"])
        self.assertEqual(depois["ausentes"], ["V2"])
        self.assertEqual(markdown(depois).count("V1"), 1)
        self.assertFalse(relatorio(antes["itens"], antes)["novos"])
