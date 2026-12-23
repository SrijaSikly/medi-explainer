# Approximate adult reference ranges. Real ranges vary by lab, age and sex.
# (low, high) -- None means "no limit on that side".
# "both" = same range for men and women.

RANGES = {
    "hemoglobin": {"name": "Hemoglobin", "unit": "g/dL",
                   "male": (13.0, 17.0), "female": (12.0, 15.0)},
    "wbc": {"name": "White blood cells (WBC)", "unit": "/µL",
            "both": (4000, 11000)},
    "platelets": {"name": "Platelets", "unit": "/µL",
                  "both": (150000, 450000)},
    "glucose_fasting": {"name": "Fasting glucose", "unit": "mg/dL",
                        "both": (70, 99)},
    "hba1c": {"name": "HbA1c", "unit": "%",
              "both": (4.0, 5.6)},
    "total_cholesterol": {"name": "Total cholesterol", "unit": "mg/dL",
                          "both": (None, 199)},
    "ldl": {"name": "LDL cholesterol", "unit": "mg/dL",
            "both": (None, 99)},
    "hdl": {"name": "HDL cholesterol", "unit": "mg/dL",
            "male": (40, None), "female": (50, None)},
    "triglycerides": {"name": "Triglycerides", "unit": "mg/dL",
                      "both": (None, 149)},
    "creatinine": {"name": "Creatinine", "unit": "mg/dL",
                   "male": (0.7, 1.3), "female": (0.6, 1.1)},
    "tsh": {"name": "TSH", "unit": "mIU/L",
            "both": (0.4, 4.0)},
}


def normalize(test_key, value):
    """Indian reports often write WBC as 7.5 (thousands) or platelets as
    2.5 (lakhs). Convert them to the same unit as our table."""
    if test_key == "wbc" and value < 100:
        return value * 1000
    if test_key == "platelets":
        if value < 10:
            return value * 100000
        if value < 1000:
            return value * 1000
    return value


def range_text(low, high, unit):
    if low is None:
        return f"up to {high} {unit}"
    if high is None:
        return f"{low} or more {unit}"
    return f"{low} to {high} {unit}"


def check_value(test_key, value, sex):
    """Returns a dictionary with the status: low / normal / high / unknown."""
    info = RANGES.get(test_key)
    if info is None:
        return {"status": "unknown", "name": test_key, "value": value,
                "range_text": "-"}

    value = normalize(test_key, value)
    low, high = info.get(sex) or info["both"]

    if low is not None and value < low:
        status = "low"
    elif high is not None and value > high:
        status = "high"
    else:
        status = "normal"

    return {"status": status, "name": info["name"], "value": value,
            "range_text": range_text(low, high, info["unit"])}