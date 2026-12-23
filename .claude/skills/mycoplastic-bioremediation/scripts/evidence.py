"""Conservative evidence classification; no sequence optimization."""
def classify(record):
    if not record.get("primary_verified") or not record.get("controls"):
        return "U"
    if record.get("polymer_carbon_traced_to_co2"):
        return "A"
    if record.get("molecular_weight_reduction"):
        return "B"
    if record.get("chemical_change") or record.get("mass_loss"):
        return "C"
    if record.get("colonization"):
        return "D"
    return "U"
def rank_key(record):
    return ({"A":4,"B":3,"C":2,"D":1,"U":0}[classify(record)], bool(record.get("exact_polymer_match")), bool(record.get("replicated")))
