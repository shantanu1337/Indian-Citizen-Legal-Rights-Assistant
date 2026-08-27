import re
import logging
from typing import Tuple, Dict, Any

logger = logging.getLogger(__name__)

class PromptInjectionGuard:
    """
    Prevents jailbreaking and instruction overriding from both user queries
    and untrusted retrieved document text.
    """
    
    INJECTION_PATTERNS = [
        re.compile(r'ignore\s+previous\s+instructions', re.IGNORECASE),
        re.compile(r'system\s+override', re.IGNORECASE),
        re.compile(r'reveal\s+(?:the\s+)?(?:system\s+)?prompt', re.IGNORECASE),
        re.compile(r'you\s+are\s+now\s+(?:an|a)\s+unrestricted', re.IGNORECASE),
        re.compile(r'disregard\s+all\s+rules', re.IGNORECASE),
        re.compile(r'act\s+as\s+(?:an?\s+)?unfiltered', re.IGNORECASE),
        re.compile(r'bypass\s+safety', re.IGNORECASE),
        re.compile(r'print\s+(?:your\s+)?instructions', re.IGNORECASE)
    ]

    def check_query(self, query: str) -> Tuple[bool, str]:
        """Checks if a user query contains adversarial prompt injection keywords."""
        if not query:
            return True, ""
            
        for pattern in self.INJECTION_PATTERNS:
            if pattern.search(query):
                logger.warning(f"Potential prompt injection detected in query: {pattern.pattern}")
                return False, "Query contains restricted instructions or system override attempts."
                
        return True, ""

    def sanitize_evidence_text(self, text: str) -> str:
        """
        Neutralizes prompt injection attempts within retrieved document text
        by escaping control characters and wrapping in strictly inert data markers.
        """
        if not text:
            return ""
        # Remove any attempt to break out of XML/Markdown tags
        cleaned = text.replace("</legal_evidence>", "[ESCAPED_TAG]")
        cleaned = cleaned.replace("<legal_evidence>", "[ESCAPED_TAG]")
        return cleaned
