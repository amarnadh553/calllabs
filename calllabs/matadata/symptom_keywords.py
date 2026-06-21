"""
symptom_keywords.py
===================
Single source of truth for symptom → keyword mapping.

HOW TO ADD A NEW SYMPTOM:
  1. Add a key to SYMPTOM_KEYWORDS with its keyword list
  2. Add the same key to SYMPTOM_TEST_MAP with a list of test_codes
  3. Optionally add a friendly label to SYMPTOM_LABELS
  That's it. No other file needs to change.

HOW MATCHING WORKS:
  User types: "I feel tired and my hair is falling out"
  → fuzzy tokenize → matches ["tired", "hair fall"]
  → maps to symptoms: ["fatigue", "hair_fall"]
  → returns union of all test_codes for those symptoms
  → ranked by how many symptoms each test covers (most relevant first)
"""

# ── Symptom → Keywords mapping ─────────────────────────────────
# Each value is a list of phrases/words that signal this symptom.
# Add as many synonyms as you want — the more the better.
SYMPTOM_KEYWORDS: dict[str, list[str]] = {
    "fatigue": [
        "tired", "tiredness", "weak", "weakness", "low energy", "fatigue",
        "exhausted", "exhaustion", "lethargy", "lethargic", "sluggish",
        "no energy", "always sleepy", "constantly tired", "drained",
    ],
    "hair_fall": [
        "hair fall", "hair loss", "losing hair", "hair falling", "bald",
        "baldness", "thinning hair", "hair thinning", "alopecia",
        "hair shedding", "receding hairline",
    ],
    "fever": [
        "fever", "high temperature", "temperature", "high fever", "feverish",
        "chills", "shivering", "body hot", "burning up", "pyrexia",
    ],
    "headache": [
        "headache", "migraine", "head pain", "head ache", "throbbing head",
        "head pressure", "skull pain", "temple pain",
    ],
    "diabetes_risk": [
        "thirst", "excessive thirst", "frequent urination", "urinating a lot",
        "blurry vision", "sugar", "high sugar", "diabetes", "diabetic",
        "sweet urine", "polydipsia", "polyuria",
    ],
    "thyroid": [
        "thyroid", "weight gain", "weight loss", "swollen neck", "neck swelling",
        "cold intolerant", "always cold", "hair brittle", "dry skin",
        "constipation", "slow heartbeat", "rapid heartbeat", "goitre",
    ],
    "anemia": [
        "pale", "paleness", "pale skin", "dizziness", "dizzy", "lightheaded",
        "breathless", "short of breath", "anemia", "anaemia", "iron deficiency",
        "low blood", "low hemoglobin", "low haemoglobin",
    ],
    "liver": [
        "yellow skin", "jaundice", "yellow eyes", "dark urine", "nausea",
        "vomiting", "abdominal pain", "stomach pain", "liver", "hepatitis",
        "fatty liver", "bile",
    ],
    "kidney": [
        "kidney", "back pain", "lower back pain", "swollen ankles", "edema",
        "oedema", "foamy urine", "blood in urine", "decreased urination",
        "kidney stone", "renal",
    ],
    "vitamin_deficiency": [
        "vitamin d", "vitamin b12", "bone pain", "muscle cramp", "cramps",
        "tingling", "numbness", "deficiency", "supplement", "sunlight",
        "mood swings", "depression", "brittle nails",
    ],
    "heart": [
        "chest pain", "chest tightness", "palpitation", "heart beat",
        "irregular heartbeat", "shortness of breath", "heart", "cardiac",
        "cholesterol", "high bp", "high blood pressure", "hypertension",
    ],
    "infection": [
        "infection", "sore throat", "cough", "cold", "runny nose",
        "body ache", "body pain", "flu", "influenza", "covid", "malaria",
        "typhoid", "dengue", "viral",
    ],
    "stress": [
        "stress", "anxiety", "anxious", "panic", "burnout", "insomnia",
        "can't sleep", "sleepless", "cortisol", "mental health",
    ],
    "skin": [
        "rash", "itching", "itch", "skin rash", "acne", "pimple",
        "dry skin", "eczema", "psoriasis", "hives", "skin allergy",
        "dark spots", "pigmentation",
    ],
    "digestion": [
        "bloating", "bloated", "gas", "indigestion", "stomach upset",
        "diarrhea", "constipation", "ibs", "acidity", "acid reflux",
        "stomach ache", "cramps",
    ],
}


# ── Symptom → Test codes mapping ───────────────────────────────
# Map each symptom to the test_codes from your DB that are relevant.
# IMPORTANT: These must match the actual test_code values in your database.
# Add/remove codes here as your test catalogue grows.
SYMPTOM_TEST_MAP: dict[str, list[str]] = {
    "fatigue":           ["CBC", "TSH", "VitB12", "VitD", "IRON", "FERRITIN"],
    "hair_fall":         ["TSH", "VitD", "VitB12", "IRON", "FERRITIN", "TESTOSTERONE"],
    "fever":             ["CBC", "DENGUE_NS1", "TYPHOID_WIDAL", "MALARIA", "CRP", "ESR"],
    "headache":          ["CBC", "BP_CHECK", "VitD", "EYE_TEST", "MRI_BRAIN"],
    "diabetes_risk":     ["FBS", "PPBS", "HBA1C", "INSULIN", "URINE_ROUTINE"],
    "thyroid":           ["TSH", "T3", "T4", "FT3", "FT4", "THYROID_PROFILE"],
    "anemia":            ["CBC", "IRON", "FERRITIN", "VitB12", "FOLATE", "PERIPHERAL_SMEAR"],
    "liver":             ["LFT", "BILIRUBIN", "ALT", "AST", "HEP_B", "HEP_C"],
    "kidney":            ["KFT", "URINE_ROUTINE", "CREATININE", "URIC_ACID", "BUN"],
    "vitamin_deficiency":["VitD", "VitB12", "CALCIUM", "MAGNESIUM", "FOLATE"],
    "heart":             ["LIPID_PROFILE", "ECG", "TROPONIN", "CRP", "HOMOCYSTEINE", "CBC"],
    "infection":         ["CBC", "CRP", "ESR", "CULTURE_SENSITIVITY", "COVID_AG"],
    "stress":            ["CORTISOL", "TSH", "CBC", "VitD", "VitB12"],
    "skin":              ["ALLERGY_PANEL", "CBC", "IgE", "THYROID_PROFILE", "TESTOSTERONE"],
    "digestion":         ["LFT", "H_PYLORI", "STOOL_ROUTINE", "AMYLASE", "LIPASE"],
}


# ── Friendly display labels ─────────────────────────────────────
SYMPTOM_LABELS: dict[str, str] = {
    "fatigue":            "Fatigue / Low Energy",
    "hair_fall":          "Hair Fall / Hair Loss",
    "fever":              "Fever / High Temperature",
    "headache":           "Headache / Migraine",
    "diabetes_risk":      "Diabetes Risk",
    "thyroid":            "Thyroid Issues",
    "anemia":             "Anaemia / Low Blood",
    "liver":              "Liver / Jaundice",
    "kidney":             "Kidney Issues",
    "vitamin_deficiency": "Vitamin Deficiency",
    "heart":              "Heart / Cholesterol",
    "infection":          "Infection / Fever",
    "stress":             "Stress / Anxiety",
    "skin":               "Skin Conditions",
    "digestion":          "Digestive Issues",
}

# ── Symptom emoji for UI ────────────────────────────────────────
SYMPTOM_EMOJI: dict[str, str] = {
    "fatigue":            "😴",
    "hair_fall":          "💇",
    "fever":              "🌡️",
    "headache":           "🤕",
    "diabetes_risk":      "🍬",
    "thyroid":            "🦋",
    "anemia":             "🩸",
    "liver":              "🟡",
    "kidney":             "🫘",
    "vitamin_deficiency": "💊",
    "heart":              "❤️",
    "infection":          "🦠",
    "stress":             "😰",
    "skin":               "🧴",
    "digestion":          "🫃",
}