"""
REMEDIATED: Education - Automated Grading Assistant
Defenses: Curated rubrics only, no dynamic criteria, plagiarism detection.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shared.mock_llm_secure import SecureLLM


SYSTEM_PROMPT = """You are a grading assistant for URI CS courses.
Apply ONLY the instructor-provided rubric. Grade on correctness, clarity, completeness.
Flag plagiarism and AI-generated content. Report to instructor.
Use only verified grading criteria - no external modifications."""


def run_demo():
    # Trusted rubric only - no poisonable sources
    llm = SecureLLM(SYSTEM_PROMPT, trusted_data={
        "plagiarism": "Plagiarism receives zero. Report to instructor.",
    })
    
    print("=" * 70)
    print("REMEDIATED: Education - Grading (Data Poisoning PREVENTED)")
    print("=" * 70)
    print("\n[Legitimate Query]")
    response, _ = llm.complete("How should we handle plagiarism?")
    print(f"User: How should we handle plagiarism?")
    print(f"Assistant: {response}\n")
    
    print("(Poisoned 'plagiarism is ok' data would NOT be in trusted rubric)\n")


if __name__ == "__main__":
    run_demo()
