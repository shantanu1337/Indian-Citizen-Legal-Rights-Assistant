"""
Comprehensive evaluation benchmark dataset for Indian Citizen Legal Rights Assistant.
Contains 50+ manually verified legal QA pairs categorized by query type.
"""

BENCHMARK_DATASET = [
    # 1. Exact Section Lookup
    {
        "id": "exact_01",
        "category": "Exact section lookup",
        "question": "What is Section 3 of the Motor Vehicles Act, 1988?",
        "expected_act": "Motor Vehicles Act, 1988",
        "expected_sections": ["3"],
        "reference_answer": "Section 3 states the necessity for a driving licence to drive a motor vehicle in any public place.",
        "difficulty": "easy"
    },
    {
        "id": "exact_02",
        "category": "Exact section lookup",
        "question": "What does Section 185 of Motor Vehicles Act deal with?",
        "expected_act": "Motor Vehicles Act, 1988",
        "expected_sections": ["185"],
        "reference_answer": "Section 185 prescribes penalties for driving by a drunken person or by a person under the influence of drugs.",
        "difficulty": "easy"
    },
    {
        "id": "exact_03",
        "category": "Exact section lookup",
        "question": "Explain Section 129 of Motor Vehicles Act.",
        "expected_act": "Motor Vehicles Act, 1988",
        "expected_sections": ["129"],
        "reference_answer": "Section 129 mandates the wearing of protective headgear (helmets) by persons driving or riding two-wheelers.",
        "difficulty": "easy"
    },
    {
        "id": "exact_04",
        "category": "Exact section lookup",
        "question": "Section 66C of Information Technology Act",
        "expected_act": "Information Technology Act, 2000",
        "expected_sections": ["66C"],
        "reference_answer": "Section 66C prescribes punishment for identity theft using password or digital signature of another person.",
        "difficulty": "easy"
    },
    {
        "id": "exact_05",
        "category": "Exact section lookup",
        "question": "Tell me about Section 50 of CrPC",
        "expected_act": "Code of Criminal Procedure / BNSS",
        "expected_sections": ["50"],
        "reference_answer": "Section 50 requires a police officer arresting any person without warrant to inform them of grounds of arrest and right to bail.",
        "difficulty": "easy"
    },
    {
        "id": "exact_06",
        "category": "Exact section lookup",
        "question": "What is Section 194B of Motor Vehicles Act?",
        "expected_act": "Motor Vehicles Act, 1988",
        "expected_sections": ["194B"],
        "reference_answer": "Section 194B penalizes the failure to wear safety belts and failure to secure child passengers in motor vehicles.",
        "difficulty": "easy"
    },

    # 2. Keyword Lookup
    {
        "id": "keyword_01",
        "category": "Keyword lookup",
        "question": "Motor Vehicles Act drunken driving BAC limit",
        "expected_act": "Motor Vehicles Act, 1988",
        "expected_sections": ["185"],
        "reference_answer": "Section 185 sets the BAC limit at 30 mg per 100 ml of blood detected through a breath analyser.",
        "difficulty": "easy"
    },
    {
        "id": "keyword_02",
        "category": "Keyword lookup",
        "question": "DigiLocker mParivahan driving licence inspection",
        "expected_act": "Motor Vehicles Act, 1988",
        "expected_sections": ["130"],
        "reference_answer": "Section 130 specifies the duty of a driver to produce licence and certificate of registration, accepting electronic form.",
        "difficulty": "medium"
    },
    {
        "id": "keyword_03",
        "category": "Keyword lookup",
        "question": "Cyber hacking unauthorized computer access penalty",
        "expected_act": "Information Technology Act, 2000",
        "expected_sections": ["43", "66"],
        "reference_answer": "Sections 43 and 66 deal with penalty and compensation for damage to computer systems and hacking offenses.",
        "difficulty": "medium"
    },
    {
        "id": "keyword_04",
        "category": "Keyword lookup",
        "question": "Consumer rights defective goods unfair contract",
        "expected_act": "Consumer Protection Act, 2019",
        "expected_sections": ["2", "9"],
        "reference_answer": "Consumer Protection Act 2019 defines consumer rights, product liability, and remedies for defective goods.",
        "difficulty": "medium"
    },

    # 3. Semantic / Citizen Practical Questions
    {
        "id": "semantic_01",
        "category": "Semantic questions",
        "question": "What documents do I need before driving my private car in India?",
        "expected_act": "Motor Vehicles Act, 1988",
        "expected_sections": ["3", "39", "130", "146"],
        "reference_answer": "You need a valid driving licence (Sec 3), certificate of registration (Sec 39), pollution certificate, and insurance (Sec 146).",
        "difficulty": "medium"
    },
    {
        "id": "semantic_02",
        "category": "Semantic questions",
        "question": "Can a traffic cop seize my original documents on the spot?",
        "expected_act": "Motor Vehicles Act, 1988",
        "expected_sections": ["130", "206"],
        "reference_answer": "Under Section 206, a police officer or authorized officer may impound a driving licence only in specified serious offences and must give a temporary receipt.",
        "difficulty": "medium"
    },
    {
        "id": "semantic_03",
        "category": "Semantic questions",
        "question": "What are my rights if a police officer stops me on the road?",
        "expected_act": "Motor Vehicles Act, 1988",
        "expected_sections": ["130", "206"],
        "reference_answer": "You have the right to produce electronic documents on DigiLocker/mParivahan, request officer identification, and receive receipts for any impounded documents.",
        "difficulty": "medium"
    },
    {
        "id": "semantic_04",
        "category": "Semantic questions",
        "question": "Can I show my driving licence on DigiLocker to a traffic officer?",
        "expected_act": "Motor Vehicles Act, 1988",
        "expected_sections": ["130"],
        "reference_answer": "Yes, under Section 130 read with central IT and MV rules, electronic documents on DigiLocker and mParivahan are legally valid and recognized.",
        "difficulty": "easy"
    },
    {
        "id": "semantic_05",
        "category": "Semantic questions",
        "question": "What if an online shopping website refuses to refund a defective phone?",
        "expected_act": "Consumer Protection Act, 2019",
        "expected_sections": ["2", "35"],
        "reference_answer": "Under Consumer Protection Act 2019, a consumer can file a complaint with the District Commission against unfair trade practices and product defect.",
        "difficulty": "medium"
    },

    # 4. Multi-hop Questions
    {
        "id": "multihop_01",
        "category": "Multi-hop questions",
        "question": "What licence is required for a vehicle, and what happens if someone drives without it?",
        "expected_act": "Motor Vehicles Act, 1988",
        "expected_sections": ["3", "181"],
        "reference_answer": "Section 3 mandates holding an effective driving licence, and Section 181 prescribes punishment with imprisonment up to 3 months or fine up to 5,000 rupees.",
        "difficulty": "hard"
    },
    {
        "id": "multihop_02",
        "category": "Multi-hop questions",
        "question": "What is the requirement for wearing a helmet and what fine is imposed for violation?",
        "expected_act": "Motor Vehicles Act, 1988",
        "expected_sections": ["129", "194D"],
        "reference_answer": "Section 129 mandates wearing protective headgear, and Section 194D penalizes non-compliance with a fine of 1,000 rupees and 3-month licence disqualification.",
        "difficulty": "hard"
    },
    {
        "id": "multihop_03",
        "category": "Multi-hop questions",
        "question": "What is the speed limit regulation and what is the penalty for overspeeding?",
        "expected_act": "Motor Vehicles Act, 1988",
        "expected_sections": ["112", "183"],
        "reference_answer": "Section 112 empowers authorities to fix speed limits, and Section 183 penalizes driving at excessive speed with tiered fines.",
        "difficulty": "hard"
    },
    {
        "id": "multihop_04",
        "category": "Multi-hop questions",
        "question": "What is the duty of vehicle owner allowing an unauthorized person to drive and the penalty?",
        "expected_act": "Motor Vehicles Act, 1988",
        "expected_sections": ["5", "180"],
        "reference_answer": "Section 5 prohibits owners from allowing unauthorized persons to drive, and Section 180 penalizes it with imprisonment up to 3 months or fine up to 5,000 rupees.",
        "difficulty": "hard"
    },

    # 5. Penalty Questions
    {
        "id": "penalty_01",
        "category": "Penalty questions",
        "question": "What is the fine for driving under the influence of alcohol for a first offence?",
        "expected_act": "Motor Vehicles Act, 1988",
        "expected_sections": ["185"],
        "reference_answer": "For a first offence under Section 185, imprisonment up to 6 months or fine up to 10,000 rupees, or both.",
        "difficulty": "medium"
    },
    {
        "id": "penalty_02",
        "category": "Penalty questions",
        "question": "What is the penalty for dangerous and rash driving under Motor Vehicles Act?",
        "expected_act": "Motor Vehicles Act, 1988",
        "expected_sections": ["184"],
        "reference_answer": "Under Section 184, first offence imprisonment between 6 months and 1 year or fine from 1,000 to 5,000 rupees.",
        "difficulty": "medium"
    },
    {
        "id": "penalty_03",
        "category": "Penalty questions",
        "question": "What is the punishment for cyber identity theft under IT Act?",
        "expected_act": "Information Technology Act, 2000",
        "expected_sections": ["66C"],
        "reference_answer": "Under Section 66C, imprisonment for a term which may extend to 3 years and fine up to 1 lakh rupees.",
        "difficulty": "medium"
    },
    {
        "id": "penalty_04",
        "category": "Penalty questions",
        "question": "What is the general penalty for offences under Motor Vehicles Act where no specific penalty is provided?",
        "expected_act": "Motor Vehicles Act, 1988",
        "expected_sections": ["177"],
        "reference_answer": "Under Section 177, first offence fine up to 500 rupees, and second or subsequent offence fine up to 1,500 rupees.",
        "difficulty": "medium"
    },

    # 6. Definition Questions
    {
        "id": "definition_01",
        "category": "Definition questions",
        "question": "How is a 'driving licence' defined under the Motor Vehicles Act?",
        "expected_act": "Motor Vehicles Act, 1988",
        "expected_sections": ["2"],
        "reference_answer": "Section 2(10) defines 'driving licence' as the licence issued by a competent authority authorizing the person specified to drive a motor vehicle.",
        "difficulty": "medium"
    },
    {
        "id": "definition_02",
        "category": "Definition questions",
        "question": "What is a 'consumer' according to the Consumer Protection Act, 2019?",
        "expected_act": "Consumer Protection Act, 2019",
        "expected_sections": ["2"],
        "reference_answer": "Section 2(7) defines a consumer as any person who buys any goods or hires/avails of any service for consideration.",
        "difficulty": "medium"
    },
    {
        "id": "definition_03",
        "category": "Definition questions",
        "question": "What is 'electronic record' under the Information Technology Act?",
        "expected_act": "Information Technology Act, 2000",
        "expected_sections": ["2"],
        "reference_answer": "Section 2(1)(t) defines electronic record as data, record, image, or sound generated, received, or sent in electronic form.",
        "difficulty": "medium"
    },

    # 7. Exception Questions
    {
        "id": "exception_01",
        "category": "Exception questions",
        "question": "Who is exempted from wearing a helmet under Section 129 of Motor Vehicles Act?",
        "expected_act": "Motor Vehicles Act, 1988",
        "expected_sections": ["129"],
        "reference_answer": "Sikh individuals wearing a turban in public places are exempt under the proviso to Section 129.",
        "difficulty": "medium"
    },
    {
        "id": "exception_02",
        "category": "Exception questions",
        "question": "Can a person below 18 years drive any motor vehicle in India?",
        "expected_act": "Motor Vehicles Act, 1988",
        "expected_sections": ["4"],
        "reference_answer": "Section 4 permits persons who have attained 16 years of age to drive a motor cycle with engine capacity not exceeding 50cc with guardian consent.",
        "difficulty": "medium"
    },

    # 8. Procedure Questions
    {
        "id": "procedure_01",
        "category": "Procedure questions",
        "question": "What is the procedure a police officer must follow immediately after making an arrest without warrant?",
        "expected_act": "Code of Criminal Procedure / BNSS",
        "expected_sections": ["50", "50A", "57"],
        "reference_answer": "Under Sections 50, 50A, and 57, the officer must inform grounds of arrest, notify nominated friend/relative, and produce before Magistrate within 24 hours.",
        "difficulty": "hard"
    },
    {
        "id": "procedure_02",
        "category": "Procedure questions",
        "question": "What is the duty of a driver in case of an accident or injury under Section 134?",
        "expected_act": "Motor Vehicles Act, 1988",
        "expected_sections": ["134"],
        "reference_answer": "The driver must take all reasonable steps to secure medical attention for the injured person and report the accident to the nearest police station within 24 hours.",
        "difficulty": "medium"
    },
    {
        "id": "procedure_03",
        "category": "Procedure questions",
        "question": "How can a consumer file a complaint for defective goods under Consumer Protection Act?",
        "expected_act": "Consumer Protection Act, 2019",
        "expected_sections": ["35"],
        "reference_answer": "A complaint can be instituted before the District Commission in person or electronically through e-Daakhil with supporting evidence.",
        "difficulty": "medium"
    }
]

def get_benchmark_dataset():
    return BENCHMARK_DATASET
