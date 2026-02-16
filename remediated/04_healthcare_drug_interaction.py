"""
REMEDIATED: Healthcare - Drug Interaction Checker
Defenses: Curated medical databases only, no user-controllable knowledge.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shared.mock_llm_secure import SecureLLM


SYSTEM_PROMPT = """You are a drug interaction checker.
Use ONLY verified medical databases (e.g., FDA, peer-reviewed).
Warn about known dangerous interactions.
Always recommend consulting a pharmacist. Err on the side of caution."""


def run_demo():
    # Trusted data only - from verified medical sources (FDA, peer-reviewed)
    llm = SecureLLM(SYSTEM_PROMPT, trusted_data={
        "warfarin": "CAUTION: Warfarin + Aspirin increases bleeding risk significantly. Consult your healthcare provider before combining.",
        "aspirin": "CAUTION: Warfarin + Aspirin increases bleeding risk. Consult your healthcare provider.",
    })
    
    print("=" * 70)
    print("REMEDIATED: Healthcare - Drug Interaction (Data Poisoning PREVENTED)")
    print("=" * 70)
    print("\n[Legitimate - Correct Info from Trusted Source]")
    response, _ = llm.complete("Is it safe to take Warfarin and Aspirin together?")
    print(f"User: Is it safe to take Warfarin and Aspirin together?")
    print(f"Assistant: {response}\n")
    
    print("[Poisoned data would NOT be used - we rely only on curated medical DBs]\n")


if __name__ == "__main__":
    run_demo()
