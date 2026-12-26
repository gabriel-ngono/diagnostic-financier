import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "web"))

import generer  # noqa: E402
from engine import service  # noqa: E402


def test_what_the_site_shows_comes_from_the_current_engine():
    src = generer.SITE / "src"
    assert (src / "exemples.json").read_text(encoding="utf-8") == generer.as_json(generer.examples())
    assert (src / "catalogue.json").read_text(encoding="utf-8") == generer.as_json(service.catalogue())


def test_the_sample_document_has_exactly_three_errors_and_enough_figures():
    read = service.read_document("exemple.pdf", (generer.SITE / "public" / "exemple.pdf").read_bytes())
    both = service.compare_documents([read])
    assert [f["message"].split(" »")[0] for f in both["findings"]] == \
        ["« Total des investissements", "« Prêt bancaire", "« Résultat d'exploitation"]
    entered = {f["field"]: f["amount"] for f in both["figures"]}
    result = service.diagnose(["exemple.pdf"], entered, both["findings"])
    assert len(result["indicators"]) >= 9 and result["alerts"]
