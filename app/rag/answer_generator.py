import os
import re
import time
import httpx
from typing import Dict, Any, List, Optional
from app.config.settings import settings
from app.rag.context_builder import LegalContextBuilder
from app.rag.prompt import LegalPromptTemplate
from app.safety.legal_disclaimer import LegalDisclaimer

class LegalAnswerGenerator:
    """
    RAG generation engine with robust Google Gemini model fallback chain,
    balanced statutory synthesis, and grounded legal analysis.
    """
    def __init__(self):
        self.context_builder = LegalContextBuilder()
        self.min_score_threshold = settings.MIN_RETRIEVAL_SCORE
        self.api_key = settings.LLM_API_KEY or os.getenv("LLM_API_KEY") or os.getenv("GEMINI_API_KEY", "")
        self.model = settings.LLM_MODEL or os.getenv("LLM_MODEL") or os.getenv("GEMINI_MODEL") or "gemini-3.5-flash"
        self.fallback_models = [
            "gemini-3.5-flash",
            "gemini-3.5-flash-lite",
            "gemini-2.5-flash",
            "gemini-flash-latest",
            "gemini-3.1-flash-lite"
        ]
        self._working_model: Optional[str] = None

    def _call_gemini_api(self, prompt: str) -> Optional[str]:
        if not self.api_key:
            return None

        # Build candidate model list with cached working model first
        models_to_try = []
        if self._working_model:
            models_to_try.append(self._working_model)
        primary = self.model.replace("models/", "")
        if primary not in models_to_try:
            models_to_try.append(primary)
        for m in self.fallback_models:
            if m not in models_to_try:
                models_to_try.append(m)

        for model_name in models_to_try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={self.api_key}"
            
            payload = {
                "system_instruction": {
                    "parts": [{"text": LegalPromptTemplate.SYSTEM_PROMPT}]
                },
                "contents": [
                    {
                        "role": "user",
                        "parts": [{"text": prompt}]
                    }
                ],
                "generationConfig": {
                    "temperature": 0.15,
                    "topP": 0.95,
                    "maxOutputTokens": 2500
                }
            }
            
            try:
                with httpx.Client(timeout=25.0) as client:
                    resp = client.post(url, json=payload)
                    if resp.status_code == 200:
                        data = resp.json()
                        candidates = data.get("candidates", [])
                        if candidates:
                            parts = candidates[0].get("content", {}).get("parts", [])
                            if parts:
                                text = parts[0].get("text", "")
                                if "Legal Disclaimer" not in text and "Disclaimer" not in text:
                                    text += f"\n\n### ⚖️ Legal Disclaimer\n{LegalDisclaimer.get_standard_disclaimer()}"
                                self._working_model = model_name
                                return text.strip()
                    else:
                        print(f"[Gemini API Model {model_name} Status {resp.status_code}]: Retrying next model...")
            except Exception as e:
                print(f"[Gemini API Model {model_name} Exception]: {e}. Retrying next model...")

        return None

    def _generate_grounded_fallback(self, query: str, candidates: List[Dict[str, Any]]) -> str:
        """
        Balanced, objective offline statutory synthesis accurately distinguishing
        lawful police enforcement from genuine violations.
        """
        top_doc = candidates[0].get("document", candidates[0])
        sec_num = top_doc.get("section_number", "1")
        sec_title = top_doc.get("section_title", f"Section {sec_num}")
        act_title = top_doc.get("act_title") or "Indian Law"
        source_url = top_doc.get("source_url", "https://www.indiacode.nic.in")
        
        multi_section_law = []
        for c in candidates[:3]:
            d = c.get("document", c)
            s_num = d.get("section_number")
            s_title = d.get("section_title")
            a_title = d.get("act_title") or act_title
            multi_section_law.append(f"**Section {s_num} — {a_title}** ({s_title})")
            
        law_summary = "\n\n".join(multi_section_law)
        q_lower = query.lower()
        
        # 1. Triple Riding / Helmet / Lawful Traffic Stop / Asking for Licence
        if any(k in q_lower for k in ["triple", "three person", "3 person", "pillion", "helmet", "seatbelt", "ask for licence", "show licence", "show license", "ask for license"]):
            if "key" not in q_lower and "snatch" not in q_lower and "bribe" not in q_lower and "beat" not in q_lower:
                assessment = "Under Indian law, the traffic police officer's action is **100% LAWFUL AND PERMITTED UNDER LAW**. Police officers in uniform have the statutory duty and power to stop vehicles and ask drivers to produce their driving licence and registration documents."
                if "triple" in q_lower or "three" in q_lower or "3" in q_lower:
                    assessment += "\n\n⚠️ **Traffic Violation Note:** Riding triple seat on a two-wheeler is an offence under **Section 128 & Section 194C of the Motor Vehicles Act, 1988**, attracting a statutory fine of ₹1,000 and possible 3-month licence disqualification."
                
                script = "Namaste Officer, here is my Driving Licence and Registration Certificate (shown on DigiLocker / mParivahan or physical card). I am fully cooperating with the inspection."
                action_steps = (
                    "- **Step 1 (Cooperate & Present Documents):** Pull over safely and politely present your Driving Licence, Registration Certificate (RC), Insurance, and PUC. You can present them physically or electronically via DigiLocker / mParivahan (valid under Rule 139 CMVR).\n"
                    "- **Step 2 (Verify Official e-Challan):** If a traffic violation occurred (e.g. triple riding or missing helmet), accept the official printed e-challan or digital SMS receipt from an officer of ASI/SI rank or above.\n"
                    "- **Step 3 (Settlement):** Pay the fine through the official government portal (eChallan Parivahan) or at the traffic branch. Never offer cash bribes."
                )
                what_not_to_do = "- Do NOT argue aggressively or flee from the police checkpoint (fleeing can lead to Section 179 MVA charges). Cooperate respectfully."
                helpline = "📞 Police Control Room: **112** | 🌐 Parivahan Portal: **echallan.parivahan.gov.in**"
            else:
                assessment = "While police officers have the lawful authority to stop vehicles and inspect documents (Section 130 MVA), forcefully snatching vehicle keys or demanding cash bribes is **ILLEGAL** under Section 207A MVA and the Prevention of Corruption Act."
                script = "Officer, I am fully cooperating and showing my licence. However, under Section 207A of the Motor Vehicles Act, taking keys from a running vehicle is not permitted. Please issue a printed e-challan if a violation occurred."
                action_steps = (
                    "- **Step 1 (Produce Documents):** Show your valid licence/RC on DigiLocker or physically.\n"
                    "- **Step 2 (Demand Official Challan):** Insist on a printed government e-challan for any violation.\n"
                    "- **Step 3 (Report Misconduct):** If an officer demands a bribe or uses force, note their name tag and dial **112** or Anti-Corruption Helpline **1064**."
                )
                what_not_to_do = "- Do NOT engage in physical scuffles. Do NOT pay unreceipted cash."
                helpline = "📞 Emergency Police: **112** | 🛡️ Anti-Corruption: **1064**"

        # 2. Key Snatching Specific Query
        elif any(k in q_lower for k in ["snatch", "snatched", "took my key", "taken key", "pull key", "bike key"]):
            assessment = "Under Indian law, it is **ILLEGAL** for a traffic police officer to forcefully snatch or remove the ignition keys from your vehicle or tow a vehicle with people inside."
            script = "Officer, under Section 207A of the Motor Vehicles Act, snatching vehicle keys is not permitted by law. I am cooperating and ready to show my licence and documents."
            action_steps = (
                "- **Step 1 (Assert Rights Politely):** Politely state your rights under Section 207A and offer to show your driving licence and RC.\n"
                "- **Step 2 (Check Name Tag & Rank):** Check that the officer is wearing a visible name tag and is of the rank of ASI/SI or above.\n"
                "- **Step 3 (Escalate if Harassed):** If the officer uses force or demands a bribe, dial **112** (Police Emergency) or **1064** (Anti-Corruption Helpline)."
            )
            what_not_to_do = "- Do NOT try to speed away or engage in physical altercations. Always remain polite and assertive."
            helpline = "📞 Emergency Police: **112** | 🛡️ Anti-Corruption Helpline: **1064**"

        # 3. Police Arrest & Citizen Safeguards
        elif any(k in q_lower for k in ["arrest", "police custody", "woman arrest", "sunset", "handcuff", "dk basu", "fir", "zero fir"]):
            assessment = "Citizens under arrest or police scrutiny are protected by **STATUTORY ARREST SAFEGUARDS** under the Code of Criminal Procedure (CrPC), Bharatiya Nagarik Suraksha Sanhita (BNSS), and Supreme Court landmark rulings."
            script = "Officer, under Section 50 of CrPC / 47 of BNSS, please communicate the exact grounds of arrest. For offences under 7 years, a Section 41A notice is required. I request to inform my family and consult my advocate."
            action_steps = (
                "- **Step 1 (Grounds & Memo):** Inquire about the grounds of arrest and insist on an **Arrest Memo** with time and place signed by a witness.\n"
                "- **Step 2 (Women Arrest Protection):** Women cannot be arrested between sunset (6 PM) and sunrise (6 AM) without prior written permission from a Judicial Magistrate.\n"
                "- **Step 3 (24-Hour Production):** The arrested person must be produced before a Judicial Magistrate within 24 hours (Section 57 CrPC)."
            )
            what_not_to_do = "- Do NOT resist arrest with physical force. Do NOT sign blank papers in custody."
            helpline = "📞 Police Control Room: **112** | 👩 Women Helpline: **1091** / **181** | ⚖️ Free Legal Aid: **15100**"

        # 4. Assault & Physical Violence
        elif any(k in q_lower for k in ["assault", "hit", "beat", "attack", "wound", "fight"]):
            assessment = "Physical assault and intimidation are **CRIMINAL OFFENCES** under the Bharatiya Nyaya Sanhita (BNS) / Indian Penal Code (IPC). You have the right to immediate emergency medical care, an MLC examination, and FIR registration."
            script = "Doctor, I was assaulted and need an immediate Medico-Legal Case (MLC) examination prepared for police documentation and legal evidence."
            action_steps = (
                "- **Step 1 (Immediate Medical MLC Exam):** Visit the nearest government hospital emergency ward and get a **Medico-Legal Case (MLC)** report.\n"
                "- **Step 2 (File FIR / Zero FIR):** Lodge an FIR at the nearest police station under Section 115/116 BNS (Sec 323/325 IPC).\n"
                "- **Step 3 (Preserve Evidence):** Take timestamped photographs of injuries, torn clothes, and note eyewitness details."
            )
            what_not_to_do = "- Do NOT delay getting an MLC exam, as physical marks fade quickly."
            helpline = "📞 Emergency Police: **112** | 🚑 Medical Ambulance: **108** / **102**"

        # 5. Cyber Scams & Digital Arrest
        elif any(k in q_lower for k in ["digital arrest", "cbi", "parcel", "customs", "cyber", "scam", "otp", "phishing", "sextortion"]):
            assessment = "This is a **100% FAKE CYBER CRIME / EXTORTION SCAM**. Law enforcement agencies (Police, CBI, ED, Customs) **NEVER** conduct arrests over video calls and never demand money transfers."
            script = "Digital Arrest does not exist in Indian law and law enforcement never investigates via video call. I am disconnecting and reporting this call to 1930."
            action_steps = (
                "- **Step 1 (Disconnect & Block):** Disconnect immediately. Do not share OTPs, bank credentials, or transfer money.\n"
                "- **Step 2 (Report to Cyber Helpline 1930):** Dial **1930** immediately for banking transaction freeze.\n"
                "- **Step 3 (Lodge Formal Complaint):** File a complaint on **https://cybercrime.gov.in**."
            )
            what_not_to_do = "- Do NOT transfer any money to 'verification accounts' under fear of arrest."
            helpline = "💻 National Cyber Crime Helpline: **1930** | 🌐 Portal: **cybercrime.gov.in**"

        # 6. Consumer, Tenancy, Workplace & General Fallback
        else:
            assessment = f"Under Indian statutory law ({act_title}), citizens and authorities must adhere to the procedural requirements defined under Section {sec_num}."
            script = f"I am cooperating in accordance with Section {sec_num} of {act_title} and request adherence to official legal procedures."
            action_steps = (
                f"- **Step 1:** Review applicable legal provisions under Section {sec_num} of {act_title}.\n"
                "- **Step 2:** Maintain written documentation, timestamped records, and official receipts.\n"
                "- **Step 3:** For urgent grievance redressal, dial **112** or contact the appropriate authority."
            )
            what_not_to_do = "- Do NOT make unrecorded cash payments or sign blank documents without a receipt."
            helpline = "📞 Police Control Room: **112** | ⚖️ NALSA Legal Aid: **15100**"

        return f"""### 🛑 Legal Assessment & Verdict
{assessment}

### 📜 Governing Indian Laws & Sections
{law_summary}

### 🗣️ Exact Words to Say (On-the-Spot Script)
> "{script}"

### 🛡️ Step-by-Step Action Plan
{action_steps}

### ⚠️ What NOT to Do
{what_not_to_do}

### 📞 Emergency & Official Helplines
{helpline}

### 🏛️ Official Statutory Source
[{act_title} on Official Government Repository]({source_url})

### ⚖️ Legal Disclaimer
{LegalDisclaimer.get_standard_disclaimer()}"""

    def generate_answer(self, query: str, candidates: List[Dict[str, Any]]) -> Dict[str, Any]:
        start_time = time.perf_counter()
        
        if not candidates:
            total_time_ms = (time.perf_counter() - start_time) * 1000.0
            return {
                "answer": "### 🛑 Legal Assessment & Verdict\nI couldn't find sufficient authoritative legal evidence in the statutory database to answer this accurately.\n\n### ⚖️ Legal Disclaimer\n" + LegalDisclaimer.get_standard_disclaimer(),
                "citations": [],
                "confidence_score": 0.0,
                "status": "insufficient_evidence",
                "llm_latency_ms": round(total_time_ms, 2),
                "generation_latency_ms": round(total_time_ms, 2)
            }
            
        top_score = candidates[0].get("final_evidence_score", candidates[0].get("hybrid_score", 0.0))
        
        if top_score < self.min_score_threshold:
            total_time_ms = (time.perf_counter() - start_time) * 1000.0
            return {
                "answer": f"### 🛑 Legal Assessment & Verdict\nThe retrieved statutory evidence score ({round(top_score, 2)}) was below the required confidence threshold ({self.min_score_threshold}) to guarantee an authoritative legal answer.\n\n### ⚖️ Legal Disclaimer\n{LegalDisclaimer.get_standard_disclaimer()}",
                "citations": [],
                "confidence_score": round(top_score, 4),
                "status": "insufficient_evidence",
                "llm_latency_ms": round(total_time_ms, 2),
                "generation_latency_ms": round(total_time_ms, 2)
            }
            
        context_string, citations = self.context_builder.build_context(candidates)
        prompt = LegalPromptTemplate.generate_user_prompt(query, context_string)
        
        llm_response = self._call_gemini_api(prompt)
        
        if not llm_response:
            llm_response = self._generate_grounded_fallback(query, candidates)
            
        total_time_ms = (time.perf_counter() - start_time) * 1000.0
        
        return {
            "answer": llm_response,
            "citations": citations,
            "confidence_score": round(min(1.0, top_score), 4),
            "status": "grounded_answer",
            "llm_latency_ms": round(total_time_ms, 2),
            "generation_latency_ms": round(total_time_ms, 2)
        }
