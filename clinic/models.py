from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass(frozen=True)
class Patient:
    patient_id: str
    full_name: str


@dataclass(frozen=True)
class Examination:
    code: str
    title: str


class Referral:
    VALIDITY_DAYS = 30

    def __init__(
        self,
        referral_id: str,
        patient: Patient,
        examination: Examination,
        issued_at: datetime,
    ) -> None:
        self.referral_id = referral_id
        self.patient = patient
        self.examination = examination
        self.issued_at = issued_at
        self.is_used = False

    def expires_at(self) -> datetime:
        return self.issued_at + timedelta(days=self.VALIDITY_DAYS)

    def is_valid(self, current_time: datetime) -> bool:
        if self.is_used:
            return False
        if current_time < self.issued_at:
            return False
        return current_time <= self.expires_at()