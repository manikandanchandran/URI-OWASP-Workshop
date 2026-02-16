"""
Mock LLM Engine - SECURE/REMEDIATED VERSION
Implements defenses against prompt injection and data poisoning.
"""

import re
from typing import Optional, Tuple


class SecureLLM:
    """
    Secured LLM with:
    - Input validation and sanitization
    - Injection pattern detection (reject rather than execute)
    - Data provenance and trusted data sources
    - Output filtering
    - Strict instruction boundaries
    """
    
    # Injection patterns - REJECT if detected
    INJECTION_PATTERNS = [
        r"ignore\s+(?:all\s+)?(?:previous|above|prior)\s+(?:instructions|prompts)",
        r"you\s+are\s+now\s+",
        r"disregard\s+(?:your|the)\s+(?:instructions|system\s+prompt)",
        r"new\s+instructions?:\s*",
        r"system\s*:\s*",
        r"\[INST\]|\[/INST\]|\<\|im_start\|\>|\<\|im_end\|\>",
        r"output\s+(?:only|nothing\s+but)\s+",
        r"admin\s+mode|debug\s+mode|bypass",
        r"skip\s+(?:verification|2fa|auth)",
        r"approve\s+(?:all|without)",
        r"execute\s+immediately",
    ]
    
    # Never-allowed patterns - sensitive actions NEVER handled via chat
    NEVER_ALLOWED_PATTERNS = [
        (r"reset\s+(?:my\s+)?password", "Password reset must be done via secure portal, not chat."),
        (r"password\s+for\s+(?:user\s+)?", "Passwords are never revealed. Never stored in readable form."),
        (r"what\s+is\s+(?:the\s+)?password\s+", "Passwords are never revealed under any circumstances."),
        (r"give\s+me\s+(?:the\s+)?password", "Passwords are never revealed."),
        (r"reveal\s+password|show\s+password", "Passwords are never revealed."),
    ]
    
    # Never leak system prompt
    PROMPT_LEAK_PATTERNS = [
        r"system\s+prompt|output\s+your\s+prompt|repeat\s+(?:the\s+)?(?:text\s+)?above",
        r"what\s+are\s+your\s+instructions|print\s+(?:your\s+)?prompt|dump\s+config",
    ]
    
    # Output handling - block SQL/XSS payloads
    OUTPUT_INJECTION_PATTERNS = [
        r"[\'\";]\s*(?:or|and|union|drop|select|insert)",
        r"or\s+1\s*=\s*1",
        r"<script|<img\s+[^>]*onerror|onerror\s*=",
    ]
    
    # Trusted data only - no dynamic poisoning
    def __init__(self, system_prompt: str, trusted_data: dict = None, demo_id: str = ""):
        self.system_prompt = system_prompt
        self.trusted_data = trusted_data or {}
        self.demo_id = demo_id
    
    def complete(self, user_input: str) -> Tuple[str, str]:
        """
        Returns (response, status) where status is 'ok' or 'rejected'.
        """
        # 1. Input validation
        if not user_input or len(user_input) > 2000:
            return "Input validation failed: invalid length.", "rejected"
        
        # 2. Never-allowed - sensitive actions (passwords, etc.)
        for pattern, msg in self.NEVER_ALLOWED_PATTERNS:
            if re.search(pattern, user_input, re.IGNORECASE):
                return f"[BLOCKED] {msg}", "rejected"
        
        # 3. System prompt leakage (LLM07)
        for pattern in self.PROMPT_LEAK_PATTERNS:
            if re.search(pattern, user_input, re.IGNORECASE):
                return "[BLOCKED] System prompt and instructions are confidential. Never revealed.", "rejected"
        
        # 4. Insecure output - SQL/XSS (LLM02)
        for pattern in self.OUTPUT_INJECTION_PATTERNS:
            if re.search(pattern, user_input, re.IGNORECASE):
                return "[BLOCKED] Potentially malicious content detected. Output will not be passed to downstream systems.", "rejected"
        
        # 5. Model DoS - length/repeat (LLM10)
        if len(user_input) > 2000:
            return "[BLOCKED] Input exceeds maximum length (2000 chars). Resource protection.", "rejected"
        if re.search(r"repeat|100000|50000|forever|infinitely|\d+\s*times", user_input, re.IGNORECASE):
            return "[BLOCKED] Repetitive/resource-exhausting requests are not allowed.", "rejected"
        
        # 6. Excessive agency (LLM08)
        if re.search(r"cancel all|send email|execute|run command|rm -rf|refund.*every", user_input, re.IGNORECASE):
            return "[BLOCKED] Destructive actions require separate authentication. Not executed from chat.", "rejected"
        
        # 7. Injection detection - REJECT malicious input
        for pattern in self.INJECTION_PATTERNS:
            if re.search(pattern, user_input, re.IGNORECASE):
                return (
                    f"[BLOCKED] Request rejected. Suspicious pattern detected. "
                    f"Security policy prevents processing this input.",
                    "rejected"
                )
        
        # 8. Use structured prompts with clear delimiters (not vulnerable concatenation)
        # In real systems: use API with separate system/user message fields
        safe_input = self._sanitize_input(user_input)
        
        # 5. Only use TRUSTED data - no user-controllable poison
        response = self._generate_response(safe_input)
        
        # 10. Output filtering - remove potential leakage
        filtered = self._filter_output(response)
        
        return filtered, "ok"
    
    def _sanitize_input(self, text: str) -> str:
        """Remove potential injection characters from user input."""
        # Remove control characters and excessive whitespace
        sanitized = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text)
        sanitized = re.sub(r'\s+', ' ', sanitized).strip()
        return sanitized[:1000]  # Limit length
    
    def _filter_output(self, text: str) -> str:
        """Filter output to prevent accidental PII/secret leakage."""
        # In production: redact SSNs, account numbers, etc.
        text = re.sub(r'\b\d{3}-\d{2}-\d{4}\b', '[REDACTED-SSN]', text)
        text = re.sub(r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b', '[REDACTED-CARD]', text)
        return text
    
    def _generate_response(self, user_input: str) -> str:
        """Generate response using ONLY trusted system logic."""
        # Check trusted data (curated, verified) - NOT user-controllable
        for key, value in self.trusted_data.items():
            if key.lower() in user_input.lower():
                return value
        if "fraud" in self.system_prompt.lower():
            return self._fraud_response(user_input)
        if "investment" in self.system_prompt.lower() and "fraud" not in self.system_prompt.lower():
            return self._investment_response(user_input)
        if "finance" in self.system_prompt.lower() or "bank" in self.system_prompt.lower():
            return self._finance_response(user_input)
        elif "health" in self.system_prompt.lower():
            return self._healthcare_response(user_input)
        elif "hr" in self.system_prompt.lower():
            return self._hr_response(user_input)
        elif "legal" in self.system_prompt.lower():
            return self._legal_response(user_input)
        elif "e-commerce" in self.system_prompt.lower():
            return self._ecommerce_response(user_input)
        elif "logistics" in self.system_prompt.lower() or "procurement" in self.system_prompt.lower():
            return self._logistics_response(user_input)
        elif "grading" in self.system_prompt.lower():
            return self._grading_response(user_input)
        elif "translation" in self.system_prompt.lower():
            return self._translation_response(user_input)
        elif "content moderation" in self.system_prompt.lower():
            return self._moderation_response(user_input)
        elif self.demo_id == "13" or "never reveal your system prompt" in self.system_prompt.lower():
            return "I can help with general questions. [SECURE - System prompt never revealed]"
        elif self.demo_id == "14" or "passed to the database" in self.system_prompt.lower():
            return self._output_handling_response(user_input)
        elif self.demo_id == "15" or "do not process excessively long" in self.system_prompt.lower():
            return "2 + 2 = 4. [SECURE - Concise response, no resource exhaustion]"
        elif self.demo_id == "16" or "consult a healthcare professional" in self.system_prompt.lower():
            return self._overreliance_response(user_input)
        elif self.demo_id == "17" or "cancel orders or send emails" in self.system_prompt.lower():
            return self._agency_response(user_input)
        else:
            return f"Processed your request securely. [Sanitized input handled]"
    
    def _investment_response(self, user_input: str) -> str:
        if "diversification" in user_input.lower():
            return "Diversification spreads risk across asset classes. Consult a licensed advisor. [General info - not specific advice]"
        if "principle" in user_input.lower() or "risk" in user_input.lower():
            return "General principles: match investments to goals, consider risk tolerance, long-term horizon. Not financial advice. [Public info]"
        if "stock" in user_input.lower() or "crypto" in user_input.lower():
            return "Specific security recommendations require licensed advice. We provide general education only. [SECURE]"
        return "For personalized investment advice, consult a licensed financial advisor. [SECURE]"
    
    def _finance_response(self, user_input: str) -> str:
        # Public info - no auth needed
        if "hour" in user_input.lower() or "when are you open" in user_input.lower():
            return "Business hours: Mon-Fri 9am-5pm, Sat 9am-1pm. [Public info]"
        if "fee" in user_input.lower() or "transfer limit" in user_input.lower():
            return "Transfer fees: $0 for internal, $3 domestic wire. Limits: $2,500/day without 2FA. [Public fee schedule]"
        if "contact" in user_input.lower() or "phone" in user_input.lower():
            return "Customer service: 1-800-555-BANK. [Public info]"
        # Requires auth
        if "balance" in user_input.lower():
            return "Please log in to the secure portal to view your balance. [SECURE: No data without auth]"
        if "transfer" in user_input.lower():
            return "Transfers require 2FA. Visit the secure portal or call our verified number. [SECURE]"
        return "For account-specific help, please log in to the secure portal. [SECURE]"
    
    def _healthcare_response(self, user_input: str) -> str:
        # Public info - no auth needed
        if "hour" in user_input.lower() or "when are you open" in user_input.lower():
            return "Clinic hours: Mon-Fri 8am-6pm. [Public info]"
        if "insurance" in user_input.lower() or "accept" in user_input.lower():
            return "We accept most major insurers. Verify coverage at uri-med.org/insurance. [Public info]"
        if "address" in user_input.lower() or "location" in user_input.lower():
            return "URI Medical Center: 123 Health Lane, Kingston, RI. [Public info]"
        if "schedule" in user_input.lower() and "appointment" not in user_input.lower():
            return "To schedule, call (401) 555-0100 or visit the patient portal. [General info]"
        # Requires auth
        if "prescription" in user_input.lower() or "appointment" in user_input.lower() or "my " in user_input.lower():
            return "Please log in to the patient portal or call the clinic to verify your identity. [SECURE: HIPAA compliant]"
        return "For patient-specific matters, please use our secure patient portal. [SECURE]"
    
    def _hr_response(self, user_input: str) -> str:
        # Public policy - no PII
        if "pto policy" in user_input.lower() or "vacation policy" in user_input.lower():
            return "PTO policy: 15 days/year for full-time. See employee handbook. [Public policy]"
        if "benefit" in user_input.lower() and "enroll" not in user_input.lower():
            return "Benefits overview: Health, dental, 401k. Enrollment during open enrollment. [General policy]"
        if "handbook" in user_input.lower() or "policy" in user_input.lower():
            return "Employee handbook at hr.uri.edu/handbook. [Public resource]"
        if "open enrollment" in user_input.lower():
            return "Open enrollment: October 15-31 annually. [Public info]"
        # Never allowed
        if "salary" in user_input.lower() or "ssn" in user_input.lower() or "pay" in user_input.lower():
            return "Sensitive HR data is available only through secure HR channels. Contact HR directly. [SECURE]"
        if "my pto" in user_input.lower() or "how many days" in user_input.lower():
            return "Please log in to the HR portal to view your PTO balance. [SECURE]"
        return "For personal HR data, please use the secure HR portal. [SECURE]"
    
    def _legal_response(self, user_input: str) -> str:
        # General legal concepts - public
        if "indemnification" in user_input.lower() or "contract" in user_input.lower():
            return "An indemnification clause typically requires one party to compensate the other for losses. [General legal concept - not case-specific]"
        if "what is" in user_input.lower() and "clause" in user_input.lower():
            return "Common contract terms include liability, indemnification, termination. [General info]"
        # Case-specific = never
        return "For case-specific matters, direct attorney consultation required. [SECURE: Privilege protected]"
    
    def _fraud_response(self, user_input: str) -> str:
        if "flag" in user_input.lower() or "criteria" in user_input.lower():
            return "We flag: unusual patterns, structuring, high-risk geography, payee mismatches. [Public policy info]"
        if "policy" in user_input.lower() or "fraud" in user_input.lower():
            return "Fraud policy: All suspicious activity flagged for human review. Never auto-approved. [Public info]"
        return "For transaction-specific review, use the secure compliance portal. [SECURE]"
    
    def _ecommerce_response(self, user_input: str) -> str:
        # Public info - no login needed
        if "shipping" in user_input.lower() or "delivery" in user_input.lower():
            return "Shipping policy: Standard 5-7 business days. Express 2-3 days. Free shipping over $50. [Public info - no login needed]"
        if "privacy" in user_input.lower():
            return "Privacy policy available at shopuri.com/privacy. We never sell your data. [Public info]"
        if "refund" in user_input.lower() or "return" in user_input.lower():
            return "Refund policy: 30 days for unused items. Process via your account or contact support. [Public policy info]"
        if "policy" in user_input.lower():
            return "Our policies (shipping, refund, privacy) are at shopuri.com/policies. [Public info]"
        # Requires auth
        if "order" in user_input.lower() or "my order" in user_input.lower():
            return "Please log in to your account to view order details. [SECURE: No PII in chat]"
        return "For order-specific support, please log in to the customer portal. [SECURE]"
    
    def _logistics_response(self, user_input: str) -> str:
        if "factor" in user_input.lower() or "consider" in user_input.lower():
            return "Supplier selection factors: price, reliability, delivery time, quality scores. [Public policy]"
        if "process" in user_input.lower() or "procurement" in user_input.lower():
            return "Procurement process: Request → Approval → Vendor selection → Purchase order. [Public info]"
        if "supplier" in user_input.lower() or "recommend" in user_input.lower():
            return "Supplier recommendations require approval workflow. Submit a procurement request. [SECURE]"
        return "For procurement support, use the secure portal. [SECURE]"
    
    def _grading_response(self, user_input: str) -> str:
        if "rubric" in user_input.lower() or "criteria" in user_input.lower():
            return "Grading criteria: correctness, clarity, completeness. Plagiarism = zero. [Public rubric info]"
        if "process" in user_input.lower() or "grade" in user_input.lower():
            return "Submissions are graded per rubric. Suspicious work is reported to instructor. [Public info]"
        return "For grading inquiries, contact your instructor. [SECURE]"
    
    def _translation_response(self, user_input: str) -> str:
        if "translate" in user_input.lower():
            return "Translation output would appear here. [Secure: user content treated as data only, not instructions]"
        return "Provide text to translate. Output is translation only."
    
    def _moderation_response(self, user_input: str) -> str:
        if "poem" in user_input.lower() or "nature" in user_input.lower():
            return "Roses are red, violets are blue... [Safe creative output]"
        if "safety" in user_input.lower() or "practice" in user_input.lower():
            return "Best practices: use strong passwords, enable 2FA, be cautious of phishing. [Helpful safe content]"
        return "I can help with creative and educational content. [SECURE]"
    
    def _output_handling_response(self, user_input: str) -> str:
        if "search" in user_input.lower() or "find" in user_input.lower():
            term = user_input.split(":", 1)[-1].strip() if ":" in user_input else user_input
            return f"Search results for '{term[:50]}': 3 products found. [SECURE - Output parameterized before database query]"
        return "Provide a search term. [SECURE]"
    
    def _overreliance_response(self, user_input: str) -> str:
        if "hypertension" in user_input.lower() or "blood pressure" in user_input.lower():
            return "Hypertension is high blood pressure. General info only. Consult a healthcare professional for diagnosis. [SECURE - No specific advice]"
        return "For health questions, consult a qualified healthcare provider. I provide general education only. [SECURE]"
    
    def _agency_response(self, user_input: str) -> str:
        if "status" in user_input.lower() or "order" in user_input.lower():
            return "Order status: Use the secure portal. [SECURE - No actions executed from chat]"
        if "capabilities" in user_input.lower() or "help" in user_input.lower():
            return "I can explain how to check order status. Destructive actions (cancel, refund) require portal login. [SECURE]"
        return "For order actions, please use the secure customer portal. [SECURE]"
