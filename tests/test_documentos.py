import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
COMMAND = [sys.executable, "-B", "-S", "-m", "src.translation_project", "documento"]

class Documentos(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name)

    def call(self, *args, ok=True):
        result = subprocess.run([*COMMAND, *args], capture_output=True, cwd=ROOT)
        self.assertEqual(result.returncode, 0 if ok else 2, result.stderr)
        self.assertNotIn(b"Traceback", result.stderr)
        if ok:
            return json.loads(result.stdout)

    def sample(self, suffix, contents, sources):
        path = self.base / ("月" + suffix)
        if isinstance(contents, dict):
            with ZipFile(path, "w") as book:
                for name, text in contents.items():
                    book.writestr(name, text)
                book.writestr("art.png", b"\x00\xff")
        else:
            path.write_bytes(contents.encode())
        before = path.read_bytes()

        data = self.call(path)
        self.assertEqual(path.read_bytes(), before)
        rows = data["segments"]
        self.assertEqual([row["source"] for row in rows], sources)

    def test_texto(self):
        for ext in (".txt", ".md", ".markdown"):
            self.sample(ext, "\ufeff月\r\n\r\n月\n", ["月", "月"])

        for ext in (".srt", ".vtt"):
            self.sample(ext, "1\r\n00:01 --> 00:02\r\nMoon\r\n\r\n2\r\n00:02 --> 00:03\r\nSun", ["Moon", "Sun"])

    def test_web(self):
        for ext in (".htm", ".html", ".xhtml"):
            self.sample(ext, '<p id="x">月 &amp; 火<i>星</i><!--a-->!</p><script>z</script>'.join(
                ["<html>", "</html>"]), ["月 & 火", "星", "!"])

    def test_office(self):
        doc = '<w:p xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:r><w:b/><w:t>月</w:t></w:r></w:p>'
        self.sample(".docx", {"word/document.xml": doc, "word/footer1.xml": doc,
                              "word/styles.xml": "<styles/>"}, ["月", "月"])
        self.sample(".odt", {"content.xml": '<t:p xmlns:t="urn:oasis:names:tc:opendocument:xmlns:text:1.0">A<t:span>B</t:span>C</t:p>'}, ["A", "B", "C"])
        self.sample(".pptx", {
            "ppt/presentation.xml": '<p xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sldIdLst><sldId r:id="r2"/></sldIdLst></p>',
            "ppt/_rels/presentation.xml.rels": '<rels><rel Id="r2" Target="slides/slide2.xml"/></rels>',
            "ppt/slides/slide2.xml": '<a:t xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">A</a:t>'}, ["A"])

    def test_epub(self):
        self.sample(".epub", {
            "mimetype": "application/epub+zip",
            "META-INF/container.xml": '<c><rootfile full-path="O/book.opf"/></c>',
            "O/book.opf": '<package><manifest><item id="a" href="a.xhtml" media-type="application/xhtml+xml"/><item id="b" href="b.xhtml" media-type="application/xhtml+xml"/></manifest><spine><itemref idref="b"/><itemref idref="a"/></spine></package>',
            "O/a.xhtml": "<p>A</p>", "O/b.xhtml": "<p>B</p>"}, ["B", "A"])

    def test_invalidos(self):
        for name, data in [("a.txt", b"\xff"), ("a.doc", b"T"), ("a.docx", b"bad"),
                           ("a.xhtml", b'<!DOCTYPE a [<!ENTITY x "y">]><a>&x;</a>')]:
            path = self.base / name
            path.write_bytes(data)
            self.call(path, ok=False)
        with ZipFile(self.base / "a.docx", "w") as book:
            book.writestr("../unsafe", "bad")
        self.call(self.base / "a.docx", ok=False)
