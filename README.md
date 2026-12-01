# AI-Powered SOC Alert Triage Assistant

A Python tool that uses a large language model (LLM) to automatically triage
security alerts — summarizing each one, assigning a severity, mapping it to
MITRE ATT&CK, and recommending a response. Built to speed up the first-pass
triage a SOC analyst does on high alert volumes.

> **Note:** AI assists the analyst — it does not replace them. The tool
> produces a first-pass assessment that a human analyst verifies before acting.

---

## What it does

Feed it raw security alerts (e.g., from a Wazuh SIEM) and it returns a clean,
structured verdict for each one:

- **Summary** — what happened, in plain English
- **Severity** — Low / Medium / High / Critical
- **MITRE ATT&CK technique** — the mapped technique ID and name
- **Recommended action** — what an analyst should do next
- **False-positive likelihood** — whether it's likely benign, with reasoning

The tool reads alerts from a file, sends each to the LLM with a structured
prompt, parses the JSON response, and prints an analyst-ready report.

---

## Example output

```
==================================================
ALERT 1
==================================================
Summary:        Multiple failed SSH logins for 'testvictim' from 127.0.0.1 in
                rapid succession, triggering a high-level Wazuh alert.
Severity:       Medium
MITRE:          T1110.001 - Brute Force: Password Guessing
Action:         Identify the local process initiating the SSH connections and
                confirm whether an authorized test or misconfigured script is
                running.
False Positive? yes - source is localhost and target is a test account,
                indicating local testing rather than an external adversary.
```

---

## How it works

1. **Reads alerts** from `alerts.txt` (alerts separated by `---`).
2. **Prompts the LLM** with a SOC-analyst role and a strict JSON output format
   (prompt engineering for structured, reliable results).
3. **Parses the JSON** response into Python objects so each field is usable.
4. **Prints a formatted report** for each alert.

```
alerts.txt  ──►  triage.py  ──►  LLM (Gemini API)  ──►  parsed report
```

---

## Tech

| Component | Choice |
|---|---|
| Language | Python 3 |
| AI | Google Gemini API (LLM) |
| Skills | Prompt engineering, API integration, JSON parsing, structured output |

---

## Setup

```bash
# clone and enter the project
git clone https://github.com/codinwithsim/ai-triage-assistant.git
cd ai-triage-assistant

# create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate

# install dependencies
pip install -r requirements.txt

# set your API key (never hardcode it)
export GEMINI_API_KEY="your-key-here"

# run
python3 triage.py
```

---

## Security note

The API key is read from an environment variable, never hardcoded or committed
to the repo (see `.gitignore`). Keeping secrets out of source code is a basic
but critical security practice.

---

## Possible next steps

- Pull alerts directly from the Wazuh API instead of a file
- Add automatic retry logic for API rate limits
- Output results as JSON/CSV for a dashboard
- Sort and prioritize alerts by AI-assigned severity

---

*Built by Simeon Todd (github.com/codinwithsim) to combine security operations
with practical AI tooling. Companion to my [home SOC lab](https://github.com/codinwithsim/home-soc-lab).*
