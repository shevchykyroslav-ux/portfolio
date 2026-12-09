from datetime import datetime
from clinic.models import Examination, Patient, Referral


class ReferralError(Exception):
    """Базовий виняток для операцій з направленнями."""


class ReferralNotFoundError(ReferralError):
    """Направлення з вказаним ID не знайдено."""


class ReferralAlreadyUsedError(ReferralError):
    """Направлення вже було використано раніше."""


class ReferralExpiredError(ReferralError):
    """Термін дії направлення (30 днів) вичерпано."""


class ReferralRegistry:
    def __init__(self) -> None:
        self._referrals: dict[str, Referral] = {}

    def create_referral(
        self,
        referral_id: str,
        patient: Patient,
        examination: Examination,
        issued_at: datetime,
    ) -> Referral:
        if referral_id in self._referrals:
            raise ReferralError(f"Направлення з ID '{referral_id}' вже існує.")
        referral = Referral(
            referral_id=referral_id,
            patient=patient,
            examination=examination,
            issued_at=issued_at,
        )
        self._referrals[referral_id] = referral
        return referral

    def use_referral(self, referral_id: str, used_at: datetime) -> Referral:
        referral = self._referrals.get(referral_id)
        if referral is None:
            raise ReferralNotFoundError(f"Направлення '{referral_id}' не знайдено.")
        if referral.is_used:
            raise ReferralAlreadyUsedError(
                f"Направлення '{referral_id}' вже було використано."
            )
        if used_at > referral.expires_at():
            raise ReferralExpiredError(
                f"Термін дії направлення '{referral_id}' закінчився {referral.expires_at()}."
            )
        if used_at < referral.issued_at:
            raise ReferralError("Дата використання не може бути раніше дати видачі.")

        referral.is_used = True
        return referral

    def get_valid_referrals(
        self, patient: Patient, current_time: datetime
    ) -> list[Referral]:
        return [
            ref
            for ref in self._referrals.values()
            if ref.patient == patient and ref.is_valid(current_time)
        ]