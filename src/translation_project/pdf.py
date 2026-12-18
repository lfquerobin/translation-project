"""Leitura opcional de linhas de texto em PDFs locais."""

from hashlib import sha256
from pathlib import Path


def extrair(path):
    try:
        import pymupdf
    except ImportError as erro:
        raise ValueError("PDF requer PyMuPDF opcional. Consulte docs/pdf.md.") from erro
    caminho = Path(path)
    if caminho.suffix.lower() != ".pdf" or caminho.stat().st_size > 64 << 20:
        raise ValueError("Informe um PDF de até 64 MiB.")
    dados = caminho.read_bytes()
    if not dados.startswith(b"%PDF-"):
        raise ValueError("Cabeçalho de PDF inválido.")
    with pymupdf.open(stream=dados, filetype="pdf") as documento:
        if (not documento.is_pdf or documento.needs_pass or documento.is_encrypted
                or not 0 < len(documento) <= 1000):
            raise ValueError("Informe um PDF sem proteção com 1 a 1000 páginas.")
        linhas = []
        for pagina in documento:
            numero = pagina.number + 1
            inicio = len(linhas)
            blocos = pagina.get_text("dict", flags=pymupdf.TEXTFLAGS_TEXT, sort=True)["blocks"]
            for bloco in blocos:
                for linha in bloco.get("lines", []):
                    texto = "".join(parte["text"] for parte in linha["spans"])
                    if texto.strip():
                        if "\ufffd" in texto:
                            raise ValueError(f"Texto ilegível na página {numero}.")
                        linhas.append(dict(id=len(linhas) + 1, page=numero, source=texto, target=None))
            if len(linhas) == inicio:
                raise ValueError(f"Página {numero} sem texto legível. Confira se há digitalizações.")
        return dict(format="pdf", sha256=sha256(dados).hexdigest(), pages=len(documento), segments=linhas)
