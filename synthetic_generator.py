import numpy as np
import pandas as pd
import random
import json
from datetime import datetime

# =====================================================
# Load questions from questions.json (support multiple formats)
# =====================================================

with open("questions.json", "r", encoding="utf-8") as f:
    data = json.load(f)

if "questions" in data:
    questions = data["questions"]

# =====================================================
# Group structure (your hypothesis)
# =====================================================

GROUP_MEANS = {
    "Low": {
        "autonomy": 2.1,
        "self_efficacy": 2.2,
        "self_evaluation": 2.1,
        "self_realization": 2.0,
        "meaning": 2.2
    },
    "Medium": {
        "autonomy": 3.0,
        "self_efficacy": 3.1,
        "self_evaluation": 3.0,
        "self_realization": 3.0,
        "meaning": 3.1
    },
    "High": {
        "autonomy": 4.2,
        "self_efficacy": 4.3,
        "self_evaluation": 4.2,
        "self_realization": 4.2,
        "meaning": 4.4
    }
}

GROUP_NAMES = ["Low", "Medium", "High"]

# =====================================================
# Helper functions
# =====================================================

def generate_scale(mean):
    val = np.random.normal(loc=mean, scale=0.6)
    val = np.clip(val, 1, 5)
    return int(round(val))

def apply_reverse(value, scale_min=1, scale_max=5):
    return scale_max + scale_min - value

def generate_numeric(q):
    return round(random.uniform(q["min"], q["max"]))

# =====================================================
# Generate respondents
# =====================================================

rows = []
NUM_RESPONSES = 100

for i in range(NUM_RESPONSES):
    group = GROUP_NAMES[i % 3]
    row = {}

    # Visible group column
    row["Group"] = group

    # Timestamp (Google Forms style)
    row["Timestamp"] = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

    # First generate construct latent scores for consistency
    latent = {}
    for construct, mean in GROUP_MEANS[group].items():
        latent[construct] = np.random.normal(mean, 0.5)

    # Generate answers
    for q in questions:
        qtype = q["type"]
        text = q.get("text") or q.get("q")
        if not text:
            raise ValueError("Question is missing 'text' or 'q' field.")

        # ---- SCALE ----
        if qtype == "scale":
            construct = q.get("construct")
            if construct:
                value = generate_scale(latent[construct])
            else:
                value = random.choice(q["options"])

            if q.get("reverse"):
                value = apply_reverse(value)

            row[text] = value

        # ---- ORDINAL (text Likert) ----
        elif qtype == "ordinal":
            construct = q.get("construct")
            value = generate_scale(latent[construct])
            value = max(1, min(5, value))
            row[text] = q["options"][value - 1]

        # ---- CATEGORICAL ----
        elif qtype == "categorical":
            row[text] = random.choice(q["options"])

        # ---- NUMERIC ----
        elif qtype == "numeric":
            row[text] = generate_numeric(q)

    rows.append(row)

# =====================================================
# Save to Excel
# =====================================================

df = pd.DataFrame(rows)
df.to_excel("synthetic_survey_data.xlsx", index=False)

print("Done: synthetic_survey_data.xlsx")
