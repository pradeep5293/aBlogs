import re
from typing import Dict, Any

_NUMBER = r"[\d,]+(?:\.\d+)?"
_CRORE_PATTERN = rf"₹\s*({_NUMBER})\s*crore"


def _find(pattern: str, text: str, flags=0) -> str:
    m = re.search(pattern, text, flags)
    return m.group(1).strip() if m else "Not available"


def extract_key_metrics(text: str) -> Dict[str, Any]:
    # Normalize whitespace for simpler regex
    clean = re.sub(r"[\u00A0\s]+", " ", text)

    metrics: Dict[str, Any] = {
        "consolidated": {
            "revenue": "Not available",
            "profit_after_tax": "Not available",
            "earnings_per_share": "Not available",
            "net_worth": "Not available",
            "debt_to_equity": "Not available",
            "market_capitalization": "Not available",
        },
        "segments": {
            "retail": {"revenue": "Not available", "ebitda": "Not available", "stores": None, "area_sqft": None},
            "digital_services": {"revenue": "Not available", "ebitda": "Not available", "subscribers": None, "data_traffic": None},
            "oil_to_chemicals": {"revenue": "Not available", "ebitda": "Not available", "throughput_mmt": None},
            "exploration_and_production": {"revenue": "Not available", "ebitda": "Not available", "gas_bcf": None, "oil_bbl": None},
        },
        "esg": {
            "energy_efficiency": "Not available",
            "afforestation": "Not available",
            "supply_chain": "Not available",
        },
    }

    # Top-level consolidated patterns (heuristic)
    # Revenue
    rev = _find(rf"(?:Consolidated )?Revenue[:\s]+₹?\s*({_NUMBER})\s*crore", clean, flags=re.I)
    if rev != "Not available":
        metrics["consolidated"]["revenue"] = f"₹{rev} crore"

    # Profit After Tax
    pat = _find(rf"(?:Profit After Tax|PAT)[:\s]+₹?\s*({_NUMBER})\s*crore", clean, flags=re.I)
    if pat != "Not available":
        metrics["consolidated"]["profit_after_tax"] = f"₹{pat} crore"

    # EPS
    eps = _find(r"(?:Earnings Per Share|EPS)[:\s]+(" + _NUMBER + ")", clean, flags=re.I)
    if eps != "Not available":
        metrics["consolidated"]["earnings_per_share"] = eps

    # Net worth
    nw = _find(rf"Net worth[:\s]+₹?\s*({_NUMBER})\s*crore", clean, flags=re.I)
    if nw != "Not available":
        metrics["consolidated"]["net_worth"] = f"₹{nw} crore"

    # Debt to equity
    dte = _find(r"Debt[\-\s]*to[\-\s]*equity(?: ratio)?[:\s]+(" + _NUMBER + ")", clean, flags=re.I)
    if dte != "Not available":
        metrics["consolidated"]["debt_to_equity"] = dte

    # Market capitalization
    mcap = _find(rf"Market capitalization[:\s]+₹?\s*({_NUMBER})\s*crore", clean, flags=re.I)
    if mcap != "Not available":
        metrics["consolidated"]["market_capitalization"] = f"₹{mcap} crore"

    # Segment: Retail
    retail_rev = _find(rf"Retail[^\n]*?Revenue[^₹]*₹?\s*({_NUMBER})\s*crore", clean, flags=re.I)
    if retail_rev != "Not available":
        metrics["segments"]["retail"]["revenue"] = f"₹{retail_rev} crore"
    retail_ebitda = _find(rf"Retail[^\n]*?(?:EBITDA|Earnings Before Interest, Taxes, Depreciation and Amortization)[^₹]*₹?\s*({_NUMBER})\s*crore", clean, flags=re.I)
    if retail_ebitda != "Not available":
        metrics["segments"]["retail"]["ebitda"] = f"₹{retail_ebitda} crore"
    stores = _find(r"(\d{1,3}(?:,\d{3})*)\s+stores", clean, flags=re.I)
    if stores != "Not available":
        metrics["segments"]["retail"]["stores"] = stores
    sqft = _find(r"(\d{1,3}(?:\.\d+)?\s*million)\s+square\s+feet", clean, flags=re.I)
    if sqft != "Not available":
        metrics["segments"]["retail"]["area_sqft"] = sqft

    # Segment: Digital Services (Reliance Jio)
    digital_rev = _find(rf"Digital Services|Jio[^\n]*?Revenue[^₹]*₹?\s*({_NUMBER})\s*crore", clean, flags=re.I)
    if digital_rev != "Not available":
        metrics["segments"]["digital_services"]["revenue"] = f"₹{digital_rev} crore"
    digital_ebitda = _find(rf"Digital Services|Jio[^\n]*?(?:EBITDA|Earnings Before Interest, Taxes, Depreciation and Amortization)[^₹]*₹?\s*({_NUMBER})\s*crore", clean, flags=re.I)
    if digital_ebitda != "Not available":
        metrics["segments"]["digital_services"]["ebitda"] = f"₹{digital_ebitda} crore"
    subs = _find(r"(\d{2,3}\.\d\s*million|\d{3,}\.?\d*\s*million|\d{3,}\.?\d*\s*subscribers|\d{3,}\.\d*\s*million\s*subscribers)", clean, flags=re.I)
    if subs != "Not available":
        metrics["segments"]["digital_services"]["subscribers"] = subs
    traffic = _find(r"(\d{1,4}\.\d\s*billion\s*GB|\d{1,4}\.\d\s*billion\s*Gigabytes)", clean, flags=re.I)
    if traffic != "Not available":
        metrics["segments"]["digital_services"]["data_traffic"] = traffic

    # Segment: Oil to Chemicals (O2C)
    o2c_rev = _find(rf"Oil to Chemicals|O2C[^\n]*?Revenue[^₹]*₹?\s*({_NUMBER})\s*crore", clean, flags=re.I)
    if o2c_rev != "Not available":
        metrics["segments"]["oil_to_chemicals"]["revenue"] = f"₹{o2c_rev} crore"
    o2c_ebitda = _find(rf"Oil to Chemicals|O2C[^\n]*?(?:EBITDA|Earnings Before Interest, Taxes, Depreciation and Amortization)[^₹]*₹?\s*({_NUMBER})\s*crore", clean, flags=re.I)
    if o2c_ebitda != "Not available":
        metrics["segments"]["oil_to_chemicals"]["ebitda"] = f"₹{o2c_ebitda} crore"
    throughput = _find(r"(\d{1,3}\.\d)\s*million\s*metric\s*tonnes", clean, flags=re.I)
    if throughput != "Not available":
        metrics["segments"]["oil_to_chemicals"]["throughput_mmt"] = throughput

    # Segment: Exploration and Production (E&P)
    ep_rev = _find(rf"Exploration and Production|E&P[^\n]*?Revenue[^₹]*₹?\s*({_NUMBER})\s*crore", clean, flags=re.I)
    if ep_rev != "Not available":
        metrics["segments"]["exploration_and_production"]["revenue"] = f"₹{ep_rev} crore"
    ep_ebitda = _find(rf"Exploration and Production|E&P[^\n]*?(?:EBITDA|Earnings Before Interest, Taxes, Depreciation and Amortization)[^₹]*₹?\s*({_NUMBER})\s*crore", clean, flags=re.I)
    if ep_ebitda != "Not available":
        metrics["segments"]["exploration_and_production"]["ebitda"] = f"₹{ep_ebitda} crore"
    gas = _find(r"(\d{2,3}\.?\d*)\s*billion\s*cubic\s*feet", clean, flags=re.I)
    if gas != "Not available":
        metrics["segments"]["exploration_and_production"]["gas_bcf"] = gas
    oil = _find(r"(\d{1,2}\.\d{2})\s*million\s*barrels", clean, flags=re.I)
    if oil != "Not available":
        metrics["segments"]["exploration_and_production"]["oil_bbl"] = oil

    # ESG snippets
    energy = _find(r"(\d+\.\d+\s*million\s*GJ\s*energy\s*savings|energy\s*savings\s*of\s*\d+\.\d+\s*million\s*GJ)", clean, flags=re.I)
    if energy != "Not available":
        metrics["esg"]["energy_efficiency"] = energy
    affor = _find(r"(\d+\.\d+\s*crore\s*saplings|over\s*\d+\.\d+\s*crore\s*saplings)", clean, flags=re.I)
    if affor != "Not available":
        metrics["esg"]["afforestation"] = affor
    supply = _find(r"(supplier\s+ESG|greenhouse\s+gas|EcoVadis|supply\s+chain\s+sustainability)", clean, flags=re.I)
    if supply != "Not available":
        metrics["esg"]["supply_chain"] = supply

    return metrics