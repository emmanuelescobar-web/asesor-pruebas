"""Pruebas offline de la lógica del agente (no llaman a OpenAI).
Ejecutar: python -m unittest discover tests
"""
import sys, unittest
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import agent


class ClienteFalso:
    def __init__(self, texto="", exc=None, status="completed"):
        self.texto, self.exc, self.status, self.llamadas = texto, exc, status, []
        self.responses = self

    def create(self, **kw):
        self.llamadas.append(kw)
        if self.exc:
            raise self.exc
        return SimpleNamespace(output_text=self.texto, status=self.status,
                               usage=SimpleNamespace(input_tokens=900, output_tokens=200))


class RateLimitError(Exception):
    pass


class APIConnectionError(Exception):
    pass


class TestValidacion(unittest.TestCase):
    def test_vacia(self):
        self.assertFalse(agent.validar_entrada("   ").ok)
        self.assertFalse(agent.validar_entrada(None).ok)

    def test_larga(self):
        self.assertFalse(agent.validar_entrada("a" * 3000).ok)

    def test_datos_personales(self):
        self.assertFalse(agent.validar_entrada("escríbele a ana@udem.edu").ok)
        self.assertFalse(agent.validar_entrada("mi cel 81 1234 5678 90").ok)

    def test_valida(self):
        self.assertTrue(agent.validar_entrada("Comparo 2 grupos de 30 con medias").ok)


class TestConsulta(unittest.TestCase):
    def test_respuesta_y_etiqueta(self):
        c = ClienteFalso("RECOMENDACIÓN\n**Prueba recomendada:** t de Welch")
        r = agent.consultar(c, [{"role": "user", "content": "x"}])
        self.assertTrue(r.ok)
        self.assertEqual(r.etiqueta, "RECOMENDACIÓN")
        kw = c.llamadas[0]
        self.assertEqual(kw["model"], agent.MODELO_POR_DEFECTO)
        self.assertIn("Reglas de referencia", kw["instructions"])
        self.assertFalse(kw["store"])

    def test_historial_recortado(self):
        c = ClienteFalso("NECESITO ACLARAR\n1. ¿...?")
        hist = [{"role": "user", "content": str(i)} for i in range(20)]
        agent.consultar(c, hist)
        self.assertEqual(len(c.llamadas[0]["input"]), agent.MAX_TURNOS_HISTORIAL)

    def test_errores_comprensibles(self):
        r = agent.consultar(ClienteFalso(exc=RateLimitError()), [{"role": "user", "content": "x"}])
        self.assertFalse(r.ok)
        self.assertIn("límite", r.texto)
        r = agent.consultar(ClienteFalso(exc=APIConnectionError()), [{"role": "user", "content": "x"}])
        self.assertIn("conectar", r.texto)

    def test_respuesta_vacia(self):
        r = agent.consultar(ClienteFalso("", status="incomplete"), [{"role": "user", "content": "x"}])
        self.assertFalse(r.ok)
        self.assertIn("tokens", r.texto)

    def test_sin_formato(self):
        r = agent.consultar(ClienteFalso("Hola"), [{"role": "user", "content": "x"}])
        self.assertIsNone(r.etiqueta)


class TestSeguridad(unittest.TestCase):
    def test_sin_claves_en_codigo(self):
        raiz = Path(__file__).resolve().parents[1]
        for f in raiz.rglob("*.py"):
            self.assertNotIn("sk-", f.read_text(encoding="utf-8").replace('"sk-"', ""), f.name)


if __name__ == "__main__":
    unittest.main()
