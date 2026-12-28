"""Compare ce que l'application trouve à ce qui est attendu."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1]))

from engine.checks import check_calculations  # noqa: E402
from engine.extractor import extract_document  # noqa: E402


def measure(name: str, expected: dict) -> dict:
    result = extract_document(name, (HERE / name).read_bytes())
    values = {r["field"]: r["value"] for r in result["extracted_values"]}
    messages = [f["message"] for f in check_calculations(result["lines"], name)]
    missed_values = {k: (v, values.get(k)) for k, v in expected["values"].items() if values.get(k) != v}
    # Une donnée lue en plus compte aussi : soit elle est juste et notée dans « also_read », soit c'est une erreur de lecture.
    noted = {**expected["values"], **expected.get("also_read", {})}
    extra_values = {k: v for k, v in values.items() if noted.get(k) != v and k not in missed_values}
    # Un message ne peut servir qu'à une seule erreur placée : tout message en trop est une fausse alerte.
    missed_errors, false_alarms = [], list(messages)
    for error in expected["errors"]:
        hit = next((m for m in false_alarms if error.lower() in m.lower()), None)
        if hit is None:
            missed_errors.append(error)
        else:
            false_alarms.remove(hit)
    return {"missed_values": missed_values, "extra_values": extra_values, "missed_errors": missed_errors,
            "false_alarms": false_alarms}


def load(name: str = "attendus.json") -> dict:
    return json.loads((HERE / name).read_text(encoding="utf-8"))


if __name__ == "__main__":
    totals = [0, 0, 0, 0, 0]
    for name, expected in load(*sys.argv[1:]).items():
        r = measure(name, expected)
        totals[0] += len(expected["values"]) - len(r["missed_values"])
        totals[1] += len(expected["values"])
        totals[2] += len(expected["errors"]) - len(r["missed_errors"])
        totals[3] += len(expected["errors"])
        totals[4] += len(r["false_alarms"])
        ok = not any(r.values())
        print(("OK    " if ok else "RATÉ  ") + name, "" if ok else {k: v for k, v in r.items() if v})
    print(f"Données lues {totals[0]}/{totals[1]} · erreurs trouvées {totals[2]}/{totals[3]} · fausses alertes {totals[4]}")
