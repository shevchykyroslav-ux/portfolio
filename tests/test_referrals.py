from datetime import datetime, timedelta
import pytest
from clinic.models import Examination, Patient
from clinic.registry import (
    ReferralAlreadyUsedError,
    ReferralExpiredError,
    ReferralRegistry,
)


@pytest.fixture
def sample_data():
    registry = ReferralRegistry()
    patient = Patient("P-1", "Іваненко Іван")
    exam_mri = Examination("E-1", "МРТ")
    exam_ecg = Examination("E-2", "ЕКГ")
    return registry, patient, exam_mri, exam_ecg


def test_create_referral(sample_data):
    registry, patient, exam_mri, _ = sample_data
    issued = datetime(2026, 11, 1, 10, 0)

    referral = registry.create_referral("R-1", patient, exam_mri, issued)

    assert referral.referral_id == "R-1"
    assert referral.patient == patient
    assert referral.examination == exam_mri
    assert referral.is_used is False
    assert referral.expires_at() == datetime(2026, 12, 1, 10, 0)


def test_use_referral_success(sample_data):
    registry, patient, exam_mri, _ = sample_data
    issued = datetime(2026, 11, 1, 10, 0)
    registry.create_referral("R-1", patient, exam_mri, issued)

    used = registry.use_referral("R-1", issued + timedelta(days=5))

    assert used.is_used is True


def test_cannot_use_referral_twice(sample_data):
    registry, patient, exam_mri, _ = sample_data
    issued = datetime(2026, 11, 1, 10, 0)
    registry.create_referral("R-1", patient, exam_mri, issued)
    registry.use_referral("R-1", issued + timedelta(days=1))

    with pytest.raises(ReferralAlreadyUsedError):
        registry.use_referral("R-1", issued + timedelta(days=2))


def test_cannot_use_expired_referral(sample_data):
    registry, patient, exam_mri, _ = sample_data
    issued = datetime(2026, 11, 1, 10, 0)
    registry.create_referral("R-1", patient, exam_mri, issued)

    with pytest.raises(ReferralExpiredError):
        registry.use_referral("R-1", issued + timedelta(days=30, seconds=1))


def test_boundary_exactly_30_days_is_valid(sample_data):
    registry, patient, exam_mri, _ = sample_data
    issued = datetime(2026, 11, 1, 10, 0)
    registry.create_referral("R-1", patient, exam_mri, issued)

    exact_30_days = issued + timedelta(days=30)
    used = registry.use_referral("R-1", exact_30_days)

    assert used.is_used is True


def test_get_valid_referrals_filters_used_and_expired(sample_data):
    registry, patient, exam_mri, exam_ecg = sample_data
    other_patient = Patient("P-2", "Петренко Петро")

    valid_ref = registry.create_referral("R-VALID", patient, exam_mri, datetime(2026, 11, 10, 10, 0))
    registry.create_referral("R-USED", patient, exam_ecg, datetime(2026, 11, 12, 10, 0))
    registry.use_referral("R-USED", datetime(2026, 11, 13, 10, 0))
    registry.create_referral("R-EXPIRED", patient, exam_mri, datetime(2026, 10, 15, 10, 0))
    registry.create_referral("R-OTHER", other_patient, exam_mri, datetime(2026, 11, 15, 10, 0))

    now = datetime(2026, 11, 20, 10, 0)
    result = registry.get_valid_referrals(patient, now)

    assert result == [valid_ref]
