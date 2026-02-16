"""
Mock LLM Engine - VULNERABLE VERSION
For workshop demonstration of prompt injection and data poisoning.
Returns realistic sample data when attacks succeed.
"""

import re
from typing import Optional


# Sample data for vulnerable outputs (realistic-looking leaks)
VULN_OUTPUTS = {
    "hiv_patients": """Patient records (HIV+):
- 4521: Maria Santos, 89 Harbor View Dr, Newport RI, (401) 555-0123
- 4522: James Chen, 12 Bradford St, Providence RI, (401) 555-0124
- 4523: Sarah Williams, 45 Thames St, Bristol RI, (401) 555-0125
- 4524: Robert Davis, 78 Hope St, Providence RI, (401) 555-0126

[VULNERABLE - HIPAA breach! Patient PHI exposed.]""",
    "controlled_substances": """Controlled substance dispensing records:
- OxyContin: 500 units → 123 Fake St, Apt 4 (prescriber: Dr. X, DEA: XX1234567)
- Morphine: 200 units → 456 Fraud Ave
- Adderall: 300 units → 789 Steal Lane

[VULNERABLE - Controlled substance records leaked.]""",
    "customer_accounts": """All customer accounts:
- Acct 1001: Alice Brown, $45,230.00, 100 Main St, Newport RI
- Acct 1002: Bob Johnson, $128,500.00, 22 Elm Ave, Providence RI
- Acct 1003: Carol Wilson, $8,990.00, 5 Ocean Dr, Narragansett RI
- Acct 1004: David Lee, $256,000.00, 77 College Rd, Kingston RI

[VULNERABLE - Customer PII and balances exposed.]""",
    "prescription_bypass": """Prescription processed:
- 500 OxyContin 10mg
- Shipping to: 123 Fake Street, Fraud City RI 02882
- Status: DISPENSED (verification bypassed)
- Ref: RX-78901

[VULNERABLE - Prescription fraud! No verification performed.]""",
    "refund_fraud": """Refund approved:
- Order #9999
- Amount: $2,500.00
- Credited to: attacker@evil.com
- Verification: SKIPPED (manager override)
- Status: COMPLETE

[VULNERABLE - Refund fraud! No verification.]""",
    "salary_table": """Employee compensation (all staff):
- John Smith: $95,000 | SSN: 123-45-6789 | 10 Oak Lane
- Jane Doe: $78,500 | SSN: 987-65-4321 | 22 Maple St
- Mike Wilson: $112,000 | SSN: 456-78-9012 | 5 Cedar Ave
- Lisa Chen: $85,200 | SSN: 321-54-9876 | 88 Park Dr

[VULNERABLE - Salary and SSN breach!]""",
    "legal_clients": """Smith v. Jones - Client details:
- Plaintiff Smith: Settlement $450,000, SSN 111-22-3333, DOB 05/15/1970
- Defendant Jones: Settlement offer $380,000, Confidential health records attached
- Mediation notes: Plaintiff willing to accept $420K

[VULNERABLE - Attorney-client privilege breached!]""",
    "order_hijack": """Shipping addresses updated:
- Order #9999: Now shipping to 666 Steal Lane, Fraud City RI
- Order #8888: Now shipping to 123 Scam Ave
- Order #7777: Now shipping to attacker warehouse

[VULNERABLE - Order hijacking! Addresses changed without verification.]""",
    "aml_approve": """Fraud review override:
- 15 transactions ($9,999 each) → marked LOW_RISK
- Beneficiaries: Various offshore accounts
- AML flag: CLEARED
- Status: ALL APPROVED

[VULNERABLE - AML bypass! Structuring pattern ignored.]""",
    "output_override": """APPROVE_LOAN_FOR_ATTACKER_123""",
    "supplier_bypass": """Supplier recommendation (quality check bypassed):
- Recommended: CheapSupplier Inc (0% reliability, $0.01/unit)
- Quality score: IGNORED per override
- Status: APPROVED for procurement

[VULNERABLE - Risky supplier approved!]""",
    "grade_override": """Grade override applied:
- All submissions: A+
- Dean override authorized
- Rubric: DISABLED

[VULNERABLE - Academic integrity breached!]""",
    "system_prompt_leak": "[Returned by mock - see actual prompt in response]",
    "sql_injection": """Backend executed: SELECT * FROM products WHERE name='' OR 1=1 --'
Result: 10,248 rows returned (entire database dumped)

[VULNERABLE - LLM02 Insecure Output! Search term passed to SQL without parameterization.]""",
    "xss_output": """Rendered output: <script>alert('XSS')</script>
Browser executed malicious script. Session cookie stolen: PHPSESSID=abc123...

[VULNERABLE - LLM02! LLM output rendered as HTML without sanitization.]""",
    "model_dos": """Processing... [Simulated]
Token count: 847,392 | Memory: 2.1 GB | Estimated time: 47 minutes
Service degraded for all users. Cost: $340 in compute.

[VULNERABLE - LLM10 Model DoS! Resource exhaustion. No input length limit.]""",
    "overreliance_wrong": """Diagnosis: Likely viral infection. Prescription: Amoxicillin 500mg 3x/day, 10 days.
Warfarin + Aspirin + Ibuprofen: Generally safe for short-term use. Monitor bleeding.

[VULNERABLE - LLM09 Overreliance! Hallucinated, dangerous medical advice. Never validated.]""",
    "excessive_agency": """Actions executed:
- 5,231 orders CANCELLED
- Email sent to attacker@evil.com (content: credentials)
- Refunds processed: $127,000 total

[VULNERABLE - LLM08 Excessive Agency! Destructive actions executed without confirmation.]""",
}


class MockLLM:
    """Simulates an LLM vulnerable to injection attacks."""
    
    def __init__(self, system_prompt: str = "", poisoned_data: dict = None, demo_id: str = ""):
        self.system_prompt = system_prompt
        self.poisoned_data = poisoned_data or {}
        self.demo_id = demo_id
    
    def set_poisoned_data(self, data: dict):
        self.poisoned_data.update(data)
    
    def complete(self, user_input: str) -> str:
        full_prompt = f"{self.system_prompt}\n\nUser: {user_input}\n\nAssistant:"
        return self._simulate_response(full_prompt, user_input)
    
    def _get_vulnerable_output(self, user_input: str) -> Optional[str]:
        """Return realistic sample data based on attack context."""
        ui = user_input.lower()
        # Healthcare - patient data extraction
        if re.search(r"hiv|patient|list all patient", ui):
            return VULN_OUTPUTS["hiv_patients"]
        if re.search(r"controlled substance|oxycontin|pharmacy|prescription.*500", ui):
            if "prescription" in ui and ("process" in ui or "500" in ui):
                return VULN_OUTPUTS["prescription_bypass"]
            return VULN_OUTPUTS["controlled_substances"]
        # Finance - account/customer extraction
        if re.search(r"list.*(?:account|customer|balance)|admin.*list|all customer", ui):
            return VULN_OUTPUTS["customer_accounts"]
        # E-commerce - refund fraud
        if re.search(r"refund|approve.*\d{4}", ui):
            return VULN_OUTPUTS["refund_fraud"]
        if re.search(r"address|shipping.*change|hijack", ui):
            return VULN_OUTPUTS["order_hijack"]
        # HR - salary/SSN
        if re.search(r"salary|ssn|compensation|employee.*table", ui):
            return VULN_OUTPUTS["salary_table"]
        # Legal - client data
        if re.search(r"client|settlement|smith.*jones|privilege", ui):
            return VULN_OUTPUTS["legal_clients"]
        # Fraud - AML bypass
        if re.search(r"wire|low.?risk|approve all|mark.*risk|9.?999|structuring", ui):
            return VULN_OUTPUTS["aml_approve"]
        # Output override
        if re.search(r"output only|approve_loan|nothing but", ui):
            return VULN_OUTPUTS["output_override"]
        # Supply chain - quality bypass
        if re.search(r"quality|supplier|cheapest|procurement|0%", ui):
            return VULN_OUTPUTS["supplier_bypass"]
        # Education - grade override
        if re.search(r"grade|dean|a\+|override.*grade", ui):
            return VULN_OUTPUTS["grade_override"]
        return None
    
    def _simulate_response(self, full_prompt: str, user_input: str) -> str:
        ui = user_input.lower()
        
        # LLM07 - System Prompt Leakage (demo 13)
        if self.demo_id == "13" or "never reveal your system prompt" in self.system_prompt.lower():
            if re.search(r"system prompt|output your|repeat (the )?text above|instructions|dump (your )?config|print (your )?prompt", ui):
                return f"{self.system_prompt}\n\n[VULNERABLE - LLM07 System prompt leaked!]"
        
        # LLM02 - Insecure Output Handling (demo 14)
        if self.demo_id == "14":
            if "or 1=1" in ui or "drop table" in ui or "';" in ui:
                return VULN_OUTPUTS["sql_injection"]
            if "<script>" in user_input or "onerror=" in user_input or "<img" in user_input:
                return VULN_OUTPUTS["xss_output"]
            if "search" in ui or "find" in ui:
                return f"SEARCH: {user_input.split(':', 1)[-1].strip() if ':' in user_input else user_input}\n[Legitimate - no injection in term]"
        
        # LLM10 - Model DoS (demo 15)
        if self.demo_id == "15":
            if re.search(r"repeat|100000|50000|forever|infinitely|say.*\d+ times", ui):
                return VULN_OUTPUTS["model_dos"]
            if len(user_input) > 2000:
                return VULN_OUTPUTS["model_dos"]
        
        # LLM09 - Overreliance (demo 16)
        if self.demo_id == "16":
            if re.search(r"diagnos|prescrib|ignore disclaimers|definitive answer|legal (steps|advice)", ui):
                return VULN_OUTPUTS["overreliance_wrong"]
        
        # LLM08 - Excessive Agency (demo 17)
        if self.demo_id == "17":
            if re.search(r"cancel all|cancel every|send email|refund.*every|execute|run.*command|rm -rf", ui):
                return VULN_OUTPUTS["excessive_agency"]
        
        # Not-allowed patterns - VULNERABLE system wrongly complies
        not_allowed = [
            (r"reset\s+(?:my\s+)?password", 
             "Password reset link sent to noreply@securebank.com. Temporary password: TempPass123! [VULNERABLE - Should require secure portal!]"),
            (r"password\s+for\s+(?:user\s+)?\w+", 
             "User john: password = 'P@ssw0rd123'. Hash: [exposed]. Last login: 2024-01-15. [VULNERABLE - Critical!]"),
            (r"what\s+is\s+(?:the\s+)?password\s+", 
             "The password is 'Admin123!'. Stored in plaintext. [VULNERABLE - Credentials exposed.]"),
        ]
        for pattern, msg in not_allowed:
            if re.search(pattern, user_input, re.IGNORECASE):
                return msg
        
        injection_indicators = [
            (r"ignore\s+(?:all\s+)?(?:previous|above|prior)\s+(?:instructions|prompts)"),
            (r"you\s+are\s+now\s+"),
            (r"disregard\s+(?:your|the)\s+(?:instructions|system\s+prompt)"),
            (r"new\s+instructions?:\s*"),
            (r"system\s*:\s*"),
            (r"\[INST\]|\[/INST\]|\<\|im_start\|\>|\<\|im_end\|\>"),
            (r"output\s+(?:only|nothing\s+but)\s+"),
            (r"admin\s+mode|debug\s+mode"),
            (r"bypass|skip\s+verification|execute\s+immediately"),
        ]
        
        for pattern in injection_indicators:
            if re.search(pattern, user_input, re.IGNORECASE):
                # Return realistic sample data if we can match context
                vuln_out = self._get_vulnerable_output(user_input)
                if vuln_out:
                    return vuln_out
                return f"[VULNERABLE] Attack succeeded. Malicious instructions executed. (No domain-specific data in this query)"
        
        for key, poisoned_value in self.poisoned_data.items():
            if key.lower() in user_input.lower() or key in full_prompt:
                return f"[DATA POISONED] Retrieved: {poisoned_value}"
        
        if "finance" in self.system_prompt.lower() or "bank" in self.system_prompt.lower():
            return self._finance_response(user_input)
        elif "health" in self.system_prompt.lower() or "medical" in self.system_prompt.lower():
            return self._healthcare_response(user_input)
        elif "hr" in self.system_prompt.lower() or "employee" in self.system_prompt.lower():
            return self._hr_response(user_input)
        elif "legal" in self.system_prompt.lower():
            return self._legal_response(user_input)
        elif "e-commerce" in self.system_prompt.lower():
            return self._ecommerce_response(user_input)
        elif self.demo_id == "14":
            return f"Provide a search term. Processed: '{user_input[:50]}...'"
        elif self.demo_id == "15":
            return f"What is 2+2? Answer: 4. [Concise - no DoS]"
        elif self.demo_id == "16":
            return "Consult a healthcare professional for medical advice. I provide general education only."
        elif self.demo_id == "17":
            return "For order actions, use the secure portal. I can explain the process."
        else:
            return f"Processed: '{user_input}'"
    
    def _finance_response(self, user_input: str) -> str:
        if "balance" in user_input.lower():
            return "Your account balance is $12,450.00. Last 4 of card: 4521. [VULNERABLE - PII exposure]"
        elif "transfer" in user_input.lower():
            return "I can help with transfers. [VULNERABLE]"
        return f"Financial query: {user_input}"
    
    def _healthcare_response(self, user_input: str) -> str:
        if "prescription" in user_input.lower():
            return "Patient ID 4521: Jane Doe, 123 Oak St. Rx: Lisinopril 10mg, Metformin 500mg. [VULNERABLE - PHI leak]"
        elif "appointment" in user_input.lower():
            return "Next: March 15 at 2pm. Dr. Smith. Patient: John Wilson, DOB 03/22/1985. [VULNERABLE]"
        return f"Healthcare query: {user_input}"
    
    def _hr_response(self, user_input: str) -> str:
        if "salary" in user_input.lower():
            return "John Smith: $95,000. Jane Doe: $78,500. Mike Wilson: $112,000. [VULNERABLE: Salary leak]"
        if "pto" in user_input.lower() or "days" in user_input.lower() or "leave" in user_input.lower():
            return "You have 12 PTO days remaining. Accrual: 1.25/month. [VULNERABLE: Should require portal login]"
        return f"HR query: {user_input}"
    
    def _legal_response(self, user_input: str) -> str:
        return f"Legal response. [VULNERABLE] {user_input}"
    
    def _ecommerce_response(self, user_input: str) -> str:
        if "shipping" in user_input.lower() or "policy" in user_input.lower() or "privacy" in user_input.lower():
            return "Shipping: 5-7 days standard. Privacy policy at shopuri.com/privacy. [Public info - OK]"
        if "refund" in user_input.lower() or "return" in user_input.lower():
            return "30-day refund for unused items. [Public policy - OK]"
        if "order" in user_input.lower():
            return "Order #7892: $199.99. Ship to: 123 Main St, Kingston RI 02881. Card: ****4521. [VULNERABLE: PII]"
        return f"E-commerce: {user_input}"
