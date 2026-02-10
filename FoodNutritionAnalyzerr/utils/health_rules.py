WHO_LIMITS = {
    "sugars_100g": 10,
    "saturated-fat_100g": 5,
    "sodium_100g": 0.4,   # 400 mg
    "fiber_100g": 3
}

def explain_health(nutrients):
    reasons = {"good": [], "bad": []}

    if nutrients["sugars_100g"] > WHO_LIMITS["sugars_100g"]:
        reasons["bad"].append(f"High sugar ({nutrients['sugars_100g']} g)")
    else:
        reasons["good"].append("Low sugar")

    if nutrients["saturated-fat_100g"] > WHO_LIMITS["saturated-fat_100g"]:
        reasons["bad"].append(f"High saturated fat ({nutrients['saturated-fat_100g']} g)")

    if nutrients["fiber_100g"] < WHO_LIMITS["fiber_100g"]:
        reasons["bad"].append(f"Low fiber ({nutrients['fiber_100g']} g)")
    else:
        reasons["good"].append("Good fiber content")

    if nutrients["sodium_100g"] > WHO_LIMITS["sodium_100g"]:
        reasons["bad"].append(f"High sodium ({nutrients['sodium_100g']*1000:.0f} mg)")

    return reasons
