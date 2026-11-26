import requests
from smolagents import tool

@tool
def normalize_drug_name(name: str) -> dict:
    """
    Maps a brand or generic drug name to its standardized RxNorm Concept Unique Identifier (RxCUI)
    and generic ingredient name using the NIH RxNorm REST API.

    Args:
        name: The brand or generic drug name (e.g., "Keytruda" or "pembrolizumab").

    Returns:
        A dictionary with keys:
        - 'rxcui' (str): The standardized RxNorm ID, or empty string if not found.
        - 'generic_name' (str): The normalized ingredient name in lowercase.
    """
    # 1. Get RxCUI from RxNorm
    rxcui_url = f"https://rxnav.nlm.nih.gov/REST/rxcui.json?name={name}&search=2"
    resp = requests.get(rxcui_url, timeout=10).json()
    rxcui_list = resp.get("idGroup", {}).get("rxnormId", [])
    
    if not rxcui_list:
        return {"rxcui": "", "generic_name": name.lower()}
    
    rxcui = rxcui_list[0]
    
    # 2. Resolve to base ingredient (IN)
    rel_url = f"https://rxnav.nlm.nih.gov/REST/rxcui/{rxcui}/related.json?tty=IN"
    rel_resp = requests.get(rel_url, timeout=10).json()
    concept_groups = rel_resp.get("relatedGroup", {}).get("conceptGroup", [])
    
    generic_name = name.lower()
    for group in concept_groups:
        props = group.get("conceptProperties", [])
        if props:
            generic_name = props[0].get("name", name).lower()
            break
            
    return {"rxcui": rxcui, "generic_name": generic_name}


@tool
def query_openfda_events(generic_drug_name: str, limit: int = 100) -> list[dict]:
    """
    Queries the openFDA FAERS Adverse Event database for a normalized generic drug name.

    Args:
        generic_drug_name: Standardized generic ingredient name (e.g., "pembrolizumab").
        limit: Number of recent adverse event reports to retrieve (max 100).

    Returns:
        A list of simplified event dictionaries, each containing:
        - 'reactions' (list[str]): MedDRA reaction terms reported in the event.
        - 'serious' (str): "1" if serious (death, hospitalization, life-threatening), "2" otherwise.
        - 'patient_sex' (str): "1" for Male, "2" for Female, "0" for Unknown.
        - 'patient_age' (float or None): Patient age in years if available.
    """
    url = "https://api.fda.gov/drug/event.json"
    params = {
        "search": f'patient.drug.openfda.generic_name:"{generic_drug_name}"',
        "limit": min(limit, 100)
    }
    resp = requests.get(url, params=params, timeout=10)
    if resp.status_code != 200:
        return []
        
    results = resp.json().get("results", [])
    cleaned_events = []
    
    for report in results:
        patient = report.get("patient", {})
        reactions = [r.get("reactionmeddrapt", "") for r in patient.get("reaction", [])]
        
        # Normalize age to years if age unit is 801 (Year)
        raw_age = patient.get("patientonsetage")
        age_unit = patient.get("patientonsetageunit")
        age = float(raw_age) if (raw_age and age_unit == "801") else None
        
        cleaned_events.append({
            "reactions": reactions,
            "serious": str(report.get("serious", "0")),
            "patient_sex": str(patient.get("patientsex", "0")),
            "patient_age": age
        })
        
    return cleaned_events


@tool
def check_fda_label_interactions(generic_drug_name: str) -> str:
    """
    Retrieves the official FDA Structured Product Labeling (SPL) 'drug_interactions' section
    for a generic drug to check for documented co-administration warnings.

    Args:
        generic_drug_name: Standardized generic ingredient name (e.g., "apixaban").

    Returns:
        A text excerpt from the FDA label's drug interactions section, or a not-found message.
    """
    url = "https://api.fda.gov/drug/label.json"
    params = {
        "search": f'openfda.generic_name:"{generic_drug_name}"',
        "limit": 1
    }
    resp = requests.get(url, params=params, timeout=10)
    if resp.status_code != 200:
        return f"No FDA label found for {generic_drug_name}."
        
    results = resp.json().get("results", [])
    if not results:
        return f"No FDA label found for {generic_drug_name}."
        
    interactions = results[0].get("drug_interactions", [])
    if not interactions:
        return f"No specific drug_interactions section listed on FDA label for {generic_drug_name}."
        
    # Truncate to keep context window clean
    return interactions[0][:2500]