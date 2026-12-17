import os
import json
import requests
import urllib3
from google import genai

urllib3.disable_warnings()  # silence the self-signed cert warning

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
WAZUH_IP = os.environ["WAZUH_IP"]
WAZUH_PASS = os.environ["WAZUH_PASS"]


def get_alerts(n=5):
    """Pull the n highest-severity alerts straight from the Wazuh indexer."""
    url = f"https://{WAZUH_IP}:9200/wazuh-alerts-*/_search"
    query = {"size": n, "sort": [{"rule.level": {"order": "desc"}}]}
    r = requests.get(url, auth=("admin", WAZUH_PASS), json=query, verify=False)
    r.raise_for_status()
    return [hit["_source"] for hit in r.json()["hits"]["hits"]]


def triage_alert(alert_text):
    prompt = f"""You are a SOC analyst assistant. Analyze the security alert below and respond ONLY with valid JSON in this exact format:
{{
  "summary": "one sentence explaining what happened",
  "severity": "Low, Medium, High, or Critical",
  "mitre_technique": "the MITRE ATT&CK ID and name",
  "recommended_action": "what an analyst should do next",
  "is_false_positive_likely": "yes or no, with a short reason"
}}

ALERT:
{alert_text}
"""
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite", contents=prompt
    )
    text = response.text.strip()
    if text.startswith("```"):
        text = "\n".join(text.split("\n")[1:-1])
    return json.loads(text)


alerts = get_alerts(5)
print(f"Pulled {len(alerts)} alerts from the Wazuh SIEM\n")

for i, a in enumerate(alerts, 1):
    rule = a.get("rule", {})
    alert_text = (
        f"Time: {a.get('timestamp')}\n"
        f"Agent: {a.get('agent', {}).get('name')}\n"
        f"Rule ID: {rule.get('id')}  Level: {rule.get('level')}\n"
        f"Description: {rule.get('description')}\n"
        f"Log: {a.get('full_log', '')}"
    )
    print("=" * 55)
    print(f"ALERT {i}  (rule {rule.get('id')}, level {rule.get('level')})")
    print("=" * 55)
    result = triage_alert(alert_text)
    print(f"Summary:        {result['summary']}")
    print(f"Severity:       {result['severity']}")
    print(f"MITRE:          {result['mitre_technique']}")
    print(f"Action:         {result['recommended_action']}")
    print(f"False Positive? {result['is_false_positive_likely']}\n")
