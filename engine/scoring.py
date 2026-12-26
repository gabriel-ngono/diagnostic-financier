def score_failure(impact: int, probability: int, urgency: int, scope: int, difficulty: int) -> int:
    vals = [max(0, min(100, int(x))) for x in [impact, probability, urgency, scope, difficulty]]
    i, p, u, e, d = vals
    return round(.30*i + .25*p + .20*u + .15*e + .10*d)

def severity(score: int) -> str:
    if score >= 80: return "CRITIQUE"
    if score >= 60: return "ÉLEVÉE"
    if score >= 40: return "SIGNIFICATIVE"
    if score >= 20: return "MODÉRÉE"
    return "FAIBLE"
