"""
calllabs/routers/symptoms/__init__.py
======================================
Symptom → Smart Test Recommendation Engine API

Endpoints:
  GET  /symptoms/all_symptoms          → list of all known symptoms (for checklist UI)
  POST /symptoms/recommend/free_text   → analyse typed text, return recommended tests
  POST /symptoms/recommend/checklist   → user selected symptoms → recommended tests

Auth: TESTS_READ (admin + patient + superadmin can access)
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from calllabs.utils.database import get_db
from calllabs.auth.role_dependencies import TESTS_READ
from calllabs.services.symptoms.symptom_engine import SymptomEngine
from calllabs.services.symptoms.symptom_models import (
    FreeTextRequest,
    ChecklistRequest,
    RecommendationResponse,
    AllSymptomsResponse,
    DetectedSymptomOut,
    RecommendedTestOut,
)

router = APIRouter(prefix="/symptoms", tags=["Symptom Recommendation"])
_engine = SymptomEngine()   # stateless, safe to reuse


def _enrich_with_db(
    recommended_tests,
    db: Session,
) -> list[RecommendedTestOut]:
    """
    For each recommended test_code, try to fetch the real test from the DB.
    If not found, still return the test_code with relevance info so the
    response is never empty just because a code isn't in the DB yet.
    """
    # Import here to avoid circular imports — adjust path to your actual model
    try:
        from calllabs.models.schemas.tests import Test
        db_tests = {t.test_code: t for t in db.query(Test).filter(
            Test.test_code.in_([r.test_code for r in recommended_tests])
        ).all()}
    except Exception:
        db_tests = {}

    out = []
    for r in recommended_tests:
        db_test = db_tests.get(r.test_code)
        out.append(RecommendedTestOut(
            test_code        = r.test_code,
            test_name        = getattr(db_test, "test_name",        None),
            test_description = getattr(db_test, "test_description", None),
            final_price      = getattr(db_test, "final_price",      None),
            striked_price    = getattr(db_test, "test_striked_price",None),
            sample_type      = getattr(db_test, "sample_type",      None),
            report_time      = getattr(db_test, "report_time",      None),
            fasting_required = getattr(db_test, "fasting_required", None),
            relevance_score  = r.relevance_score,
            covers_symptoms  = r.covers_symptoms,
        ))
    return out


def _build_response(result, db: Session) -> RecommendationResponse:
    """Convert EngineResult → API response, enriching tests from DB."""
    symptoms_out = [
        DetectedSymptomOut(
            symptom_key     = s.symptom_key,
            symptom_label   = s.symptom_label,
            emoji           = s.emoji,
            matched_keyword = s.matched_keyword,
            test_codes      = s.test_codes,
        )
        for s in result.detected_symptoms
    ]

    tests_out = _enrich_with_db(result.recommended_tests, db)

    if result.no_match:
        message = (
            "We couldn't detect specific symptoms from your input. "
            "Try describing how you feel in more detail, or use the symptom checklist."
        )
    elif result.confidence_score < 0.5:
        message = (
            f"We detected {len(result.detected_symptoms)} possible symptom(s). "
            "For a more accurate recommendation, describe your symptoms in more detail."
        )
    else:
        detected_labels = ", ".join(s.symptom_label for s in result.detected_symptoms)
        message = (
            f"Based on your symptoms ({detected_labels}), "
            f"we recommend {len(tests_out)} test(s). "
            "Please consult a doctor before booking."
        )

    return RecommendationResponse(
        raw_input          = result.raw_input,
        detected_symptoms  = symptoms_out,
        recommended_tests  = tests_out,
        confidence_score   = result.confidence_score,
        no_match           = result.no_match,
        message            = message,
    )


# ── Endpoints ──────────────────────────────────────────────────

@router.get(
    "/all_symptoms",
    response_model=AllSymptomsResponse,
    summary="Get all known symptoms",
    description="Returns the full list of symptoms the engine knows about. "
                "Use this to build a checklist UI.",
    dependencies=TESTS_READ,
)
async def get_all_symptoms():
    return AllSymptomsResponse(symptoms=_engine.all_symptoms())


@router.post(
    "/recommend/free_text",
    response_model=RecommendationResponse,
    summary="Recommend tests from free-text symptom description",
    description=(
        "User types how they feel in natural language. "
        "The engine extracts symptoms and returns ranked test recommendations. "
        "Example input: 'I feel tired all the time and my hair is falling out'"
    ),
    dependencies=TESTS_READ,
)
async def recommend_from_text(
    request: FreeTextRequest,
    db: Session = Depends(get_db),
):
    result = _engine.analyse(request.text)
    return _build_response(result, db)


@router.post(
    "/recommend/checklist",
    response_model=RecommendationResponse,
    summary="Recommend tests from symptom checklist selection",
    description=(
        "User selected one or more symptoms from a checklist. "
        "Pass their symptom keys (from /all_symptoms) and get ranked recommendations."
    ),
    dependencies=TESTS_READ,
)
async def recommend_from_checklist(
    request: ChecklistRequest,
    db: Session = Depends(get_db),
):
    result = _engine.analyse_multi(request.symptoms)
    return _build_response(result, db)