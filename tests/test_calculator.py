"""Unit tests cho LegalCalculatorTool (Phase 8 — P8.3): 20+ ca biên pháp lý Việt Nam."""

from __future__ import annotations

import pytest

from ct_legalrag.tools.calculator import (
    auto_compute_legal_metrics,
    calc_notice_deadline,
    calc_overtime_pay,
    calc_severance_or_job_loss,
    calc_unemployment_benefit,
    check_overtime_limits,
    get_minimum_wage,
    round_allowance_years,
)


def test_minimum_wage_temporal_2024_vs_2026() -> None:
    mw_2025 = get_minimum_wage(1, "2025-10-15")
    assert mw_2025["monthly_vnd"] == 4_960_000
    assert mw_2025["hourly_vnd"] == 23_800
    assert mw_2025["doc_code"] == "74-2024-ND-CP"

    mw_2026 = get_minimum_wage(1, "2026-01-01")
    assert mw_2026["monthly_vnd"] == 5_310_000
    assert mw_2026["hourly_vnd"] == 25_500
    assert mw_2026["doc_code"] == "293-2025-ND-CP"

    assert get_minimum_wage(2, "2026-05-10")["monthly_vnd"] == 4_730_000
    assert get_minimum_wage(3, "2026-05-10")["monthly_vnd"] == 4_140_000
    assert get_minimum_wage(4, "2026-05-10")["monthly_vnd"] == 3_700_000


def test_overtime_limits_exceeded_and_within_cap() -> None:
    # Ca 4h/ngày suốt 1 tháng (22 ngày = 88h > 40h/tháng) -> vi phạm trần tháng
    res_bad = check_overtime_limits(hours_per_day=4.0, work_days_per_month=22)
    assert res_bad.details["daily_exceeded"] is False
    assert res_bad.details["monthly_exceeded"] is True
    assert "VI PHẠM" in res_bad.summary_vi

    # Ca 5h/ngày (> 50% của 8h) -> vi phạm cả trần ngày
    res_day = check_overtime_limits(hours_per_day=5.0, work_days_per_month=5)
    assert res_day.details["daily_exceeded"] is True

    # Ca hợp lệ về số giờ: 2h/ngày × 15 ngày = 30h <= 40h
    res_ok = check_overtime_limits(hours_per_day=2.0, work_days_per_month=15, annual_hours=180)
    assert res_ok.details["daily_exceeded"] is False
    assert res_ok.details["monthly_exceeded"] is False
    assert res_ok.details["annual_exceeded"] is False

    # Vượt trần năm 200h (ngành thường) vs hợp lệ ngành đặc thù 300h
    assert check_overtime_limits(1.0, 10, annual_hours=240, special_300h_sector=False).details["annual_exceeded"] is True
    assert check_overtime_limits(1.0, 10, annual_hours=240, special_300h_sector=True).details["annual_exceeded"] is False


def test_overtime_pay_weekday_rest_holiday_and_night() -> None:
    # Ngày thường ban ngày: 150%
    r1 = calc_overtime_pay(100_000, 2, day_type="weekday", is_night=False)
    assert r1.details["total_pay_vnd"] == 300_000

    # Ngày nghỉ tuần ban ngày: 200%
    r2 = calc_overtime_pay(100_000, 3, day_type="weekly_rest", is_night=False)
    assert r2.details["total_pay_vnd"] == 600_000

    # Ngày lễ ban ngày: 300%
    r3 = calc_overtime_pay(100_000, 4, day_type="holiday", is_night=False)
    assert r3.details["total_pay_vnd"] == 1_200_000

    # Ban đêm ngày thường (không làm thêm ban ngày): 150% + 30% + 20% = 200%
    r4 = calc_overtime_pay(100_000, 2, day_type="weekday", is_night=True, worked_daytime_ot=False)
    assert r4.details["effective_multiplier"] == pytest.approx(2.0)
    assert r4.details["total_pay_vnd"] == 400_000

    # Ban đêm ngày thường (có làm thêm ban ngày): 150% + 30% + 30% = 210%
    r5 = calc_overtime_pay(100_000, 2, day_type="weekday", is_night=True, worked_daytime_ot=True)
    assert r5.details["effective_multiplier"] == pytest.approx(2.1)

    # Ban đêm ngày lễ: 300% + 30% + 60% = 390%
    r6 = calc_overtime_pay(100_000, 2, day_type="holiday", is_night=True)
    assert r6.details["effective_multiplier"] == pytest.approx(3.9)
    assert r6.details["total_pay_vnd"] == 780_000


def test_notice_deadline_calendar_and_working_days_skipping_weekends_and_holidays() -> None:
    # 30 ngày lịch từ 01/05/2026 -> 31/05/2026
    r_cal = calc_notice_deadline("2026-05-01", 30, working_days_only=False)
    assert r_cal.details["deadline_date"] == "2026-05-31"

    # 3 ngày làm việc từ Thứ Sáu 2026-05-08 -> bỏ T7 (09), CN (10) -> T2 (11), T3 (12), T4 (13)
    r_wk = calc_notice_deadline("2026-05-08", 3, working_days_only=True)
    assert r_wk.details["deadline_date"] == "2026-05-13"

    # 3 ngày làm việc từ Thứ Tư 2026-04-29 -> bỏ 30/04 (lễ), 01/05 (lễ), 02/05 (T7), 03/05 (CN) -> T2 (04), T3 (05), T4 (06)
    r_hol = calc_notice_deadline("2026-04-29", 3, working_days_only=True)
    assert r_hol.details["deadline_date"] == "2026-05-06"


@pytest.mark.parametrize(
    ("months", "expected_years"),
    [
        (0, 0.0),
        (1, 0.5),
        (6, 0.5),
        (7, 1.0),
        (12, 1.0),
        (14, 1.5),
        (18, 1.5),
        (19, 2.0),
    ],
)
def test_round_allowance_years_nd145_art8(months: int, expected_years: float) -> None:
    assert round_allowance_years(months) == expected_years


def test_severance_and_job_loss_allowances() -> None:
    # Dưới 12 tháng -> không đủ điều kiện
    r0 = calc_severance_or_job_loss(15_000_000, total_worked_months=10, bhtn_months=0, allowance_type="severance")
    assert r0.details["eligible"] is False
    assert r0.details["amount_vnd"] == 0

    # Làm 3 năm 8 tháng (44 tháng), đóng BHTN 2 năm (24 tháng) -> còn 20 tháng -> làm tròn 2.0 năm -> 0.5 * 2 * 12M = 12M
    r_sev = calc_severance_or_job_loss(12_000_000, total_worked_months=44, bhtn_months=24, allowance_type="severance")
    assert r_sev.details["rounded_years"] == 2.0
    assert r_sev.details["amount_vnd"] == 12_000_000

    # Trợ cấp mất việc làm: làm 2 năm, BHTN 1.5 năm -> còn 6 tháng (0.5 năm) -> sàn tối thiểu 2 tháng lương = 20M!
    r_jl = calc_severance_or_job_loss(10_000_000, total_worked_months=24, bhtn_months=18, allowance_type="job_loss")
    assert r_jl.details["amount_vnd"] == 20_000_000


def test_unemployment_benefit_2025_vs_2026_cap_and_duration() -> None:
    # Lương BQ 50 triệu, đóng 48 tháng (= 4 tháng hưởng), Vùng I:
    # Năm 2025 (NĐ 74/2024): 60% = 30M > trần 5 * 4.96M = 24.8M -> bị chặn 24.8M/tháng
    r_2025 = calc_unemployment_benefit(50_000_000, 48, event_date="2025-10-15", region=1)
    assert r_2025.details["benefit_months"] == 4
    assert r_2025.details["cap_vnd"] == 24_800_000
    assert r_2025.details["monthly_benefit_vnd"] == 24_800_000
    assert "ngày thứ 16" in r_2025.summary_vi

    # Năm 2026 (Luật 74/2025 + NĐ 293/2025): trần tăng lên 5 * 5.31M = 26.55M/tháng, hưởng từ ngày làm việc thứ 11!
    r_2026 = calc_unemployment_benefit(50_000_000, 48, event_date="2026-05-10", region=1)
    assert r_2026.details["cap_vnd"] == 26_550_000
    assert r_2026.details["monthly_benefit_vnd"] == 26_550_000
    assert "ngày làm việc thứ 11" in r_2026.summary_vi

    # Mức đóng cao 180 tháng -> trần tối đa 12 tháng hưởng
    r_max = calc_unemployment_benefit(10_000_000, 180, event_date="2026-05-10", region=1)
    assert r_max.details["benefit_months"] == 12
    assert r_max.details["monthly_benefit_vnd"] == 6_000_000


def test_auto_compute_legal_metrics_extracts_from_natural_vietnamese() -> None:
    # 1. Làm thêm 4h/ngày suốt 1 tháng
    res_ot = auto_compute_legal_metrics(
        "Công ty yêu cầu nhân viên làm thêm 4 giờ mỗi ngày trong suốt một tháng có đúng không?",
        event_date="2026-05-10",
    )
    assert any(r.tool_name == "check_overtime_limits" and r.details["monthly_exceeded"] for r in res_ot)

    # 2. So sánh lương tối thiểu 2025 vs 2026
    res_mw = auto_compute_legal_metrics(
        "So sánh mức lương tối thiểu vùng I giữa năm 2025 và 2026?",
        event_date="2026-05-10",
        comparison_date="2025-10-15",
    )
    assert any(r.tool_name == "compare_minimum_wage" and r.details["diff_vnd"] == 350_000 for r in res_mw)

    # 3. Tính trợ cấp thôi việc
    res_sev = auto_compute_legal_metrics(
        "Tôi làm việc 3 năm 8 tháng, mức lương bình quân 12 triệu, đã đóng BHTN 2 năm thì trợ cấp thôi việc bao nhiêu?",
        event_date="2026-05-10",
    )
    assert any(r.tool_name == "calc_severance" and r.details["amount_vnd"] == 12_000_000 for r in res_sev)
