from datetime import datetime
from clinic.models import Examination, Patient
from clinic.registry import ReferralError, ReferralRegistry


def main() -> None:
    registry = ReferralRegistry()

    patient = Patient(patient_id="P-101", full_name="Коваленко Олена Сергіївна")
    mri = Examination(code="EX-01", title="МРТ головного мозку")
    blood_test = Examination(code="EX-02", title="Загальний аналіз крові")
    ultrasound = Examination(code="EX-03", title="УЗД черевної порожнини")

    # Юз-кейс 1: Створення направлень
    print("=== 1. Створення направлень ===")
    ref1 = registry.create_referral("REF-001", patient, mri, datetime(2026, 10, 1, 9, 0))
    ref2 = registry.create_referral("REF-002", patient, blood_test, datetime(2026, 10, 15, 12, 0))
    ref3 = registry.create_referral("REF-003", patient, ultrasound, datetime(2026, 9, 1, 10, 0))
    print(f"Створено: {ref1.referral_id} ({ref1.examination.title}), дійсне до {ref1.expires_at()}")
    print(f"Створено: {ref2.referral_id} ({ref2.examination.title}), дійсне до {ref2.expires_at()}")
    print(f"Створено: {ref3.referral_id} ({ref3.examination.title}), дійсне до {ref3.expires_at()}")

    # Юз-кейс 2: Використання направлення
    print("\n=== 2. Використання направлення ===")
    used_ref = registry.use_referral("REF-001", datetime(2026, 10, 10, 14, 30))
    print(f"Направлення {used_ref.referral_id} успішно використано. Статус is_used={used_ref.is_used}")

    # Порушення правила (повторне використання та прострочення)
    print("\n=== Порушення правил ===")
    try:
        registry.use_referral("REF-001", datetime(2026, 10, 12, 10, 0))
    except ReferralError as exc:
        print(f"Помилка при повторному використанні: {exc}")

    try:
        registry.use_referral("REF-003", datetime(2026, 10, 20, 10, 0))
    except ReferralError as exc:
        print(f"Помилка при використанні простроченого: {exc}")

    # Юз-кейс 3: Показати дійсні направлення пацієнта
    print("\n=== 3. Дійсні направлення пацієнта на 20.10.2026 ===")
    current_date = datetime(2026, 10, 20, 10, 0)
    valid_refs = registry.get_valid_referrals(patient, current_date)
    for ref in valid_refs:
        print(f"- {ref.referral_id}: {ref.examination.title} (дійсне до {ref.expires_at()})")


if __name__ == "__main__":
    main()