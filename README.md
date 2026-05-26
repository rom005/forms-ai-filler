# Forms AI Filler

Generate synthetic and AI-driven survey responses from a shared question schema.

## Setup

1) Create a virtual environment (optional but recommended).
2) Install dependencies:

```
pip install -r requirements.txt
```

3) Set the OpenAI API key:

Windows PowerShell:
```
$env:OPENAI_API_KEY="your_api_key_here"
```

macOS/Linux:
```
export OPENAI_API_KEY="your_api_key_here"
```

You can also create a local .env file from .env.example and load it with your preferred tool.

## Run

Synthetic (non-AI) generator:

```
python synthetic_generator.py
```

AI generator:

```
python ai_generator.py
```

## Files

- prompt_template.txt: prompt used by the AI generator
- questions.json: survey schema
- ai_structured_responses.xlsx: AI output (generated)
- synthetic_survey_data.xlsx: synthetic output (generated)
