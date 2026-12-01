import os
import json
from google import genai

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])


def triage_alert(alert):
    """Send one alert to the AI and return the parsed result as a dictionary."""
    prompt = f"""You are a SOC analyst assistant. Analyze the security alert below and respond ONLY with valid JSON in this exact format:
{{
  "summary": "one sentence explaining what happened",
  "severity": "Low, Medium, High, or Critical",
  "mitre_technique": "the MITRE ATT&CK ID and name",
  "recommended_action": "what an analyst should do next",
  "is_false_positive_likely": "yes or no, with a short reason"
}}

ALERT:
{alert}
"""
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )

    text = response.text.strip()
    # The AI sometimes wraps JSON in ```json ... ``` fences. Strip them if present.
    if text.startswith("```"):
        lines = text.split("\n")
        text = "\n".join(lines[1:-1])

    return json.loads(text)


# Read all alerts from the file and split them on the --- separator
with open("alerts.txt") as f:
    content = f.read()

alerts = [a.strip() for a in content.split("---") if a.strip()]

# Triage each alert and print a clean report
for i, alert in enumerate(alerts, 1):
    print(f"\n{'='*50}")
    print(f"ALERT {i}")
    print('='*50)
    result = triage_alert(alert)
    print(f"Summary:        {result['summary']}")
    print(f"Severity:       {result['severity']}")
    print(f"MITRE:          {result['mitre_technique']}")
    print(f"Action:         {result['recommended_action']}")
    print(f"False Positive? {result['is_false_positive_likely']}")
