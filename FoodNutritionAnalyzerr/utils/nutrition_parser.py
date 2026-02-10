import re

def extract_value(pattern, text):
    match = re.search(pattern, text)
    return float(match.group(1)) if match else 0.0

def parse_nutrients(text):
    text = text.lower()

    nutrients = {
        "energy-kcal_100g": extract_value(r"energy[^\d]*([\d]+\.?[\d]*)", text),
        "fat_100g": extract_value(r"(?:total fat|fat)[^\d]*([\d]+\.?[\d]*)", text),
        "saturated-fat_100g": extract_value(r"saturated fat[^\d]*([\d]+\.?[\d]*)", text),
        "carbohydrates-total_100g": extract_value(r"carbohydrate[^\d]*([\d]+\.?[\d]*)", text),
        "sugars_100g": extract_value(r"(?:sugars|added sugar)[^\d]*([\d]+\.?[\d]*)", text),
        "fiber_100g": extract_value(r"(?:fiber|fibre)[^\d]*([\d]+\.?[\d]*)", text),
        "proteins_100g": extract_value(r"protein[^\d]*([\d]+\.?[\d]*)", text),
        "salt_100g": extract_value(r"salt[^\d]*([\d]+\.?[\d]*)", text),
        "sodium_100g": extract_value(r"sodium[^\d]*([\d]+\.?[\d]*)", text),
    }

    # Defaults (important)
    nutrients["additives_n"] = 1 if "ingredients" in text else 0
    nutrients["nova_group"] = 4 if "flavour" in text or "emulsifier" in text else 1

    return nutrients
