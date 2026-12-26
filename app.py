from __future__ import annotations
import json
import pandas as pd
import streamlit as st
from engine.extractor import extract_document, select_values
from engine.labels import FIELD_LABELS as labels
from engine import presentation as text
from engine.checks import check_calculations
from engine.normalizer import parse_number
from engine.calculations import calculate_indicators
from engine.validations import validate_data
from engine.detection import detect_failures
from engine.recommendations import build_action_plan
from engine.reporting import build_report
from database.storage import init_db, save_analysis, list_analyses
from database.remote import ONLINE, send_summary

st.set_page_config(page_title="Vérifiez votre business plan", page_icon="✅", layout="centered")
init_db()

st.title("Vérifiez votre business plan avant de le présenter à la banque")
st.write("Déposez votre document : l'outil refait les calculs, montre les chiffres qui se contredisent "
         "et indique la page à corriger.")
st.caption("Il ne juge pas vos hypothèses (prix, rendements, marché) : faites-les relire par une personne du métier.")

with st.sidebar:
    if ONLINE:
        st.info("Vos documents restent sur votre appareil. Si vous lancez l'analyse des ratios, les indicateurs et les alertes (sans fichiers ni noms) sont transmis à l'administrateur du site.")
    else:
        st.info("Version locale : les documents sont traités sur cet ordinateur.")
    st.subheader("Analyses enregistrées")
    history = list_analyses()
    if history:
        for item in history[:8]:
            st.caption(f"#{item[0]} · {item[2]} · {item[1][:10]}")
    else:
        st.caption("Aucune analyse enregistrée.")

st.markdown("### 1. Déposez votre document")
uploads = st.file_uploader(
    "Business plan, budget ou bilan",
    type=["pdf", "docx", "xlsx", "xlsm", "csv", "txt", "md"],
    accept_multiple_files=True
)
st.caption("Formats acceptés : PDF, Word, Excel, CSV et texte. Les PDF scannés nécessitent une couche OCR additionnelle dans cette version.")

defaults = {
    "revenue": None, "revenue_previous": None, "gross_profit": None,
    "operating_income": None, "ebitda": None, "net_income": None,
    "total_assets": None, "equity": None, "financial_debt": None,
    "current_assets": None, "inventory": None, "current_liabilities": None,
    "cash": None, "receivables": None, "payables": None,
    "interest_expense": None, "stable_resources": None, "fixed_assets": None,
    "short_term_financial_debt": None,
    "average_equity": None,
    "average_total_assets": None
}

results = []
extracted_rows = []
checks = []
if uploads:
    st.markdown("### 2. Ce qu'il faut corriger")
    for up in uploads:
        try:
            result = extract_document(up.name, up.getvalue())
        except ModuleNotFoundError:
            st.error("Le lecteur de documents ne s'est pas chargé (connexion internet interrompue). "
                     "Rechargez la page avec Ctrl + F5, puis importez à nouveau le fichier.")
            continue
        except Exception as exc:
            st.error(f"Impossible de lire {up.name}. Vérifiez que le fichier s'ouvre et n'est pas protégé. Détail : {exc}")
            continue
        results.append(result)
        read = f"{result['pages']} page(s), " if result["pages"] else ""
        st.success(f"{up.name} : document lu en entier ({read}{result['line_count']} lignes).")
        if result["empty_pages"]:
            pages = ", ".join(str(n) for n in result["empty_pages"])
            st.warning(f"Page(s) {pages} non lue(s) : ce sont des images (document scanné). "
                       "Fournissez une version avec du texte sélectionnable ou saisissez les montants à la main.")

    extracted_rows, conflicts = select_values([c for r in results for c in r["candidates"]])
    checks = [f for r in results for f in check_calculations(r["lines"], r["filename"])]
    for conflict in conflicts:
        chosen = conflict["chosen"]
        others = " ; ".join(f"{text.amount(o['value'])} ({o['page']})" for o in conflict["others"])
        checks.append({
            "message": f"Le document se contredit sur « {labels[conflict['field']]} » : "
                       f"{text.amount(chosen['value'])} ({chosen['page']}) mais aussi {others}.",
            "where": chosen["page"], "source": chosen["source"]})
    if checks:
        st.write(f"**{len(checks)} point(s) à corriger avant de présenter le document.**")
        for finding in checks:
            st.error(f"{finding['message']}  \n_{finding['where']}_")
    elif results:
        st.info("Aucune erreur repérée dans les totaux, pourcentages et formules qui ont pu être vérifiés. "
                "Cela ne prouve pas que le document est juste.")

    if extracted_rows:
        st.markdown("#### Chiffres reconnus")
        st.dataframe(pd.DataFrame([
            {"Donnée": labels[r["field"]], "Montant": text.amount(r["value"]), "Trouvé dans": f"{r['source']}, {r['page']}"}
            for r in extracted_rows if r["field"] in labels
        ]), use_container_width=True, hide_index=True)

    amounts = [a for r in results for a in r["amounts"]]
    if amounts:
        with st.expander(f"Tous les montants repérés dans le document ({len(amounts)} lignes)"):
            st.dataframe(pd.DataFrame([
                {"Rubrique": a["label"], "Montant(s)": "  |  ".join(text.amount(v) for v in a["values"]), "Emplacement": a["page"]}
                for a in amounts
            ]), use_container_width=True, hide_index=True)
    if results:
        with st.expander("Voir tout le texte lu"):
            st.text_area("Contenu du document", "\n\n".join(r["text"] for r in results), height=300)

def make_report(values):
    indicators = calculate_indicators(values)
    failures = detect_failures(values, indicators)
    report = build_report([u.name for u in uploads or []], values, indicators, validate_data(values),
                          failures, build_action_plan(failures))
    report["calculation_checks"] = checks
    return report


DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
auto_values = {r["field"]: r["value"] for r in extracted_rows if r["field"] in defaults}

# Un champ déjà affiché ignore son paramètre value : on écrit dans session_state
# quand les documents changent, pour ne pas écraser ensuite les corrections.
signature = tuple((up.name, up.size) for up in uploads or [])
if signature != st.session_state.get("fde_uploads", ()):
    for key in st.session_state.get("fde_auto", []):
        st.session_state[f"v_{key}"] = ""
    for key, value in auto_values.items():
        st.session_state[f"v_{key}"] = text.amount(value)
    st.session_state["fde_uploads"] = signature
    st.session_state["fde_auto"] = list(auto_values)

if results:
    st.download_button(
        "Télécharger la liste des corrections (Word)",
        text.word_report(make_report({key: auto_values.get(key) for key in defaults})),
        file_name="corrections_business_plan.docx", mime=DOCX, type="primary", key="corrections")

st.markdown("### 3. Aller plus loin : les ratios financiers")
st.write("Surtout utile si votre document contient un bilan. Vérifiez les montants proposés et complétez "
         "ceux que vous connaissez, dans une même devise et une même unité.")

with st.form("financial_data"):
    cols = st.columns(3)
    values = {}
    for idx, key in enumerate(defaults):
        with cols[idx % 3]:
            # Une chaîne vide représente une donnée absente ; "0" reste une vraie valeur nulle.
            entered = st.text_input(
                labels[key],
                key=f"v_{key}",
                help="Laisser vide si la donnée est inconnue. Saisir 0 si sa valeur comptable est réellement nulle."
            )
            values[key] = parse_number(entered)
    submitted = st.form_submit_button("Calculer les ratios", type="primary", use_container_width=True)

if submitted:
    report = make_report(values)
    st.session_state["fde_report"] = report
    label = ", ".join([u.name for u in uploads]) if uploads else "Analyse saisie manuellement"
    st.session_state["fde_report_id"] = save_analysis(label[:250], report)
    send_summary(report)

report = st.session_state.get("fde_report")
if report:
    st.markdown("---")
    st.markdown("## Résultats des ratios")
    failures = text.alerts(report)
    st.info(text.summary(report))
    c1, c2, c3 = st.columns(3)
    c1.metric("Indicateurs calculés", len(text.computed(report)))
    c2.metric("Alertes", len(failures))
    c3.metric("Alertes critiques", sum(x["severity"] == "CRITIQUE" for x in failures))

    if text.computed(report):
        st.markdown("### Indicateurs financiers")
        st.table(pd.DataFrame(text.computed(report)).set_index("Indicateur"))

    st.markdown("### Alertes")
    if failures:
        for f in failures:
            with st.expander(f"{f['title']} · gravité {f['severity'].lower()}", expanded=True):
                st.write(f["detail"])
                for line in text.evidence_lines(f):
                    st.write("•", line)
    else:
        st.success("Aucune alerte avec les données disponibles. Cela ne prouve pas l'absence de risque.")

    if text.recommendations(report):
        st.markdown("### Actions conseillées")
        for rec in text.recommendations(report):
            st.write("•", rec)

    for finding in report["validation_findings"]:
        if finding["type"] != "DATA_MISSING":
            st.warning(f"{finding['title']}. {finding['detail']}")

    if text.missing_data(report):
        st.markdown("### Ce qui manque pour aller plus loin")
        st.write("Données non trouvées : " + ", ".join(text.missing_data(report)).lower() + ".")
    if text.not_computed(report):
        with st.expander(f"Indicateurs non calculés ({len(text.not_computed(report))})"):
            for line in text.not_computed(report):
                st.write("•", line)

    st.markdown("### Télécharger le rapport complet")
    st.download_button(
        "Télécharger le rapport (Word)", text.word_report(report), file_name="diagnostic_financier.docx",
        mime=DOCX)
    st.caption(f"Analyse enregistrée localement · Référence #{st.session_state.get('fde_report_id', '—')}")

st.markdown("---")
st.caption("Version 1.6 · Aide à la relecture : elle ne remplace ni un expert-comptable ni l'avis de la banque.")
