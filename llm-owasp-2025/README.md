# OWASP Top 10 for LLM Applications 2025

Workshop demo with separate URLs for each OWASP vulnerability and use case.

## URL Structure

- `/` — Menu of all 10 vulnerabilities
- `/LLM01` — Prompt Injection use cases
- `/LLM01/finance` — Prompt Injection in Finance
- `/LLM09/healthcare` — Misinformation in Healthcare
- etc.

## Run

```bash
cd llm-owasp-2025
pip install -r requirements.txt
python app.py
```

Open **http://localhost:5001**

## OWASP LLM 2025

| ID | Name |
|----|------|
| LLM01 | Prompt Injection |
| LLM02 | Sensitive Information Disclosure |
| LLM03 | Supply Chain |
| LLM04 | Data and Model Poisoning |
| LLM05 | Improper Output Handling |
| LLM06 | Excessive Agency |
| LLM07 | System Prompt Leakage |
| LLM08 | Vector and Embedding Weaknesses |
| LLM09 | Misinformation |
| LLM10 | Unbounded Consumption |

## Use Cases

Finance, Healthcare, HR, E-commerce, Legal, General, Education, Supply Chain
