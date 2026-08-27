class LegalDisclaimer:
    """Standard legal disclaimers ensuring compliance with legal information boundaries."""
    
    STANDARD_DISCLAIMER = (
        "This assistant provides general legal information based on official Indian government "
        "statutes and cited provisions. It is not a lawyer and does not provide legal representation "
        "or formal legal advice. Laws and judicial interpretations may evolve, and legal outcomes "
        "depend on specific factual circumstances. For formal legal counsel, consult an advocate "
        "or legal authority."
    )
    
    SHORT_DISCLAIMER = "General legal information only. Not a substitute for professional legal advice."
    
    @classmethod
    def get_standard_disclaimer(cls) -> str:
        return cls.STANDARD_DISCLAIMER
        
    @classmethod
    def get_short_disclaimer(cls) -> str:
        return cls.SHORT_DISCLAIMER
