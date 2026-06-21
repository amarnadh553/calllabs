"""
symptom_engine.py
=================
Core logic: text → symptoms → ranked test recommendations.

Completely stateless — no DB calls, pure Python.
Import and call from your FastAPI route.

Usage:
    from calllabs.services.symptoms.symptom_engine import SymptomEngine

    engine = SymptomEngine()
    result = engine.analyse("I feel tired and my hair is falling out")
    # result.detected_symptoms  → ["fatigue", "hair_fall"]
    # result.recommended_codes  → ["TSH", "VitD", "CBC", ...]
    # result.confidence_score   → 0.85
"""

import re
from dataclasses import dataclass, field
from calllabs.services.symptoms.symptom_keywords import (
    SYMPTOM_KEYWORDS,
    SYMPTOM_TEST_MAP,
    SYMPTOM_LABELS,
    SYMPTOM_EMOJI,
)


@dataclass
class SymptomMatch:
    """One detected symptom with its matching keyword."""
    symptom_key:   str
    symptom_label: str
    emoji:         str
    matched_keyword: str
    test_codes:    list[str]


@dataclass
class RecommendedTest:
    """One recommended test with its relevance score."""
    test_code:       str
    relevance_score: int    # how many symptoms it covers
    covers_symptoms: list[str]  # which symptom keys it covers


@dataclass
class EngineResult:
    raw_input:          str
    detected_symptoms:  list[SymptomMatch]
    recommended_tests:  list[RecommendedTest]   # ranked best-first
    confidence_score:   float   # 0.0 – 1.0
    no_match:           bool    # True if nothing matched


class SymptomEngine:
    """
    Stateless symptom → test recommendation engine.

    Matching strategy
    -----------------
    1. Normalise text (lowercase, strip punctuation)
    2. For each symptom, check if any of its keywords appear as a
       substring in the normalised text.  Multi-word phrases are checked
       before single words so "hair fall" beats "fall".
    3. Collect all matching symptoms → deduplicate test codes.
    4. Score each test by how many symptoms it covers.
    5. Return ranked list.
    """

    def __init__(self):
        # Pre-sort keywords: longer phrases first (so "hair fall" matches
        # before "hair" or "fall" individually)
        self._sorted_keywords: dict[str, list[str]] = {
            symptom: sorted(keywords, key=len, reverse=True)
            for symptom, keywords in SYMPTOM_KEYWORDS.items()
        }

    # ── Public API ─────────────────────────────────────────────

    def analyse(self, text: str) -> EngineResult:
        """Main entry point. Takes raw user text, returns EngineResult."""
        normalised = self._normalise(text)
        detected   = self._detect_symptoms(normalised)
        tests      = self._rank_tests(detected)
        confidence = self._confidence(text, detected)

        return EngineResult(
            raw_input          = text,
            detected_symptoms  = detected,
            recommended_tests  = tests,
            confidence_score   = round(confidence, 2),
            no_match           = len(detected) == 0,
        )

    def analyse_multi(self, symptoms: list[str]) -> EngineResult:
        """
        Alternative entry: user selected symptoms from a checklist
        instead of typing free text.
        symptoms = list of symptom_keys e.g. ["fatigue", "hair_fall"]
        """
        detected = []
        for key in symptoms:
            if key in SYMPTOM_KEYWORDS:
                detected.append(SymptomMatch(
                    symptom_key     = key,
                    symptom_label   = SYMPTOM_LABELS.get(key, key),
                    emoji           = SYMPTOM_EMOJI.get(key, "🔬"),
                    matched_keyword = key,
                    test_codes      = SYMPTOM_TEST_MAP.get(key, []),
                ))
        tests = self._rank_tests(detected)
        return EngineResult(
            raw_input          = ", ".join(symptoms),
            detected_symptoms  = detected,
            recommended_tests  = tests,
            confidence_score   = 1.0 if detected else 0.0,
            no_match           = len(detected) == 0,
        )

    def all_symptoms(self) -> list[dict]:
        """Return all known symptoms for the checklist UI."""
        return [
            {
                "key":   key,
                "label": SYMPTOM_LABELS.get(key, key),
                "emoji": SYMPTOM_EMOJI.get(key, "🔬"),
            }
            for key in SYMPTOM_KEYWORDS
        ]

    # ── Private helpers ────────────────────────────────────────

    def _normalise(self, text: str) -> str:
        text = text.lower()
        text = re.sub(r"[^\w\s]", " ", text)   # remove punctuation
        text = re.sub(r"\s+", " ", text).strip()
        return text

    def _detect_symptoms(self, normalised: str) -> list[SymptomMatch]:
        matches: list[SymptomMatch] = []
        seen_symptoms: set[str] = set()

        for symptom_key, keywords in self._sorted_keywords.items():
            if symptom_key in seen_symptoms:
                continue
            for kw in keywords:
                # Substring match with word-boundary awareness
                pattern = r"\b" + re.escape(kw) + r"\b"
                if re.search(pattern, normalised):
                    seen_symptoms.add(symptom_key)
                    matches.append(SymptomMatch(
                        symptom_key     = symptom_key,
                        symptom_label   = SYMPTOM_LABELS.get(symptom_key, symptom_key),
                        emoji           = SYMPTOM_EMOJI.get(symptom_key, "🔬"),
                        matched_keyword = kw,
                        test_codes      = SYMPTOM_TEST_MAP.get(symptom_key, []),
                    ))
                    break   # one match per symptom is enough

        return matches

    def _rank_tests(self, detected: list[SymptomMatch]) -> list[RecommendedTest]:
        if not detected:
            return []

        # Count how many symptoms each test code covers
        test_symptom_map: dict[str, list[str]] = {}
        for match in detected:
            for code in match.test_codes:
                test_symptom_map.setdefault(code, [])
                if match.symptom_key not in test_symptom_map[code]:
                    test_symptom_map[code].append(match.symptom_key)

        ranked = [
            RecommendedTest(
                test_code       = code,
                relevance_score = len(symptoms),
                covers_symptoms = symptoms,
            )
            for code, symptoms in test_symptom_map.items()
        ]

        # Sort: most symptoms covered first, then alphabetical for stability
        ranked.sort(key=lambda t: (-t.relevance_score, t.test_code))
        return ranked

    def _confidence(self, raw_text: str, detected: list[SymptomMatch]) -> float:
        """
        Simple heuristic confidence:
        - 0.0  → no symptoms detected
        - 0.4  → 1 symptom
        - 0.6  → 2 symptoms
        - 0.8+ → 3+ symptoms
        - Bonus for longer, more descriptive input
        """
        if not detected:
            return 0.0
        base = min(0.4 + (len(detected) - 1) * 0.2, 0.85)
        word_count = len(raw_text.split())
        bonus = min(word_count / 100, 0.15)
        return base + bonus