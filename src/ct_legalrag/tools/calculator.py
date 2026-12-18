"""Bộ Công cụ Tính toán Pháp lý Tất định — `LegalCalculatorTool` (Phase 8 — P8.3).

Tách toàn bộ phép tính số học dễ sai khỏi LLM sang hàm Python thuần có độ chính xác 100%,
có nhận thức mốc hiệu lực thời gian (2024–2025 vs 2026):
  1. `get_minimum_wage`: Mức lương tối thiểu vùng theo NĐ 74/2024/NĐ-CP vs NĐ 293/2025/NĐ-CP.
  2. `check_overtime_limits`: Kiểm tra giới hạn làm thêm giờ (50%/ngày, 40h/tháng, 200–300h/năm).
  3. `calc_overtime_pay`: Tính tiền lương làm thêm giờ (150%/200%/300% + phụ cấp đêm Điều 98).
  4. `calc_notice_deadline`: Tính ngày hết hạn báo trước (ngày lịch & ngày làm việc trừ T7/CN/lễ).
  5. `calc_severance_or_job_loss`: Tính trợ cấp thôi việc (Điều 46) & mất việc làm (Điều 47, làm tròn Điều 8 NĐ 145).
  6. `calc_unemployment_benefit`: Tính trợ cấp thất nghiệp theo Luật 38/2013 vs Luật 74/2025.
  7. `auto_compute_legal_metrics`: Tự động trích xuất dữ kiện số từ câu hỏi tiếng Việt và chạy phép tính phù hợp.
"""

from __future__ import annotations

import re
from datetime import date, timedelta
from typing import Any, Literal

from pydantic import BaseModel, Field

# Ngày lễ dương lịch cố định tại Việt Nam (Điều 112 BLLĐ 2019)
FIXED_VN_HOLIDAYS: set[tuple[int, int]] = {
    (1, 1),   # Tết Dương lịch
    (4, 30),  # Ngày Chiến thắng
    (5, 1),   # Ngày Quốc tế Lao động
    (9, 2),   # Quốc khánh
}

# Bảng mức lương tối thiểu vùng (VNĐ) theo Nghị định 74/2024/NĐ-CP (01/07/2024 – 31/12/2025)
MIN_WAGE_2024: dict[int, tuple[int, int]] = {
    1: (4_960_000, 23_800),
    2: (4_410_000, 21_200),
    3: (3_860_000, 18_600),
    4: (3_450_000, 16_600),
}

# Bảng mức lương tối thiểu vùng (VNĐ) theo Nghị định 293/2025/NĐ-CP (từ 01/01/2026)
MIN_WAGE_2026: dict[int, tuple[int, int]] = {
    1: (5_310_000, 25_500),
    2: (4_730_000, 22_700),
    3: (4_140_000, 20_000),
    4: (3_700_000, 17_800),
}

BASE_SALARY_2024_2025 = 2_340_000  # Lương cơ sở theo NĐ 73/2024/NĐ-CP (cho khu vực công trước 2026)


class LegalCalculationResult(BaseModel):
    """Kết quả tính toán pháp lý tất định trả kèm cho LLM & giao diện."""

    tool_name: str
    title: str
    summary_vi: str
    legal_basis: str
    details: dict[str, Any] = Field(default_factory=dict)


def _fmt_vnd(amount: float | int) -> str:
    return f"{int(round(amount)):,}".replace(",", ".") + " đồng"


def get_minimum_wage(region: int, event_date: str = "2026-05-10") -> dict[str, Any]:
    """Trả về mức lương tối thiểu tháng và giờ đúng theo mốc thời gian `event_date`."""
    reg = region if region in (1, 2, 3, 4) else 1
    if event_date >= "2026-01-01":
        monthly, hourly = MIN_WAGE_2026[reg]
        decree = "Nghị định 293/2025/NĐ-CP (hiệu lực từ 01/01/2026)"
        doc_code = "293-2025-ND-CP"
    else:
        monthly, hourly = MIN_WAGE_2024[reg]
        decree = "Nghị định 74/2024/NĐ-CP (hiệu lực 01/07/2024 – 31/12/2025)"
        doc_code = "74-2024-ND-CP"
    return {
        "region": reg,
        "monthly_vnd": monthly,
        "hourly_vnd": hourly,
        "decree": decree,
        "doc_code": doc_code,
        "event_date": event_date,
    }


def check_overtime_limits(
    hours_per_day: float,
    work_days_per_month: int = 22,
    normal_hours_per_day: float = 8.0,
    annual_hours: float | None = None,
    special_300h_sector: bool = False,
) -> LegalCalculationResult:
    """Kiểm tra giới hạn số giờ làm thêm theo Điều 107 BLLĐ 2019 & Điều 60 NĐ 145/2020."""
    max_daily_ot = normal_hours_per_day * 0.5
    total_daily = normal_hours_per_day + hours_per_day
    est_monthly_min = round(hours_per_day * work_days_per_month, 1)
    est_monthly_max = round(hours_per_day * max(work_days_per_month, 26), 1)
    annual_cap = 300.0 if special_300h_sector else 200.0

    daily_exceeded = (hours_per_day > max_daily_ot + 1e-9) or (total_daily > 12.0 + 1e-9)
    monthly_exceeded = est_monthly_min > 40.0 + 1e-9
    annual_exceeded = (annual_hours is not None) and (annual_hours > annual_cap + 1e-9)

    violations: list[str] = []
    if daily_exceeded:
        violations.append(
            f"vượt trần ngày ({hours_per_day:g}h > tối đa {max_daily_ot:g}h = 50% của {normal_hours_per_day:g}h/ngày)"
        )
    if monthly_exceeded:
        violations.append(
            f"vượt trần tháng (ước tính {est_monthly_min:g}–{est_monthly_max:g} giờ/tháng > tối đa 40 giờ/tháng)"
        )
    if annual_exceeded and annual_hours is not None:
        violations.append(f"vượt trần năm ({annual_hours:g} giờ > tối đa {annual_cap:g} giờ/năm)")

    if violations:
        summary = (
            f"VI PHẠM giới hạn giờ làm thêm: {'; '.join(violations)}. "
            f"(Trần luật định: ≤ {max_daily_ot:g} giờ/ngày, ≤ 40 giờ/tháng, ≤ {int(annual_cap)} giờ/năm)."
        )
    else:
        summary = (
            f"Trong giới hạn số giờ làm thêm ({hours_per_day:g} giờ/ngày ≤ {max_daily_ot:g}h; "
            f"ước tính {est_monthly_min:g} giờ/tháng ≤ 40h/tháng; trần năm {int(annual_cap)} giờ/năm), "
            f"nhưng vẫn BẮT BUỘC có sự đồng ý tự nguyện của NLĐ."
        )

    return LegalCalculationResult(
        tool_name="check_overtime_limits",
        title="Kiểm tra giới hạn số giờ làm thêm",
        summary_vi=summary,
        legal_basis="Khoản 2, Khoản 3 Điều 107 BLLĐ 2019 & Điều 60 Nghị định 145/2020/NĐ-CP",
        details={
            "hours_per_day": hours_per_day,
            "max_daily_ot": max_daily_ot,
            "est_monthly_hours_22d": est_monthly_min,
            "est_monthly_hours_26d": est_monthly_max,
            "monthly_cap": 40.0,
            "annual_cap": annual_cap,
            "daily_exceeded": daily_exceeded,
            "monthly_exceeded": monthly_exceeded,
            "annual_exceeded": annual_exceeded,
        },
    )


def calc_overtime_pay(
    hourly_wage: float,
    overtime_hours: float,
    day_type: Literal["weekday", "weekly_rest", "holiday"] = "weekday",
    is_night: bool = False,
    worked_daytime_ot: bool = False,
) -> LegalCalculationResult:
    """Tính tiền lương làm thêm giờ & làm đêm theo Điều 98 BLLĐ 2019 và Điều 55–57 NĐ 145/2020."""
    base_map = {"weekday": 1.5, "weekly_rest": 2.0, "holiday": 3.0}
    label_map = {"weekday": "ngày thường", "weekly_rest": "ngày nghỉ hằng tuần", "holiday": "ngày nghỉ lễ, tết"}
    base_mult = base_map[day_type]

    if not is_night:
        effective_mult = base_mult
        formula_note = f"{int(base_mult * 100)}%"
    else:
        # Điều 98.3: lương làm thêm ban ngày + 30% lương ban đêm + 20% tiền lương tính theo đơn giá ban ngày
        daytime_ref = (
            1.5 if (day_type == "weekday" and worked_daytime_ot)
            else (1.0 if day_type == "weekday" else base_mult)
        )
        effective_mult = round(base_mult + 0.30 + 0.20 * daytime_ref, 4)
        formula_note = (
            f"{int(round(effective_mult * 100))}% "
            f"(= {int(base_mult * 100)}% + 30% ban đêm + 20% × {int(daytime_ref * 100)}%)"
        )

    total_pay = round(hourly_wage * overtime_hours * effective_mult)
    summary = (
        f"Tiền lương làm thêm {overtime_hours:g} giờ ({label_map[day_type]}"
        f"{', ban đêm' if is_night else ''}) với đơn giá {_fmt_vnd(hourly_wage)}/giờ = "
        f"**{_fmt_vnd(total_pay)}** (hệ số {formula_note})."
    )
    return LegalCalculationResult(
        tool_name="calc_overtime_pay",
        title="Tính tiền lương làm thêm giờ",
        summary_vi=summary,
        legal_basis="Điều 98 BLLĐ 2019 & Điều 55–57 Nghị định 145/2020/NĐ-CP",
        details={
            "hourly_wage": hourly_wage,
            "overtime_hours": overtime_hours,
            "day_type": day_type,
            "is_night": is_night,
            "effective_multiplier": effective_mult,
            "total_pay_vnd": total_pay,
        },
    )


def calc_notice_deadline(
    notice_date_iso: str,
    required_days: int,
    working_days_only: bool = False,
) -> LegalCalculationResult:
    """Tính ngày sớm nhất có hiệu lực sau thời hạn báo trước (ngày lịch hoặc ngày làm việc)."""
    start = date.fromisoformat(notice_date_iso)
    if not working_days_only:
        end = start + timedelta(days=required_days)
        unit_label = "ngày lịch"
    else:
        cur = start
        counted = 0
        while counted < required_days:
            cur += timedelta(days=1)
            if cur.weekday() >= 5:  # Thứ Bảy (5), Chủ Nhật (6)
                continue
            if (cur.month, cur.day) in FIXED_VN_HOLIDAYS:
                continue
            counted += 1
        end = cur
        unit_label = "ngày làm việc (đã trừ T7, CN và ngày lễ dương lịch cố định)"

    summary = (
        f"Thông báo ngày **{start.strftime('%d/%m/%Y')}**, báo trước tối thiểu **{required_days} {unit_label}** "
        f"→ ngày sớm nhất đủ hạn là **{end.strftime('%d/%m/%Y')}**."
    )
    return LegalCalculationResult(
        tool_name="calc_notice_deadline",
        title="Tính mốc hết hạn thời gian báo trước",
        summary_vi=summary,
        legal_basis="Điều 35, Điều 36, Điều 112 BLLĐ 2019 & Khoản 2 Điều 70 NĐ 145/2020/NĐ-CP",
        details={
            "notice_date": start.isoformat(),
            "required_days": required_days,
            "working_days_only": working_days_only,
            "deadline_date": end.isoformat(),
        },
    )


def round_allowance_years(total_months: int) -> float:
    """Quy tắc làm tròn thời gian tính trợ cấp thôi việc / mất việc làm (Khoản 3 Điều 8 NĐ 145/2020):
    từ 01 đến đủ 06 tháng tính 1/2 năm; trên 06 tháng tính 01 năm.
    """
    if total_months <= 0:
        return 0.0
    full_years, rem = divmod(total_months, 12)
    if rem == 0:
        return float(full_years)
    if rem <= 6:
        return full_years + 0.5
    return float(full_years + 1)


def calc_severance_or_job_loss(
    avg_salary_6m: float,
    total_worked_months: int,
    bhtn_months: int = 0,
    allowance_type: Literal["severance", "job_loss"] = "severance",
) -> LegalCalculationResult:
    """Tính trợ cấp thôi việc (Điều 46) hoặc trợ cấp mất việc làm (Điều 47) kèm làm tròn Điều 8 NĐ 145."""
    eligible_for_scheme = total_worked_months >= 12
    raw_eligible_months = max(0, total_worked_months - max(0, bhtn_months))
    rounded_years = round_allowance_years(raw_eligible_months)

    if not eligible_for_scheme:
        amount = 0
        summary = (
            f"NLĐ mới làm việc {total_worked_months} tháng (< 12 tháng thường xuyên) nên "
            f"**chưa đủ điều kiện** hưởng {'trợ cấp thôi việc' if allowance_type == 'severance' else 'trợ cấp mất việc làm'}."
        )
    elif allowance_type == "severance":
        amount = round(0.5 * rounded_years * avg_salary_6m)
        summary = (
            f"Thời gian tính trợ cấp thôi việc: {raw_eligible_months} tháng "
            f"(làm tròn thành **{rounded_years:g} năm** theo Điều 8 NĐ 145/2020) × 0,5 tháng × {_fmt_vnd(avg_salary_6m)} "
            f"= **{_fmt_vnd(amount)}**."
        )
    else:
        raw_amount = 1.0 * rounded_years * avg_salary_6m
        floor_amount = 2.0 * avg_salary_6m
        amount = round(max(raw_amount, floor_amount))
        floor_note = " (áp dụng mức sàn tối thiểu bằng 02 tháng tiền lương)" if raw_amount < floor_amount else ""
        summary = (
            f"Trợ cấp mất việc làm: {raw_eligible_months} tháng (làm tròn **{rounded_years:g} năm**) "
            f"× 01 tháng × {_fmt_vnd(avg_salary_6m)} = **{_fmt_vnd(amount)}**{floor_note}."
        )

    return LegalCalculationResult(
        tool_name=f"calc_{allowance_type}",
        title="Tính trợ cấp thôi việc" if allowance_type == "severance" else "Tính trợ cấp mất việc làm",
        summary_vi=summary,
        legal_basis=(
            "Điều 46 BLLĐ 2019 & Điều 8 Nghị định 145/2020/NĐ-CP"
            if allowance_type == "severance"
            else "Điều 47 BLLĐ 2019 & Điều 8 Nghị định 145/2020/NĐ-CP"
        ),
        details={
            "avg_salary_6m": avg_salary_6m,
            "total_worked_months": total_worked_months,
            "bhtn_months": bhtn_months,
            "eligible_months": raw_eligible_months,
            "rounded_years": rounded_years,
            "eligible": eligible_for_scheme,
            "amount_vnd": amount,
        },
    )


def calc_unemployment_benefit(
    avg_salary_6m: float,
    bhtn_months: int,
    event_date: str = "2026-05-10",
    region: int = 1,
    is_state_sector: bool = False,
) -> LegalCalculationResult:
    """Tính mức hưởng, trần tối đa, số tháng hưởng và thời điểm hưởng BHTN theo mốc 2025 vs 2026."""
    is_law_2025 = event_date >= "2026-01-01"
    mw = get_minimum_wage(region, event_date)

    if bhtn_months < 12:
        benefit_months = 0
    elif bhtn_months <= 36:
        benefit_months = 3
    else:
        benefit_months = min(12, 3 + (bhtn_months - 36) // 12)

    raw_monthly = 0.60 * avg_salary_6m
    if is_law_2025:
        cap_vnd = 5 * mw["monthly_vnd"]
        cap_basis = f"5 × lương tối thiểu Vùng {mw['region']} ({_fmt_vnd(mw['monthly_vnd'])} theo {mw['doc_code']})"
        start_day_note = "ngày làm việc thứ 11 kể từ ngày nộp đủ hồ sơ (Luật Việc làm 74/2025/QH15)"
        legal_basis = "Điều 39 Luật Việc làm 74/2025/QH15 & Nghị định 293/2025/NĐ-CP"
    else:
        if is_state_sector:
            cap_vnd = 5 * BASE_SALARY_2024_2025
            cap_basis = f"5 × lương cơ sở ({_fmt_vnd(BASE_SALARY_2024_2025)})"
        else:
            cap_vnd = 5 * mw["monthly_vnd"]
            cap_basis = f"5 × lương tối thiểu Vùng {mw['region']} ({_fmt_vnd(mw['monthly_vnd'])} theo {mw['doc_code']})"
        start_day_note = "ngày thứ 16 kể từ ngày nộp đủ hồ sơ (Luật Việc làm 38/2013/QH13)"
        legal_basis = "Điều 50 Luật Việc làm 38/2013/QH13 & Nghị định 74/2024/NĐ-CP"

    monthly_vnd = round(min(raw_monthly, cap_vnd)) if benefit_months > 0 else 0
    total_vnd = monthly_vnd * benefit_months
    capped = raw_monthly > cap_vnd

    if benefit_months == 0:
        summary = f"Chưa đủ tối thiểu 12 tháng đóng BHTN (mới đóng {bhtn_months} tháng) nên chưa đủ điều kiện hưởng."
    else:
        cap_tag = f" (đã chạm trần tối đa {_fmt_vnd(cap_vnd)} = {cap_basis})" if capped else f" (dưới trần {_fmt_vnd(cap_vnd)})"
        summary = (
            f"Mức hưởng BHTN: **{_fmt_vnd(monthly_vnd)}/tháng**{cap_tag}, "
            f"trong **{benefit_months} tháng** (tổng **{_fmt_vnd(total_vnd)}**); "
            f"bắt đầu hưởng từ **{start_day_note}**."
        )

    return LegalCalculationResult(
        tool_name="calc_unemployment_benefit",
        title="Tính mức hưởng & thời điểm hưởng trợ cấp thất nghiệp",
        summary_vi=summary,
        legal_basis=legal_basis,
        details={
            "avg_salary_6m": avg_salary_6m,
            "bhtn_months": bhtn_months,
            "benefit_months": benefit_months,
            "monthly_benefit_vnd": monthly_vnd,
            "total_benefit_vnd": total_vnd,
            "cap_vnd": cap_vnd,
            "is_capped": capped,
            "is_law_2025": is_law_2025,
        },
    )


def _parse_vnd_amount(text: str) -> float | None:
    """Trích xuất mức tiền lương từ văn bản tiếng Việt (VD: '15 triệu', '12,5 triệu', '60.000 đồng/giờ')."""
    m_tr = re.search(r"(\d+(?:[.,]\d+)?)\s*(?:triệu|tr\b)", text, re.I)
    if m_tr:
        return float(m_tr.group(1).replace(",", ".")) * 1_000_000
    m_k = re.search(r"(\d{1,3}(?:\.\d{3})+|\d{5,9})\s*(?:đồng|vnđ|vnd)", text, re.I)
    if m_k:
        return float(m_k.group(1).replace(".", ""))
    return None


def _parse_region(text: str) -> int:
    q = text.lower()
    if re.search(r"vùng\s*(?:iv|4)\b", q):
        return 4
    if re.search(r"vùng\s*(?:iii|3)\b", q):
        return 3
    if re.search(r"vùng\s*(?:ii|2)\b", q):
        return 2
    return 1


def auto_compute_legal_metrics(
    query: str,
    event_date: str = "2026-05-10",
    comparison_date: str | None = None,
) -> list[LegalCalculationResult]:
    """Tự động nhận diện dữ kiện số học trong câu hỏi và chạy công cụ tính tất định phù hợp."""
    q_low = query.lower()
    results: list[LegalCalculationResult] = []

    # 1. Tự kiểm tra trần làm thêm giờ khi câu hỏi nêu "làm thêm X giờ/ngày ... tháng"
    m_ot = re.search(r"làm\s+thêm\s+(\d+(?:[.,]\d+)?)\s*(?:giờ|tiếng)", q_low)
    if m_ot and re.search(r"mỗi ngày|1 ngày|một ngày|suốt.*tháng|trong.*tháng|cả tháng", q_low):
        hrs = float(m_ot.group(1).replace(",", "."))
        days_m = re.search(r"(\d+)\s*ngày\s*(?:/\s*tháng|trong tháng)", q_low)
        wd = int(days_m.group(1)) if days_m else 22
        results.append(check_overtime_limits(hours_per_day=hrs, work_days_per_month=wd))

    # 2. Tự đối chiếu mức lương tối thiểu vùng theo mốc thời gian (và so sánh 2 mốc nếu có)
    if any(k in q_low for k in ("lương tối thiểu", "74/2024", "293/2025")):
        reg = _parse_region(q_low)
        mw_new = get_minimum_wage(reg, event_date)
        if comparison_date:
            mw_old = get_minimum_wage(reg, comparison_date)
            diff = mw_new["monthly_vnd"] - mw_old["monthly_vnd"]
            pct = round(diff / mw_old["monthly_vnd"] * 100, 1) if mw_old["monthly_vnd"] else 0.0
            results.append(
                LegalCalculationResult(
                    tool_name="compare_minimum_wage",
                    title=f"Đối chiếu lương tối thiểu Vùng {reg} ({comparison_date[:4]} vs {event_date[:4]})",
                    summary_vi=(
                        f"Vùng {reg}: mốc {comparison_date} = **{_fmt_vnd(mw_old['monthly_vnd'])}/tháng** "
                        f"({_fmt_vnd(mw_old['hourly_vnd'])}/giờ, {mw_old['doc_code']}) → "
                        f"mốc {event_date} = **{_fmt_vnd(mw_new['monthly_vnd'])}/tháng** "
                        f"({_fmt_vnd(mw_new['hourly_vnd'])}/giờ, {mw_new['doc_code']}); "
                        f"tăng **+{_fmt_vnd(diff)}/tháng** (+{pct}%)."
                    ),
                    legal_basis="Điều 3 NĐ 74/2024/NĐ-CP & Điều 3 NĐ 293/2025/NĐ-CP",
                    details={"old": mw_old, "new": mw_new, "diff_vnd": diff, "pct_change": pct},
                )
            )
        else:
            results.append(
                LegalCalculationResult(
                    tool_name="get_minimum_wage",
                    title=f"Mức lương tối thiểu Vùng {reg} tại mốc {event_date}",
                    summary_vi=(
                        f"Mức lương tối thiểu Vùng {reg} áp dụng tại {event_date}: "
                        f"**{_fmt_vnd(mw_new['monthly_vnd'])}/tháng** và **{_fmt_vnd(mw_new['hourly_vnd'])}/giờ** "
                        f"({mw_new['decree']})."
                    ),
                    legal_basis=f"Điều 3 {mw_new['decree']}",
                    details=mw_new,
                )
            )

    # 3. Tự tính trợ cấp thôi việc / mất việc làm khi có mức lương & số năm/tháng làm việc
    if any(k in q_low for k in ("trợ cấp thôi việc", "trợ cấp mất việc")):
        salary = _parse_vnd_amount(q_low)
        m_ym = re.search(r"(\d+)\s*năm(?:\s*(\d+)\s*tháng)?", q_low)
        if salary and salary >= 1_000_000 and m_ym:
            yrs = int(m_ym.group(1))
            mos = int(m_ym.group(2) or 0)
            total_m = yrs * 12 + mos
            m_bhtn = re.search(r"(?:đóng|tham gia)\s*bhtn\s*(\d+)\s*năm(?:\s*(\d+)\s*tháng)?", q_low)
            bhtn_m = (int(m_bhtn.group(1)) * 12 + int(m_bhtn.group(2) or 0)) if m_bhtn else 0
            kind: Literal["severance", "job_loss"] = "job_loss" if "mất việc" in q_low else "severance"
            results.append(calc_severance_or_job_loss(salary, total_m, bhtn_m, allowance_type=kind))

    # 4. Tự tính trợ cấp thất nghiệp khi có mức lương bình quân & số tháng đóng BHTN
    if any(k in q_low for k in ("trợ cấp thất nghiệp", "bhtn")) and "tính" in q_low or (
        any(k in q_low for k in ("trợ cấp thất nghiệp", "hưởng bhtn"))
        and re.search(r"\d+\s*(?:triệu|tr\b)", q_low)
    ):
        salary = _parse_vnd_amount(q_low)
        m_bm = re.search(r"(\d+)\s*tháng\s*(?:đóng\s*)?(?:bhtn|bảo hiểm thất nghiệp)", q_low)
        if not m_bm:
            m_bm = re.search(r"(?:đóng\s*(?:đủ\s*)?(?:bhtn|bảo hiểm thất nghiệp)\s*(?:được\s*)?)(\d+)\s*(tháng|năm)", q_low)
        if salary and salary >= 1_000_000 and m_bm:
            if m_bm.lastindex == 2 and m_bm.group(2) == "năm":
                bm = int(m_bm.group(1)) * 12
            else:
                bm = int(m_bm.group(1))
            results.append(
                calc_unemployment_benefit(
                    salary,
                    bm,
                    event_date=event_date,
                    region=_parse_region(q_low),
                )
            )

    return results
