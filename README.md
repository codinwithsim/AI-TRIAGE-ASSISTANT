# AI-Powered SOC Alert Triage Assistant

A Python tool that connects directly to a **Wazuh SIEM**, pulls live security alerts, and uses a large language model (Google Gemini) to triage each one automatically — producing an analyst-style summary, severity rating, MITRE ATT&CK mapping, recommended action, and a false-positive assessment.

This started as a tool that read alerts from a file. It now queries a live SIEM over the network, which is the version documented here.

## What it does

`siem_triage.py` queries the Wazuh indexer for the highest-severity alerts, then sends each one to an LLM with a structured prompt. The model returns a JSON verdict that the script parses and prints as a clean triage report.

**Example output:**

```
ALERT 1  (rule 23506, level 13)
Summary:        An alert was triggered on a macOS agent indicating a vulnerability to CVE-2026-112478.
Severity:       High
MITRE:          T1588.006 - Obtain Capabilities: Vulnerabilities
Action:         Verify the macOS version and apply patches if unpatched.
False Positive? yes - based on vulnerability scanning, not observed exploitation.
```

## How it works

1. **Pulls alerts** from the Wazuh indexer (`wazuh-alerts-*`) via its REST API, sorted by severity.
2. **Builds a prompt** from each alert's rule, agent, and log data.
3. **Sends it to the LLM** (Gemini) with instructions to respond in strict JSON.
4. **Parses and prints** the triage verdict for each alert.

## Setup

Requires Python 3. Secrets are passed through environment variables — never hardcoded:

```bash
export GEMINI_API_KEY="your-gemini-api-key"
export WAZUH_IP="your-wazuh-indexer-ip"
export WAZUH_PASS="your-indexer-admin-password"
```

Install dependencies:

```bash
pip install requests google-genai
```

Run:

```bash
python3 siem_triage.py
```

## Tech stack

- Python 3 (`requests`, `google-genai`)
- Wazuh SIEM (OpenSearch indexer)
- Google Gemini API

## Known limitations

- LLM output is non-deterministic — near-identical alerts can occasionally receive different verdicts.
- The model will assign a MITRE ATT&CK technique even to alerts (such as vulnerability-scan findings) that don't represent adversary behavior. Human analyst review is still required.

## Roadmap

- Filter the query to surface attack alerts (brute force, account creation) alongside vulnerability findings.
- Export triage results to a report file.
