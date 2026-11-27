"""Modelo categórico de gravedad con validación temporal."""
from collections import Counter, defaultdict
from itertools import groupby
from math import exp, log

FEATURES = ("Tipo de siniestro", "Distrito", "Franja horaria", "Día", "Meteorología")


def features(event):
    date, hour, district, _, _ = event["fields"]
    start = hour // 6 * 6 if hour is not None else None
    return (
        event["crash_type"], district or "Sin informar",
        f"{start:02}:00–{start + 5:02}:59" if start is not None else "Sin informar",
        "Fin de semana" if date.weekday() >= 5 else "Laborable (lunes a viernes)",
        event["weather"],
    )


def metrics(scores, labels):
    positives = sum(labels)
    negatives = len(labels) - positives
    tp = fp = auc = ap = 0
    pairs = sorted(zip(scores, labels), reverse=True)
    for _, group in groupby(pairs, key=lambda row: row[0]):
        tied = [label for _, label in group]
        old_tp, old_fp = tp, fp
        tp += sum(tied)
        fp += len(tied) - sum(tied)
        auc += (fp - old_fp) * (tp + old_tp) / (2 * positives * negatives)
        ap += (tp - old_tp) / positives * tp / (tp + fp)
    brier = sum((score - label) ** 2 for score, label in pairs) / len(pairs)
    return {"auc": auc, "ap": ap, "brier": brier}


def evaluate(events):
    """Entrena con 2023–2024 y reserva 2025 como prueba final."""
    rows = [(event["fields"][0].year, features(event),
             int(bool(event["serious"] or event["fatal"]))) for event in events]
    train = [(x, y) for year, x, y in rows if year < 2025]
    test = [(x, y) for year, x, y in rows if year == 2025]
    positive = sum(y for _, y in train)
    negative = len(train) - positive
    prevalence = positive / len(train)
    prior = log(positive / negative)
    tables = []
    for position, label in enumerate(FEATURES):
        counts = defaultdict(lambda: Counter())
        for x, y in train:
            counts[x[position]][y] += 1
        size = len(counts) + 1

        def weight(count):
            return log((count[1] + 1) / (positive + size)) - log((count[0] + 1) / (negative + size))

        tables.append({"label": label, "values": {key: weight(counts[key]) for key in sorted(counts)},
                       "fallback": weight(Counter()), "default": max(counts, key=lambda key: sum(counts[key].values()))})
    scores = []
    labels = []
    for values, label in test:
        odds = prior + sum(table["values"].get(value, table["fallback"]) for table, value in zip(tables, values))
        scores.append(1 / (1 + exp(-odds)))
        labels.append(label)
    return {
        "train": len(train), "test": len(test), "positives": sum(labels),
        "prior": prior, "features": tables, "metrics": metrics(scores, labels),
        "baseline": metrics([prevalence] * len(test), labels),
    }
