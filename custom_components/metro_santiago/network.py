"""Parse a complete Metro de Santiago network snapshot."""
import re
from dataclasses import dataclass


@dataclass
class Reading:
    name: str
    state: int
    attributes: dict


def required(row, field):
    value = row.get(field)
    if isinstance(value, bool) or not isinstance(value, (str, int)) or not str(value).strip():
        raise ValueError(f"Campo ausente o inválido: {field}")
    return str(value).strip()


def reading(row, line, name):
    state = int(required(row, "estado"))
    attributes = {key: value for key, value in row.items() if key != "estado"}
    attributes.setdefault("linea", line)
    return Reading(name, state, attributes)


def parse_network(payload):
    if not isinstance(payload, dict):
        raise ValueError("Se esperaba un objeto de líneas")
    result = {}
    for raw_line, row in payload.items():
        if not re.fullmatch(r"l[0-9]+[a-z]*", raw_line, re.I):
            continue
        line = raw_line.upper()
        if not isinstance(row, dict) or not isinstance(row.get("estaciones"), list):
            raise ValueError(f"Lista de estaciones inválida en {line}")
        key = (line, "")
        if key in result:
            raise ValueError(f"Línea duplicada: {line}")
        result[key] = reading(row, line, f"Línea {line[1:]}")
        for station in row["estaciones"]:
            if not isinstance(station, dict):
                raise ValueError(f"Estación inválida en {line}")
            name = required(station, "nombre")
            key = (line, required(station, "codigo").upper())
            if key in result:
                raise ValueError(f"Código duplicado en {line}: {key[1]}")
            result[key] = reading(station, line, name)
    if not result:
        raise ValueError("La respuesta no contiene líneas")
    return result
