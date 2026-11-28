import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from asistente import SYSTEM, AsistenteError, construir_mensajes, generar, inferir_intencion, responder


class AsistenteTest(unittest.TestCase):
    def test_seleccion_bilingue_y_ambiguedad(self):
        for question, expected in (
            ("¿DÓNDE está mi pedido?", "track_order"),
            ("Where is my order?", "track_order"),
            ("¿Puedo pedir un reembolso?", "check_refund_policy"),
            ("Quiero cancelar y pedir un reembolso, no sé qué hacer", "get_refund"),
            ("Quiero cancelar y quiero hacer un reembolso.", None),
            ("¿Ya quedó lo de ayer?", None),
        ):
            with self.subTest(question=question):
                self.assertEqual(inferir_intencion(question), expected)

    def test_contexto_solo_cambia_mensaje_de_sistema(self):
        question = "¿Qué hago?"
        example = {"instruction": "An example", "response": "An answer"}
        baseline = construir_mensajes(question, [])
        enriched = construir_mensajes(question, [example])
        self.assertEqual(baseline[1], enriched[1])
        self.assertEqual(enriched[0]["content"].split("\n\n")[0], SYSTEM)
        self.assertIn("An example", enriched[0]["content"])
        self.assertIn("An answer", enriched[0]["content"])
        self.assertEqual(
            enriched[0]["content"].split("\n\n")[-1],
            baseline[0]["content"].split("\n\n")[-1],
        )

    @patch("asistente.cargar_ejemplos")
    @patch("asistente.generar", return_value=("Respuesta", "qwen"))
    def test_comparacion_sin_bitext_no_requiere_indice(self, generate, load):
        result = responder("¿Dónde está mi pedido?", usar_bitext=False)
        self.assertEqual(result.ejemplos, [])
        self.assertEqual(result.respuesta, "Respuesta")
        load.assert_not_called()
        generate.assert_called_once_with(construir_mensajes("¿Dónde está mi pedido?", []))

    @patch("asistente.urlopen")
    def test_mensajes_de_error_de_ollama(self, open_url):
        open_url.side_effect = URLError("conexión rechazada")
        with self.assertRaisesRegex(AsistenteError, "Ollama no respondió"):
            generar([])
        open_url.side_effect = HTTPError("local", 404, "not found", {}, None)
        with self.assertRaisesRegex(AsistenteError, "ollama pull"):
            generar([])

    def test_rechaza_consulta_vacia(self):
        with self.assertRaisesRegex(AsistenteError, "Escribe una consulta"):
            responder(" ")


if __name__ == "__main__":
    unittest.main()
