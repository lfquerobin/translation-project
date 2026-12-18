"""Lê documentos locais sem executar conteúdo incorporado."""
from hashlib import sha256
from html import escape, unescape
from html.parser import HTMLParser
from io import BytesIO
import posixpath
import re
from urllib.parse import unquote
from xml.etree import ElementTree as ET
from xml.parsers import expat
from zipfile import ZipFile

PLAIN = {".txt", ".md", ".markdown", ".srt", ".vtt"}
WEB = {".htm", ".html", ".xhtml"}
PACK = {".docx", ".odt", ".pptx", ".epub"}
WORD = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
DRAW = "http://schemas.openxmlformats.org/drawingml/2006/main"
ODF = "urn:oasis:names:tc:opendocument:xmlns:text:1.0"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    with path.open("rb") as stream:
        data = stream.read((64 << 20) + 1)
    check(len(data) <= 64 << 20, "Arquivo acima de 64 MiB")
    return data


def decode(data):
    check(len(data) <= 16 << 20 and b"\0" not in data, "Esperado texto UTF-8 de até 16 MiB")
    return data.decode("utf-8")


TIME = r"(?:(?:\d{2,}):)?[0-5]\d:[0-5]\d(?:[.,]\d{3})?"
TIMING = re.compile(rf"({TIME})[ \t]+-->[ \t]+({TIME})(?:[ \t]+.*)?")


def milliseconds(value):
    clock, _, fraction = value.replace(",", ".").partition(".")
    result = 0
    for field in clock.split(":"):
        result = 60 * result + int(field)
    return result * 1000 + int(fraction or 0)


def lines(text, kind, add):
    timing = None
    payload = False
    block = []
    for match in re.finditer(r"([^\r\n]*)(?:\r\n?|\n|$)", text):
        value = match[1]
        start = match.start()
        if start == 0 and value.startswith("\ufeff"):
            start += 1
            value = value[1:]
        if kind not in {".srt", ".vtt"}:
            add(start, match.end(1), value)
        elif not value.strip():
            if timing is not None:
                check(payload, "Legenda vazia")
            elif block:
                check(kind == ".vtt" and block[0].split()[0] in {"WEBVTT", "NOTE", "STYLE", "REGION"},
                      "Bloco de legenda sem tempo")
            timing = None
            block.clear()
        elif "-->" in value:
            times = TIMING.fullmatch(value.strip())
            check(timing is None and len(block) <= 1 and value.count("-->") == 1
                  and times and milliseconds(times[1]) < milliseconds(times[2]),
                  "Tempo de legenda inválido ou separador ausente")
            timing = value
            payload = False
        elif timing is not None:
            add(start, match.end(1), value, timing)
            payload = True
        else:
            block.append(value)


class Page(HTMLParser):
    def __init__(self, text, add):
        super().__init__(convert_charrefs=False)
        self.offsets = [0] + [m.end() for m in re.finditer("\n", text)]
        self.text = text
        self.add = add
        self.hidden = []
        self.start = self.end = 0
        self.feed(text)
        self.close()
        self.flush()

    def flush(self):
        if self.end > self.start:
            self.add(self.start, self.end, unescape(self.text[self.start:self.end]))

    def handle_data(self, data):
        if self.hidden:
            return
        line, col = self.getpos()
        start = self.offsets[line - 1] + col
        if start != self.end:
            self.flush()
            self.start = start
        self.end = start + len(data)

    def handle_entityref(self, name):
        line, col = self.getpos()
        end = self.offsets[line - 1] + col + 1 + len(name)
        self.handle_data("&" + name + (";" if self.text[end:end+1] == ";" else ""))

    def handle_charref(self, name):
        self.handle_entityref("#" + name)

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "template"}:
            self.hidden.append(tag)

    def handle_endtag(self, tag):
        if self.hidden and self.hidden[-1] == tag:
            self.hidden.pop()


def xml_text(data):
    text = decode(data)
    check("<!ENTITY" not in text and "<![CDATA[" not in text
          and not re.search(r'<\?xml\b[^>]*encoding=["\'](?!utf-8["\'])', text, re.I),
          "Codificação XML, entidades ou CDATA sem suporte")
    return text


def xml_parts(data, kind, add):
    xml_text(data)
    parser = expat.ParserCreate(namespace_separator="|")
    stack = []
    pending = []
    start = 0

    def flush(*args):
        if pending:
            add(start, parser.CurrentByteIndex, "".join(pending))
            pending.clear()

    def push(name, attrs):
        check(len(stack) < 256, "XML profundo demais")
        flush()
        stack.append(name)

    def pop(name):
        flush()
        stack.pop()

    def chars(value):
        nonlocal start
        if not stack:
            return
        name = stack[-1]
        if kind == ".docx":
            use = name in {WORD + "|t", DRAW + "|t"}
        elif kind == ".pptx":
            use = name == DRAW + "|t"
        elif kind == ".odt":
            use = any(tag in stack for tag in (ODF + "|p", ODF + "|h"))
        else:
            use = not any(tag.split("|")[-1] in {"script", "style", "template"} for tag in stack)
        if use:
            if not pending:
                start = parser.CurrentByteIndex
            pending.append(value)

    parser.StartElementHandler = push
    parser.EndElementHandler = pop
    parser.CharacterDataHandler = chars
    parser.CommentHandler = parser.ProcessingInstructionHandler = flush
    try:
        parser.Parse(data, True)
    except expat.ExpatError as error:
        raise ValueError(str(error)) from error


def members(book, kind):
    names = book.namelist()
    check(len(names) <= 10000 and len(set(names)) == len(names)
          and sum(item.file_size for item in book.infolist()) <= 128 << 20,
          "Pacote excessivo ou com entradas duplicadas")
    for item in book.infolist():
        name = item.filename
        check(name == item.orig_filename and not item.flag_bits & 1
              and item.compress_type in (0, 8) and not re.search(r"[:\\]", name)
              and not set(name.rstrip("/").split("/")) & {"", ".", ".."}
              and not name.lower().endswith(("vbaproject.bin", "encryption.xml", "signatures.xml"))
              and not name.lower().startswith("_xmlsignatures/"), "Pacote inseguro ou protegido")
    if kind == ".docx":
        return ["word/document.xml"] + sorted(n for n in names if re.fullmatch(
            r"word/(?:footnotes|endnotes|header\d+|footer\d+)\.xml", n))
    if kind == ".odt":
        return ["content.xml"]

    def root(name):
        return ET.fromstring(xml_text(book.read(name)))

    if kind == ".pptx":
        links = {r.get("Id"): r.attrib["Target"] for r in root("ppt/_rels/presentation.xml.rels")}
        slides = []
        for slide in root("ppt/presentation.xml").findall("./{*}sldIdLst/{*}sldId"):
            key = slide.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]
            name = posixpath.normpath(posixpath.join("ppt", links[key])).lstrip("/")
            check(name.startswith("ppt/slides/"), "Caminho de slide inválido")
            slides.append(name)
        check(len(slides) == len(set(slides)), "Slide repetido")
        return slides
    opf = root("META-INF/container.xml").find(".//{*}rootfile")
    check(opf is not None, "Pacote EPUB ausente")
    path = opf.attrib["full-path"]
    package = root(path)
    pages = {n.attrib["id"]: posixpath.normpath(posixpath.join(
        posixpath.dirname(path), unquote(n.attrib["href"], errors="strict")))
        for n in package.findall("./{*}manifest/{*}item")
        if n.get("media-type") in {"application/xhtml+xml", "text/html"}}
    order = [n.attrib["idref"] for n in package.findall("./{*}spine/{*}itemref")]
    return list(dict.fromkeys(pages[key] for key in order + list(pages) if key in pages))


class Structure:
    def __init__(self):
        self.digest = sha256()

    def field(self, data):
        if isinstance(data, str):
            data = data.encode()
        self.digest.update(len(data).to_bytes(8, "big"))
        self.digest.update(data)

    def record(self, name, data, spans=()):
        self.field(name)
        self.field(str(len(spans)))
        last = 0
        for begin, end, _ in spans:
            self.field(data[last:begin])
            last = end
        self.field(data[last:])


def scan(data, kind):
    check(kind in PLAIN | WEB | PACK, "Formato de documento sem suporte")
    segments = []
    structure = Structure()

    def parse(name, raw):
        positions = []

        def add(begin, end, value, timing=None):
            if value.strip():
                check(len(segments) < 100000, "Excesso de segmentos")
                positions.append((begin, end, len(segments)))
                segments.append(dict(id=len(segments)+1, part=name, source=value, target=None))
                if timing is not None:
                    segments[-1]["timing"] = timing

        if kind in PACK or kind == ".xhtml":
            xml_parts(raw, kind, add)
        else:
            text = decode(raw)
            if kind in WEB:
                Page(text, add)
            else:
                lines(text, kind, add)
        structure.record(name, raw if kind in PACK or kind == ".xhtml" else text, positions)

    if kind in PACK:
        with ZipFile(BytesIO(data)) as book:
            selected = members(book, kind)
            for name in selected:
                check(book.getinfo(name).file_size <= 16 << 20, "XML grande demais")
                parse(name, book.read(name))
            structure.field(book.comment)
            selected = set(selected)
            for name in book.namelist():
                structure.field(name)
                if name not in selected:
                    structure.field(book.read(name))
    else:
        parse("", data)
    check(segments, "Nenhum texto legível")
    return dict(format=kind, sha256=sha256(data).hexdigest(), segments=segments,
                structure=structure.digest.hexdigest())

def extrair(caminho):
    if caminho.suffix.lower() == ".pdf":
        from . import pdf
        return pdf.extrair(caminho)
    return scan(read(caminho), caminho.suffix.lower())
