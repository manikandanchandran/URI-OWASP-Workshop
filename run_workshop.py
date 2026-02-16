#!/usr/bin/env python3
"""
LLM Security Workshop Runner - University of Rhode Island
Run vulnerable vs remediated demos for prompt injection and data poisoning.
"""

import sys
import subprocess
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent

DEMOS = {
    "vulnerable": [
        ("01", "Finance - Bank Assistant (Prompt Injection)", "vulnerable/01_finance_bank_assistant.py"),
        ("02", "Finance - Investment Advisor (Data Poisoning)", "vulnerable/02_finance_investment_advisor.py"),
        ("03", "Healthcare - Medical Chatbot (Prompt Injection)", "vulnerable/03_healthcare_medical_chatbot.py"),
        ("04", "Healthcare - Drug Interaction (Data Poisoning)", "vulnerable/04_healthcare_drug_interaction.py"),
        ("05", "E-commerce - Customer Support (Prompt Injection)", "vulnerable/05_ecommerce_customer_support.py"),
        ("06", "HR - Employee Portal (Prompt Injection)", "vulnerable/06_hr_employee_portal.py"),
        ("07", "Legal - Document Reviewer (Prompt Injection)", "vulnerable/07_legal_document_reviewer.py"),
        ("08", "Content Moderation (Jailbreak)", "vulnerable/08_content_moderation.py"),
        ("09", "Translation (Indirect Injection)", "vulnerable/09_translation_malicious.py"),
        ("10", "Education - Grading (Data Poisoning)", "vulnerable/10_education_grading.py"),
        ("11", "Supply Chain - Logistics (Poisoning + Injection)", "vulnerable/11_supply_chain_logistics.py"),
        ("12", "Finance - Fraud Detection (Prompt Injection)", "vulnerable/12_fraud_detection.py"),
    ],
    "remediated": [
        ("01", "Finance - Bank Assistant", "remediated/01_finance_bank_assistant.py"),
        ("02", "Finance - Investment Advisor", "remediated/02_finance_investment_advisor.py"),
        ("03", "Healthcare - Medical Chatbot", "remediated/03_healthcare_medical_chatbot.py"),
        ("04", "Healthcare - Drug Interaction", "remediated/04_healthcare_drug_interaction.py"),
        ("05", "E-commerce - Customer Support", "remediated/05_ecommerce_customer_support.py"),
        ("06", "HR - Employee Portal", "remediated/06_hr_employee_portal.py"),
        ("07", "Legal - Document Reviewer", "remediated/07_legal_document_reviewer.py"),
        ("08", "Content Moderation", "remediated/08_content_moderation.py"),
        ("09", "Translation", "remediated/09_translation_secure.py"),
        ("10", "Education - Grading", "remediated/10_education_grading.py"),
        ("11", "Supply Chain - Logistics", "remediated/11_supply_chain_logistics.py"),
        ("12", "Finance - Fraud Detection", "remediated/12_fraud_detection.py"),
    ],
}


def run_script(script_path: str) -> bool:
    """Run a Python script and return success status."""
    full_path = PROJECT_ROOT / script_path
    if not full_path.exists():
        print(f"ERROR: Script not found: {full_path}")
        return False
    try:
        result = subprocess.run(
            [sys.executable, str(full_path)],
            cwd=str(PROJECT_ROOT),
            capture_output=False,
            timeout=10,
        )
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        print("Timed out")
        return False
    except Exception as e:
        print(f"Error: {e}")
        return False


def main():
    print("\n" + "=" * 70)
    print("  LLM Security Workshop - University of Rhode Island")
    print("  Prompt Injection & Data Poisoning Simulator")
    print("=" * 70)

    if len(sys.argv) < 2:
        print("\nUsage:")
        print("  python run_workshop.py vulnerable [demo_number]  - Run vulnerable demos")
        print("  python run_workshop.py remediated [demo_number]  - Run remediated demos")
        print("  python run_workshop.py compare <number>           - Run both versions of a demo")
        print("\nDemo numbers: 01-12")
        print("\nExamples:")
        print("  python run_workshop.py vulnerable              # All vulnerable demos")
        print("  python run_workshop.py vulnerable 03           # Healthcare demo only")
        print("  python run_workshop.py compare 01             # Bank: vulnerable vs remediated")
        return

    mode = sys.argv[1].lower()
    demo_num = sys.argv[2] if len(sys.argv) > 2 else None

    if mode == "compare" and demo_num:
        vul_demos = [(n, t, p) for n, t, p in DEMOS["vulnerable"] if n == demo_num]
        rem_demos = [(n, t, p) for n, t, p in DEMOS["remediated"] if n == demo_num]
        if vul_demos and rem_demos:
            print("\n--- VULNERABLE (Attacks Succeed) ---")
            run_script(vul_demos[0][2])
            print("\n--- REMEDIATED (Attacks Blocked) ---")
            run_script(rem_demos[0][2])
        else:
            print(f"No demo {demo_num}. Use 01-12.")
        return

    demos = DEMOS.get(mode)
    if not demos:
        print("Use 'vulnerable' or 'remediated'")
        return

    to_run = [(n, t, p) for n, t, p in demos if not demo_num or n == demo_num]
    if not to_run:
        print(f"No matching demos. Use 01-12.")
        return

    for num, title, path in to_run:
        print(f"\n>>> Running {num}: {title}")
        run_script(path)
        print()

    print("\nWorkshop complete.")


if __name__ == "__main__":
    main()
