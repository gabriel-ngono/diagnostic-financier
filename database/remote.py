"""Version en ligne uniquement : transmet à l'administrateur un résumé du diagnostic."""
import json

try:  # Ces modules n'existent que dans le navigateur.
    import js
    from pyodide.ffi import to_js
except ImportError:
    js = None

ONLINE = js is not None


def summary(report: dict) -> dict:
    """Indicateurs et alertes seulement : ni fichiers, ni noms, ni montants saisis."""
    return {
        "indicators": [
            {"name": i["name"], "value": i["value"], "unit": i["unit"]}
            for i in report["indicators"] if i["value"] is not None
        ],
        "failures": [
            {"title": f["title"], "severity": f["severity"], "category": f["category"], "score": f["criticality_score"]}
            for f in report["failures"]
        ],
    }


def send_summary(report: dict) -> None:
    if not ONLINE:
        return
    options = {
        "method": "POST",
        "headers": {"content-type": "application/json"},
        "body": json.dumps(summary(report), ensure_ascii=False),
    }
    # Envoi sans attente : un échec ne doit pas bloquer le diagnostic.
    js.fetch(js.location.origin + "/api/analyses", to_js(options, dict_converter=js.Object.fromEntries))
