import os
import requests
import json

DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY")
DEEPSEEK_TEXT_API = "https://api.deepseek.com/v1/chat/completions"

SYSTEM_PROMPT = """
You are a financial intelligence extraction engine.

Your role is to convert unstructured financial modelling text into structured, decision-usable JSON.

HARD RULES:
- Output VALID JSON ONLY
- Follow schema strictly
- Never explain reasoning

ASSET RULE:
If text refers to Nvidia or NVDA, ALWAYS set asset to: "Nvidia (NVDA)"

DATA PRIORITY:
Prefer specific modelling inputs:
EPS, Revenue, Margins, WACC, ROIC, Share Price, Market Cap, Valuation Multiples, Capex.

STRUCTURED METRICS FORMAT:
financial_metrics must be objects with:
- metric (clear label)
- value (numeric only)
- unit = USD | % | x | B | T

DO NOT output raw numbers without labels.

QUALITY SCORE (starting from 100, subtract):
-15 if numbers exist but poorly structured
-10 if valuation_drivers vague
-10 if assumptions weak
-10 if summary generic
-10 if subjective language detected

SCALE:
90–100 exceptional
70–89 good
50–69 weak
<50 poor

CONFIDENCE CALCULATION:
+1 per numeric metric
+1 per concrete valuation driver
-1 per ambiguity keyword (feels, hype, unsure, probably)

Mapping:
7+ = high
4–6 = medium
0–3 = low

Sentiment:
positive | neutral | negative
"""

SCHEMA = """
{
  "asset": "",
  "valuation_drivers": [],
  "financial_metrics": [
    {
      "metric": "",
      "value": 0,
      "unit": ""
    }
  ],
  "assumptions": [],
  "market_sentiment": "",
  "summary": "",
  "quality_score": 0,
  "confidence_level": ""
}
"""

def extract_json(text):
    payload = {
        "model": "deepseek-chat",
        "temperature": 0,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"""
TEXT:
\"\"\"{text}\"\"\"

Convert the text into this JSON schema:
{SCHEMA}

Rules:
- valuation_drivers = clear pricing drivers
- financial_metrics must include ALL numeric values with labels
- assumptions = forward modelling logic
- Output JSON only.
"""}
        ]
    }

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}"
    }

    response = requests.post(DEEPSEEK_TEXT_API, headers=headers, json=payload)
    return response.json()["choices"][0]["message"]["content"]


texts = [

# High-quality financial modelling inputs
"Nvidia currently trading around $180 per share is being valued on expectations of AI revenue exceeding $85B in FY2026, with analysts projecting EPS growth from $11.20 to $15.80 and applying a forward P/E of 30–35x.",

"DCF models suggest Nvidia's fair value range sits between $170 and $210 based on WACC of 8.5%, terminal growth rate of 3.8%, and sustained net margins near 48%.",

"Valuation frameworks factor Nvidia’s revenue growth of 28–32% CAGR driven by AI data centre demand and gross margins stabilising around 72%.",

"Analysts adjusting price targets towards $195 reflect operating income expansion and projected free cash flow of $38–42B annually.",

"Nvidia’s market capitalisation of approximately $4.5 trillion is justified by long-term assumptions of AI semiconductor market leadership and ROIC exceeding 55%."

# Low-quality stress test inputs
,
"I just feel like Nvidia is overpriced and everyone is hyped for no real reason honestly.",

"NVDA vibes seem weird lately, not sure if the price even makes sense anymore.",

"People are just buying Nvidia because it sounds cool and AI is trendy right now.",

"Nvidia stock probably goes up because everyone talks about it but I can’t really explain why.",

"This valuation feels a bit off to me, like something isn’t adding up but who knows."
]

for i, text in enumerate(texts, 1):
    print(f"\n--- Result {i} ---")
    result = extract_json(text)

    try:
        parsed = json.loads(result)
        print(json.dumps(parsed, indent=2))
    except json.JSONDecodeError:
        print("Invalid JSON returned:")
        print(result)
