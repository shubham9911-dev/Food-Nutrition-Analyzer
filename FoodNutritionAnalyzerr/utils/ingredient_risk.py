RISK_INGREDIENTS = [
    "palm oil",
    "hydrogenated",
    "high fructose",
    "aspartame",
    "sucralose"
]

def find_risky_ingredients(text):
    found = []
    for r in RISK_INGREDIENTS:
        if r in text.lower():
            found.append(r.title())
    return found
