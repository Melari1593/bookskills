"""Carbon accounting; source attribution requires validated tracing."""
def balance(initial, residual, co2_carbon, biomass, metabolites):
    if initial <= 0 or min(residual, co2_carbon, biomass, metabolites)<0:
        raise ValueError("Invalid carbon masses")
    total = residual + co2_carbon + biomass + metabolites
    return {"closure_percent":100*total/initial,"unaccounted":initial-total,"mineralization_percent":100*co2_carbon/initial}
