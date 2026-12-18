"""Exercita a fila com achados sintéticos."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "tools/fila.py"


class QueueTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "events.json"
        self.a = dict(id="A", unidade="1", passagem="p. 1", evidencia="2 vs 3",
                      tipo="quantidade", estado="aberta", gravidade="media")
        self.b = dict(self.a, id="B", tipo="omissao", gravidade="baixa")

    def check_log(self, events, code):
        raw = json.dumps(dict(schema=1, eventos=events)).encode()
        self.path.write_bytes(raw)
        run = subprocess.run([sys.executable, "-I", "-B", "-S", str(SCRIPT), str(self.path)],
                             capture_output=True)
        self.assertEqual(self.path.read_bytes(), raw)
        self.assertEqual(run.returncode, code, run.stderr)
        if code == 2:
            self.assertFalse(run.stdout)
            self.assertNotIn(b"2 vs 3", run.stderr)
        else:
            return json.loads(run.stdout)

    def test_prioridade(self):
        c = dict(self.a, id="C", unidade="2", gravidade="critica")
        data = self.check_log([self.a, self.b, c], 1)
        self.assertEqual(data["bloqueios"], 2)
        self.assertEqual(data["unidades"][1]["achados"], [self.b, self.a])

    def test_historico(self):
        closed = dict(self.b, estado="resolvida", justificativa="OK")
        again = dict(closed, estado="reaberta", evidencia="v2")
        self.assertEqual(self.check_log([self.b, closed], 0)["unidades"], [])
        self.assertEqual(self.check_log([self.b, closed, again], 1)["unidades"][0]["achados"], [again])
        for rows in ([closed], [self.b, self.b], [self.b, again], [self.b, dict(closed, unidade="2")],
                     [self.b, dict(closed, justificativa=" ")], [dict(self.a, tipo="x")], [None]):
            self.check_log(rows, 2)
