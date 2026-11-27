"""Genera el panel y los resultados de Madrid Road Safety Analytics."""
import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from modelo import evaluate
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
YEARS = (2023, 2024, 2025)
URLS = dict(zip(YEARS, ["https://datos.madrid.es/dataset/300228-0-accidentes-trafico-detalle/resource/300228-3-accidentes-trafico-detalle-csv/download/300228-3-accidentes-trafico-detalle-csv.csv","https://datos.madrid.es/dataset/300228-0-accidentes-trafico-detalle/resource/300228-2-accidentes-trafico-detalle-csv/download/300228-2-accidentes-trafico-detalle-csv.csv","https://datos.madrid.es/dataset/300228-0-accidentes-trafico-detalle/resource/300228-1-accidentes-trafico-detalle-csv/download/accidentes_trafico_policia_2025.csv"]))
SOURCE = "https://datos.madrid.es/dataset/300228-0-accidentes-trafico-detalle"
CELL = 500
WEIGHT = 0.4


def download():
    folder = ROOT / "data"
    folder.mkdir(exist_ok=True)
    for year, url in URLS.items():
        target = folder / f"{year}.csv"
        if not target.exists():
            with urlopen(url, timeout=90) as response:
                content = response.read()
            if not content.startswith((b"num_expediente;", b"\xef\xbb\xbfnum_expediente;")):
                raise ValueError(f"Respuesta inesperada para {year}")
            temporary = target.with_suffix(".part")
            temporary.write_bytes(content)
            temporary.replace(target)


def clean(value):
    value = " ".join((value or "").split())
    return "" if value.upper() in {"NULL", "NAN"} else value


def coordinates(row):
    try:
        x, y = (float(clean(row[f"coordenada_{axis}_utm"]).replace(",", "."))
                for axis in ("x", "y"))
    except ValueError:
        return None
    return (x, y) if 420000 <= x <= 470000 and 4450000 <= y <= 4510000 else None


def load():
    events = {}
    audit = Counter()
    for year in YEARS:
        path = ROOT / "data" / f"{year}.csv"
        with path.open(encoding="utf-8-sig", newline="") as source:
            for row in csv.DictReader(source, delimiter=";"):
                audit["filas"] += 1
                case = clean(row["num_expediente"])
                if not re.fullmatch(r"\d{4}S\d+", case):
                    raise ValueError(f"Expediente inválido en {path.name}: {case!r}")
                date = datetime.strptime(row["fecha"], "%d/%m/%Y").date()
                if date.year not in YEARS:
                    audit["filas_fuera_periodo"] += 1
                    continue
                audit["filas_en_otro_fichero"] += date.year != year
                audit["filas_prefijo_otro_anio"] += int(case[:4]) != date.year
                hour_text = clean(row["hora"])
                hour = datetime.strptime(hour_text, "%H:%M:%S").hour if hour_text else None
                district = clean(row["distrito"]).upper()
                point = coordinates(row)
                location = clean(row["localizacion"])
                fields = (date, hour, district, point, location)
                crash_type = clean(row["tipo_accidente"]) or "Sin informar"
                weather = clean(row["estado_meteorológico"]) or "Sin informar"
                event = events.setdefault(case, {
                    "fields": fields, "people": 0, "fatal": 0, "serious": 0,
                    "injured": 0, "unknown": 0, "blank": 0,
                    "roles": Counter(), "severe_roles": Counter(), "vehicles": set(),
                    "ages": Counter(), "severe_ages": Counter(),
                    "crash_type": crash_type, "weather": weather,
                })
                if event["fields"] != fields:
                    combined = []
                    for previous, current in zip(event["fields"], fields):
                        if previous not in (None, "") and current not in (None, "", previous):
                            raise ValueError(f"Datos de siniestro incompatibles en {case}")
                        combined.append(current if previous in (None, "") else previous)
                    event["fields"] = tuple(combined)
                raw_severity = clean(row["cod_lesividad"])
                severity = raw_severity.lstrip("0")
                if severity not in {"", "1", "2", "3", "4", "5", "6", "7", "14", "77"}:
                    raise ValueError(f"Código de lesividad inesperado: {raw_severity}")
                role = clean(row["tipo_persona"]) or "Sin informar"
                if role.startswith("Peatón"):
                    role = "Peatón"
                event["people"] += 1
                event["roles"][role] += 1
                age = clean(row["rango_edad"]) or "Sin informar"
                if age.casefold() in {"desconocido", "sin especificar"}:
                    age = "Sin informar"
                event["ages"][age] += 1
                event["fatal"] += severity == "4"
                event["serious"] += severity == "3"
                event["injured"] += severity in {"1", "2", "3", "5", "6", "7"}
                event["unknown"] += severity == "77"
                event["blank"] += not raw_severity
                if severity in {"3", "4"}:
                    event["severe_roles"][role] += 1
                    event["severe_ages"][age] += 1
                vehicle = clean(row["tipo_vehiculo"])
                if vehicle and vehicle != "Sin especificar":
                    event["vehicles"].add(vehicle)
    audit["sin_coordenadas"] = sum(e["fields"][3] is None for e in events.values())
    audit["sin_distrito"] = sum(not e["fields"][2] for e in events.values())
    audit["sin_hora"] = sum(e["fields"][1] is None for e in events.values())
    audit["lesividad_desconocida"] = sum(e["unknown"] for e in events.values())
    audit["lesividad_en_blanco"] = sum(e["blank"] for e in events.values())
    assert sum(e["people"] for e in events.values()) + audit["filas_fuera_periodo"] == audit["filas"]
    return list(events.values()), dict(audit)


def rank(groups, weight=WEIGHT):
    if not groups:
        return []
    max_count = max(count for count, _ in groups.values())
    max_severe = max(severe for _, severe in groups.values())
    result = []
    for zone, (count, severe) in groups.items():
        score = 100 * (weight * count / max_count
                       + (1 - weight) * (severe / max_severe if max_severe else 0))
        result.append((zone, count, severe, score))
    return sorted(result, key=lambda item: (-item[3], -item[2], -item[1], item[0]))


def summarize(events, years):
    districts = defaultdict(lambda: [0, 0])
    cells = defaultdict(lambda: [0, 0])
    locations = defaultdict(Counter)
    intersections = defaultdict(lambda: [0, 0])
    types = defaultdict(lambda: [0, 0])
    hours = defaultdict(lambda: [0, 0])
    ages, severe_ages = Counter(), Counter()
    months = {f"{year}-{month:02}": 0 for year in years for month in range(1, 13)}
    heat = [[0] * 24 for _ in range(7)]
    roles, severe_roles, vehicles, severe_vehicles = Counter(), Counter(), Counter(), Counter()
    kpi = dict.fromkeys(("accidents", "people", "serious", "fatal", "injured", "severe", "mapped"), 0)
    for event in events:
        date, hour, district, point, location = event["fields"]
        severe = int(bool(event["fatal"] or event["serious"]))
        kpi["accidents"] += 1
        types[event["crash_type"]][0] += 1
        types[event["crash_type"]][1] += severe
        ages.update(event["ages"])
        severe_ages.update(event["severe_ages"])
        if hour is not None:
            bucket = hour // 6 * 6
            label = f"{bucket:02}:00–{bucket + 5:02}:59"
            hours[label][0] += 1
            hours[label][1] += severe
        roads = sorted({road.strip().upper() for road in location.split(" / ")})
        if len(roads) == 2 and all(roads) and district:
            crossing = f'{" / ".join(roads)} ({district})'
            intersections[crossing][0] += 1
            intersections[crossing][1] += severe
        kpi["severe"] += severe
        for key in ("people", "serious", "fatal", "injured"):
            kpi[key] += event[key]
        months[date.strftime("%Y-%m")] += 1
        if hour is not None:
            heat[date.weekday()][hour] += 1
        roles.update(event["roles"])
        severe_roles.update(event["severe_roles"])
        vehicles.update(event["vehicles"])
        if severe:
            severe_vehicles.update(event["vehicles"])
        if district:
            districts[district][0] += 1
            districts[district][1] += severe
        if point:
            kpi["mapped"] += 1
            cell = tuple(int(value // CELL) * CELL for value in point)
            cells[cell][0] += 1
            cells[cell][1] += severe
            if location:
                locations[cell][location] += 1
    return {
        "kpi": kpi, "months": list(months.items()), "heat": heat,
        "districts": rank(districts),
        "intersections": rank(intersections),
        "types": sorted(([name, *counts] for name, counts in types.items()), key=lambda row: (-row[1], row[0])),
        "hours": [[name, *counts] for name, counts in sorted(hours.items())],
        "ages": [[name, count, severe_ages[name]] for name, count in ages.items()],
        "sensitivity": {str(w): [row[0] for row in rank(districts, w)[:5]] for w in (0.2, 0.4, 0.6)},
        "cells": [[*cell, n, s, score, next(iter(locations[cell].most_common(1)), ("", 0))[0]]
                  for cell, n, s, score in rank(cells)],
        "roles": [[name, count, severe_roles[name]] for name, count in roles.most_common()],
        "vehicles": [[name, count, severe_vehicles[name]] for name, count in vehicles.most_common()],
    }


def analyze():
    events, audit = load()
    periods = {"Todos": summarize(events, YEARS)}
    for year in YEARS:
        periods[str(year)] = summarize([event for event in events if event["fields"][0].year == year], [year])
    assert sum(periods[str(year)]["kpi"]["accidents"] for year in YEARS) == len(events)
    for period in periods.values():
        kpi = period["kpi"]
        assert sum(count for _, count in period["months"]) == kpi["accidents"]
        assert sum(cell[2] for cell in period["cells"]) == kpi["mapped"]
        assert sum(row[1] for row in period["roles"]) == kpi["people"]
        assert sum(row[2] for row in period["roles"]) == kpi["serious"] + kpi["fatal"]
    return periods, audit, evaluate(events)


def write_results(periods, audit, model):
    payload = json.dumps({"periods": periods, "audit": audit, "model": model}, ensure_ascii=False).replace("<", "\\u003c")
    template = (ROOT / "panel_template.html").read_text(encoding="utf-8")
    (ROOT / "panel.html").write_text(template.replace("/* DATA */", payload), encoding="utf-8")
    for filename, header, key in [
        ("ranking_distritos.csv", ("periodo", "puesto", "distrito", "siniestros", "siniestros_graves_o_mortales", "prioridad"), "districts"),
        ("ranking_intersecciones.csv", ("periodo", "puesto", "interseccion", "siniestros", "siniestros_graves_o_mortales", "prioridad"), "intersections"),
        ("ranking_celdas.csv", ("periodo", "puesto", "utm_x", "utm_y", "siniestros", "siniestros_graves_o_mortales", "prioridad", "localizacion_mas_frecuente"), "cells"),
    ]:
        with (ROOT / filename).open("w", encoding="utf-8-sig", newline="") as target:
            writer = csv.writer(target, delimiter=";")
            writer.writerow(header)
            for name, period in periods.items():
                for position, row in enumerate(period[key], 1):
                    writer.writerow([name, position, *(f"{v:.4f}".replace(".", ",") if isinstance(v, float) else v for v in row)])
    (ROOT / "resultados.json").write_text(json.dumps({"periods": periods, "audit": audit, "model": model}, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="Usa los CSV ya descargados")
    args = parser.parse_args()
    if not args.offline:
        download()
    write_results(*analyze())
    print(f"Resultados generados en {ROOT}")

