import json
import os
import random
import pandas as pd
from datetime import datetime, timedelta
from openai import OpenAI

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise RuntimeError("Missing OPENAI_API_KEY in environment.")

client = OpenAI(api_key=OPENAI_API_KEY)

# -------------------------
# CONFIG
# -------------------------

NUM_RESPONSES = 100
OUTPUT_FILE = "ai_structured_responses.xlsx"

# -------------------------
# SURVEY SCHEMA
# Loaded directly from `questions.json` with NO conversions
# The JSON must be either a list of question objects or an object with a "questions" list.
# -------------------------

with open("questions.json", "r", encoding="utf-8") as f:
    survey_schema = json.load(f)

if isinstance(survey_schema, dict) and "questions" in survey_schema:
    survey_schema = survey_schema["questions"]

if not isinstance(survey_schema, list):
    raise ValueError("questions.json must contain a list of question objects or {\"questions\": [...]}")

# -------------------------
# PERSONAS (Pure AI control)
# -------------------------

PERSONAS = {
    "high": """
Employee profile:
- Highly autonomous
- Very confident
- Feels valued
- Strong self-realization
- Work is very meaningful
- Highly engaged and motivated
Answers tend to be high (4–5 on scales)
""",

    "medium": """
Employee profile:
- Average autonomy and confidence
- Work is okay but not special
- Moderate engagement
Answers tend to be around the middle (3)
""",

    "low": """
Employee profile:
- Low autonomy
- Low confidence
- Does not feel valued
- Work lacks meaning
- Low motivation
Answers tend to be low (1–2)
"""
}

GROUP_NAMES = list(PERSONAS.keys())
GROUP_PROBS = [0.45, 0.1, 0.45]


# -------------------------
# Helpers
# -------------------------

def random_timestamp():
    start = datetime.now() - timedelta(days=30)
    return (start + timedelta(minutes=random.randint(0, 30*24*60))
           ).strftime("%d/%m/%Y %H:%M:%S")

def random_age():
    return int(random.triangular(21, 65, 23))

def build_instruction():
    """
    Convert schema into strict instructions for AI
    """
    instructions = []

    for item in survey_schema:

        if item["type"] == "choice":
            instructions.append(
                f"{item['q']}: choose one of {item['options']}"
            )

        elif item["type"] == "range":
            instructions.append(
                f"{item['q']}: integer between {item['min']} and {item['max']}"
            )

    return "\n".join(instructions)


SCHEMA_INSTRUCTIONS = build_instruction()

# Load prompt template
with open("prompt_template.txt", "r", encoding="utf-8") as f:
    PROMPT_TEMPLATE = f.read()


def call_ai(persona_text):
    questions = [item["q"] for item in survey_schema]

    prompt = PROMPT_TEMPLATE.format(
        persona=persona_text,
        schema_instructions=SCHEMA_INSTRUCTIONS,
        questions_json=json.dumps(questions, ensure_ascii=False)
    )

    response = client.chat.completions.create(
        model="gpt-5-mini",
        messages=[{"role": "user", "content": prompt}]
    )

    text = response.choices[0].message.content.strip()

    try:
        return json.loads(text)
    except Exception as exc:
        print("Problem with agent, falling back")
        print(exc)
        # Fallback safe values
        fallback = {}
        for item in survey_schema:
            if item["type"] == "choice":
                fallback[item["q"]] = random.choice(item["options"])
            elif item["type"] == "range":
                fallback[item["q"]] = random.randint(item["min"], item["max"])
        return fallback


# -------------------------
# Generate data and write to Excel incrementally
# -------------------------

excel_writer = pd.ExcelWriter(OUTPUT_FILE, engine="openpyxl")

for i in range(NUM_RESPONSES):
    print(f"agent {i + 1} out of {NUM_RESPONSES}")

    group = random.choices(GROUP_NAMES, GROUP_PROBS)[0]
    persona = PERSONAS[group]

    answers = call_ai(persona)

    row = {
        "profile_group": group,
        "חותמת זמן": random_timestamp(),
        "מהו גילך?": random_age(),
    }

    for item in survey_schema:
        row[item["q"]] = answers.get(item["q"])

    # Write row immediately to Excel
    df_row = pd.DataFrame([row])
    if i == 0:
        df_row.to_excel(excel_writer, sheet_name="Sheet1", index=False)
    else:
        df_row.to_excel(
            excel_writer,
            sheet_name="Sheet1",
            startrow=i + 1,
            header=False,
            index=False,
        )

excel_writer.close()

print("Done:", OUTPUT_FILE)
