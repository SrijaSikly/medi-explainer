from lab_rules import check_value

tests = [
    ("hemoglobin", 10.5, "female"),
    ("hemoglobin", 14.0, "male"),
    ("wbc", 7.5, "male"),
    ("platelets", 2.5, "male"),
    ("glucose_fasting", 118, "female"),
    ("hdl", 38, "male"),
    ("tsh", 2.1, "female"),
    ("made_up_test", 5, "male"),
]

for key, value, sex in tests:
    r = check_value(key, value, sex)
    print(key, value, sex, "->", r["status"], "| value used:", r["value"],
          "| normal:", r["range_text"])