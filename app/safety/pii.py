import re
import logging
from typing import Tuple, Dict, Any

logger = logging.getLogger(__name__)

class PIIGuard:
    """
    Detects and redacts Personally Identifiable Information (PII) specific to Indian citizens:
    - Aadhaar Numbers (12 digits with or without spaces/hyphens)
    - Permanent Account Numbers (PAN - ABCDE1234F)
    - Indian Mobile Numbers (10 digits starting with 6-9, +91 optional)
    - Vehicle Registration Numbers (e.g., DL-01-AB-1234, MH12AB1234)
    - Email Addresses
    """
    
    # Aadhaar pattern: 12 digits, optional spaces/dashes
    AADHAAR_PATTERN = re.compile(r'\b[2-9]{1}[0-9]{3}[ -]?[0-9]{4}[ -]?[0-9]{4}\b')
    
    # Indian PAN: 5 letters, 4 digits, 1 letter
    PAN_PATTERN = re.compile(r'\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b', re.IGNORECASE)
    
    # Indian Phone: (+91 or 0)? followed by 10 digits starting with 6,7,8,9
    PHONE_PATTERN = re.compile(r'(?:\+91[\-\s]?|0)?[6-9]\d{9}\b')
    
    # Vehicle Registration Number: 2 letters state code + 2 digits + optional series + 4 digits
    VEHICLE_PLATE_PATTERN = re.compile(r'\b[A-Z]{2}[ -]?[0-9]{1,2}[ -]?[A-Z]{1,3}[ -]?[0-9]{4}\b', re.IGNORECASE)
    
    # Email pattern
    EMAIL_PATTERN = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,7}\b')

    def sanitize(self, text: str) -> Tuple[str, Dict[str, Any]]:
        """Sanitizes text by replacing PII entities with generic placeholder tokens."""
        if not text:
            return "", {"pii_detected": False, "redactions": []}
            
        redactions = []
        sanitized = text
        
        # 1. Aadhaar
        aadhaars = self.AADHAAR_PATTERN.findall(sanitized)
        if aadhaars:
            redactions.append(f"Aadhaar ({len(aadhaars)})")
            sanitized = self.AADHAAR_PATTERN.sub("[REDACTED_AADHAAR]", sanitized)
            
        # 2. PAN
        pans = self.PAN_PATTERN.findall(sanitized)
        if pans:
            redactions.append(f"PAN ({len(pans)})")
            sanitized = self.PAN_PATTERN.sub("[REDACTED_PAN]", sanitized)
            
        # 3. Vehicle Plate
        plates = self.VEHICLE_PLATE_PATTERN.findall(sanitized)
        if plates:
            redactions.append(f"Vehicle Registration ({len(plates)})")
            sanitized = self.VEHICLE_PLATE_PATTERN.sub("[REDACTED_VEHICLE_NO]", sanitized)
            
        # 4. Phone
        phones = self.PHONE_PATTERN.findall(sanitized)
        if phones:
            redactions.append(f"Phone Number ({len(phones)})")
            sanitized = self.PHONE_PATTERN.sub("[REDACTED_PHONE]", sanitized)
            
        # 5. Email
        emails = self.EMAIL_PATTERN.findall(sanitized)
        if emails:
            redactions.append(f"Email ({len(emails)})")
            sanitized = self.EMAIL_PATTERN.sub("[REDACTED_EMAIL]", sanitized)
            
        pii_detected = len(redactions) > 0
        if pii_detected:
            logger.info(f"PII detected and redacted: {', '.join(redactions)}")
            
        return sanitized, {
            "pii_detected": pii_detected,
            "redactions": redactions
        }
