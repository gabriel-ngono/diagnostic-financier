def build_action_plan(failures: list[dict]) -> list[dict]:
    actions = []
    for idx, f in enumerate(failures, 1):
        for rec in f.get("recommendations", []):
            actions.append({
                "action_id": f"ACT-{idx:03d}-{len(actions)+1:03d}",
                "priority": f["severity"],
                "failure": f["title"],
                "action": rec,
                "owner": "À désigner",
                "deadline": "À planifier",
                "kpi": "À définir selon l'action",
                "status": "À faire"
            })
    return actions
