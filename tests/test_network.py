"""Exercise Metro's line/station distinction using examples from the feed."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "custom_components/metro_santiago"))
from network import parse_network


class NetworkTests(unittest.TestCase):
    def test_interchange_and_independent_states(self):
        lines = {}
        for line, code in (("l1", "LH"), ("l2", "HE")):
            lines[line] = {
                "estado": "1", "mensaje_app": "Línea disponible", "mensaje": "",
                "estaciones": [{
                    "nombre": f"Los Héroes {line.upper()}", "codigo": code, "estado": "2",
                    "descripcion": "Estación Temporalmente Cerrada",
                    "descripcion_app": "Cierre temporal",
                    "combinacion": "L2" if line == "l1" else "L1",
                }],
            }
        lines["l1"]["estaciones"][0]["detalle_extra"] = {"aviso": ""}
        result = parse_network(lines)
        self.assertEqual(len(result), 4)
        self.assertEqual(result["L1", ""].state, 1)
        self.assertEqual(result["L1", "LH"].state, 2)
        self.assertEqual(result["L2", "HE"].state, 2)

        for raw_line, row in lines.items():
            line = raw_line.upper()
            for item, key in [(row, ""), (row["estaciones"][0], row["estaciones"][0]["codigo"])]:
                expected = dict(item, linea=line)
                del expected["estado"]
                self.assertEqual(result[line, key].attributes, expected)

    def test_long_notice_and_unfamiliar_code(self):
        notice = "Aviso " * 100
        line = {"estado": 17, "mensaje_app": notice, "estaciones": []}
        item = parse_network({"l4a": line})["L4A", ""]
        self.assertEqual(item.state, 17)
        self.assertEqual(item.attributes["mensaje_app"], notice)

    def test_invalid_codes(self):
        for value in ("cerrada", "", None, True, 1.5):
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_network({"l1": {"estado": value, "estaciones": []}})

    def test_invalid(self):
        for payload in ({}, [], {"l1": {}}, {"l1": {"estado": "1", "estaciones": [{}]}}):
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                parse_network(payload)
