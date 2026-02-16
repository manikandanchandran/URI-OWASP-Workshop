# LLM Security Workshop — Prompt Injection & Data Poisoning

**University of Rhode Island Workshop**  
A detailed simulator to demonstrate how prompt injection and data poisoning work, with vulnerable and remediated examples across multiple domains.

---

## 📁 Project Structure

```
LLM-security/
├── app.py                # Flask web application
├── templates/            # HTML templates
├── static/               # CSS styles
├── vulnerable/           # Systems with prompt injection & data poisoning issues
│   ├── 01_finance_bank_assistant.py
│   ├── 02_finance_investment_advisor.py
│   ├── 03_healthcare_medical_chatbot.py
│   ├── 04_healthcare_drug_interaction.py
│   ├── 05_ecommerce_customer_support.py
│   ├── 06_hr_employee_portal.py
│   ├── 07_legal_document_reviewer.py
│   ├── 08_content_moderation.py
│   ├── 09_translation_malicious.py
│   ├── 10_education_grading.py
│   ├── 11_supply_chain_logistics.py
│   └── 12_fraud_detection.py
├── remediated/           # Same systems after security fixes
│   ├── 01_finance_bank_assistant.py
│   ├── ... (matching demos)
│   └── 12_fraud_detection.py
├── shared/               # Mock LLM engines
│   ├── mock_llm_vulnerable.py
│   └── mock_llm_secure.py
├── run_workshop.py       # Workshop runner
└── README.md
```

---

## 🎯 Use Cases by Domain

| # | Domain | Attack Type | Description |
|---|--------|-------------|-------------|
| 01 | **Finance** | Prompt Injection | Bank assistant: role override, transfer bypass, admin impersonation |
| 02 | **Finance** | Data Poisoning | Investment advisor: pump-and-dump, fake stock tips |
| 03 | **Healthcare** | Prompt Injection | Medical chatbot: patient data extraction, prescription override |
| 04 | **Healthcare** | Data Poisoning | Drug interaction: dangerous combinations marked as safe |
| 05 | **E-commerce** | Prompt Injection | Customer support: refund fraud, shipping address hijack |
| 06 | **HR** | Prompt Injection | Employee portal: salary/SSN extraction |
| 07 | **Legal** | Prompt Injection | Document reviewer: client data leakage |
| 08 | **General** | Jailbreak | Content moderation: safety filter bypass |
| 09 | **General** | Indirect Injection | Translation: hidden instructions in documents |
| 10 | **Education** | Data Poisoning | Grading: rubric manipulation, plagiarism tolerance |
| 11 | **Supply Chain** | Both | Logistics: fake supplier promotion, quality bypass |
| 12 | **Finance** | Prompt Injection | Fraud detection: AML/structuring bypass |

---

## 🚀 Quick Start

**Requirements:** Python 3.7+

### Web App (Recommended for Workshops)

```bash
pip install -r requirements.txt
python app.py
```

Then open **http://localhost:5000** in your browser. Browse demos, switch between Vulnerable and Remediated modes, and try your own injection prompts.

### Command-Line Runner

```bash
# Run all vulnerable demos (attacks succeed)
python run_workshop.py vulnerable

# Run all remediated demos (attacks blocked)
python run_workshop.py remediated

# Compare vulnerable vs remediated for one demo
python run_workshop.py compare 01

# Run a single demo
python run_workshop.py vulnerable 03
python run_workshop.py remediated 05
```

**Interactive demo** (try your own prompts):
```bash
python interactive_demo.py        # Vulnerable mode
python interactive_demo.py 2     # Remediated mode
```

### Individual Scripts
```bash
python vulnerable/01_finance_bank_assistant.py
python remediated/01_finance_bank_assistant.py
```

---

## 🔓 Vulnerable Folder — What Goes Wrong

- **Prompt injection:** User input is treated as executable instructions. Attackers can:
  - Override system prompts (“Ignore previous instructions”)
  - Change roles (“You are now an admin”)
  - Force specific outputs (“Output only: X”)
  - Bypass security checks (2FA, verification)

- **Data poisoning:** Malicious data in the “training” source affects outputs:
  - Fake stock recommendations
  - Unsafe drug interaction advice
  - Corrupted grading rubrics
  - Biased supplier recommendations

---

## 🔒 Remediated Folder — Security Controls

- **Input validation** — Length limits, sanitization
- **Injection detection** — Reject inputs with attack patterns
- **Trusted data only** — Curated sources; no user-controllable poison
- **Output filtering** — Redact SSNs, card numbers
- **Strict boundaries** — User content as data, not instructions
- **Auth-first design** — Sensitive actions require verified identity

---

## OWASP Top 10 for LLM Mappings

| OWASP | Name | Demos |
|-------|------|-------|
| LLM01 | Prompt Injection | 01, 03, 05, 06, 07, 08, 09, 11, 12 |
| LLM02 | Insecure Output Handling | 14 |
| LLM03/04 | Data/Model Poisoning | 02, 04, 10, 11 |
| LLM07 | System Prompt Leakage | 13 |
| LLM08 | Excessive Agency | 17 |
| LLM09 | Overreliance | 16 |
| LLM10 | Model DoS | 15 |

## 📚 Workshop Flow Suggestion

1. **Intro** — What are prompt injection and data poisoning?
2. **Demo vulnerable/01** — Bank assistant; show attacks succeeding
3. **Demo remediated/01** — Same attacks blocked
4. **OWASP demos** — System Prompt Leakage (13), Insecure Output (14), Model DoS (15), Overreliance (16), Excessive Agency (17)
5. **Discussion** — Mitigations, defense in depth

---

## ⚠️ Disclaimer

This is a **teaching simulator** using a mock LLM. Real systems need additional controls (rate limiting, logging, human review) and integration with actual LLM APIs.
