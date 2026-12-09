import pytest
from pydantic import ValidationError

from app.main import LeadSubmission


def valid_payload(**overrides):
    payload = {
        "name": "Ana Silva",
        "email": "ANA@example.com",
        "company": "Empresa Exemplo",
        "role": "Tech Recruiter",
        "interest": "opportunity",
        "message": "Gostaria de conversar sobre uma oportunidade.",
        "privacy_consent": True,
        "website": "",
    }
    payload.update(overrides)
    return payload


def test_normalizes_text_and_email():
    lead = LeadSubmission(**valid_payload(name="  Ana Silva  ", email="ANA@example.com"))
    assert lead.name == "Ana Silva"
    assert lead.email == "ana@example.com"


def test_optional_blank_fields_become_none():
    lead = LeadSubmission(**valid_payload(company="  ", role=""))
    assert lead.company is None
    assert lead.role is None


def test_consent_is_required():
    with pytest.raises(ValidationError):
        LeadSubmission(**valid_payload(privacy_consent=False))


def test_message_must_have_minimum_length():
    with pytest.raises(ValidationError):
        LeadSubmission(**valid_payload(message="curta"))


def test_unknown_fields_are_rejected():
    with pytest.raises(ValidationError):
        LeadSubmission(**valid_payload(unexpected="value"))


def test_honeypot_is_normalized():
    lead = LeadSubmission(**valid_payload(website=" bot-filled "))
    assert lead.website == "bot-filled"
