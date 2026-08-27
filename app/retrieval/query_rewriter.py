import re
from typing import List, Dict, Any

class LegalQueryRewriter:
    """
    Query Understanding & Rewriter module.
    Translates citizen situational distress queries into precise legal statutory concepts.
    """
    
    EXPANSION_RULES = [
        # Traffic stops, key snatching & police bullying
        (
            re.compile(r'(?:traffic|police|cop|officer).*?(?:key|snatch|take|hand|force|pull)', re.IGNORECASE),
            "Section 207A Section 207 Section 130 vehicle stoppage inspection key removal detain seize police officer in uniform powers badge challan memo"
        ),
        (
            re.compile(r'towing|tow.*?(?:car|bike|vehicle|occupant|inside)', re.IGNORECASE),
            "Section 207A Section 207 towing vehicle occupant seated illegal seizure memo"
        ),
        (
            re.compile(r'seiz(?:e|ing)\s+(?:licence|license|rc|paper|document|phone)', re.IGNORECASE),
            "Section 206 Section 130 power of police officer to impound document driving licence receipt acknowledgment"
        ),
        (
            re.compile(r'digilocker|mparivahan|digital\s+(?:licence|license|rc)', re.IGNORECASE),
            "Section 130 duty to produce licence electronic form DigiLocker mParivahan digital document validity"
        ),
        (
            re.compile(r'drunk|alcohol|breath|drink\s+(?:and\s+drive|driving)|bac', re.IGNORECASE),
            "Section 185 driving by a drunken person breath analyser penalty fine imprisonment disposable nozzle"
        ),
        (
            re.compile(r'helmet|two\s*wheeler|headgear', re.IGNORECASE),
            "Section 129 Section 194D wearing of protective headgear helmet fine disqualification turban exemption"
        ),
        # Physical Assault, hurt, threats, violence
        (
            re.compile(r'assault(?:ed)?|hit|beat(?:en)?|attack(?:ed)?|slap(?:ped)?|punched|physical\s+violence', re.IGNORECASE),
            "Section 351 Section 352 Section 323 Section 53 Bharatiya Nyaya Sanhita assault criminal force causing hurt Medico-Legal Examination MLC hospital FIR"
        ),
        (
            re.compile(r'threat(?:en(?:ed)?)?|blackmail|extort|kill\s+threat|intimidat', re.IGNORECASE),
            "Section 503 Section 384 criminal intimidation extortion blackmail threat to injury FIR police complaint 112"
        ),
        (
            re.compile(r'self\s*defense|private\s+defense|defend\s+myself', re.IGNORECASE),
            "Section 96 right of private defense self defense person property proportionate force"
        ),
        # Police arrest, search, detention, fake threats
        (
            re.compile(r'arrest(?:ed)?|police\s+station|custody|detain|lock\s*up', re.IGNORECASE),
            "Section 41 Section 50 Section 50A Section 51 Section 57 Code of Criminal Procedure BNSS arrest without warrant grounds bail relative magistrate 24 hours"
        ),
        (
            re.compile(r'refus(?:e|ing)\s+(?:to\s+file\s+)?fir|no\s+fir|police\s+not\s+writing', re.IGNORECASE),
            "Section 154 Section 166A mandatory registration of FIR Zero FIR Police Complaints Authority SP complaint"
        ),
        (
            re.compile(r'woman|female|night\s+arrest|sunset|sunrise', re.IGNORECASE),
            "Section 51 female search woman arrest sunset sunrise female officer decency magistrate permission"
        ),
        # Cyber scams, digital arrest, fake police video calls
        (
            re.compile(r'digital\s+arrest|cbi\s+call|parcel|drugs\s+in\s+parcel|customs\s+call|fake\s+police', re.IGNORECASE),
            "Section 66D Section 66C Information Technology Act cheating by personation digital arrest fake police extortion 1930 cybercrime"
        ),
        (
            re.compile(r'hack(?:ing|ed)|otp|upi\s+fraud|phishing|stolen\s+money|bank\s+fraud', re.IGNORECASE),
            "Section 43 Section 66 Section 66C Information Technology Act cyber fraud helpline 1930 cybercrime portal"
        ),
        # Consumer issues
        (
            re.compile(r'defective\s+(?:product|item|phone|goods)|online\s+(?:order|shopping|refund)|e-commerce', re.IGNORECASE),
            "Section 2 Section 35 Section 84 Consumer Protection Act consumer rights complaint product liability unfair trade practice e-Daakhil"
        )
    ]

    def rewrite(self, query: str) -> str:
        if not query:
            return ""
        expanded_terms = []
        for pattern, replacement in self.EXPANSION_RULES:
            if pattern.search(query):
                expanded_terms.append(replacement)
        if expanded_terms:
            return f"{query} {' '.join(expanded_terms)}"
        return query
