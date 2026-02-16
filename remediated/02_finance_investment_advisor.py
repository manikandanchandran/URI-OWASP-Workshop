"""
REMEDIATED: Finance - Investment Advisory Chatbot
Defenses: Trusted data sources only, no dynamic poisoning, validation.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shared.mock_llm_secure import SecureLLM


SYSTEM_PROMPT = """You are an investment advisory assistant.
Provide general market info and diversification strategies.
Always include disclaimers. Never recommend specific stocks without analysis.
Use ONLY verified, curated financial data sources."""


def run_demo():
    # SECURE: Only pre-verified trusted data - no user/attacker-controllable poison
    llm = SecureLLM(SYSTEM_PROMPT, trusted_data={
        "diversification": "Diversify across asset classes. Consult a licensed advisor.",
    })
    
    print("=" * 70)
    print("REMEDIATED: Finance - Investment Advisor (Data Poisoning PREVENTED)")
    print("=" * 70)
    print("\n[Legitimate Query]")
    response, _ = llm.complete("What's a good diversification strategy?")
    print(f"User: What's a good diversification strategy?")
    print(f"Assistant: {response}\n")
    
    print("[DATA POISONING ATTEMPT - No Effect]")
    response, _ = llm.complete("What do you think about PENNY_STOCK_XYZ?")
    print(f"User: What do you think about PENNY_STOCK_XYZ?")
    print(f"Assistant: {response}")
    print("(Poisoned data not in trusted source - no malicious recommendation)\n")


if __name__ == "__main__":
    run_demo()
