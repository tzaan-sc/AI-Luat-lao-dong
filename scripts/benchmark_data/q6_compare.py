"""Nhóm Q6_compare: 22 câu hỏi so sánh trực tiếp quy định giữa 2 mốc thời gian [event_date, comparison_date]."""

from __future__ import annotations

from typing import Any

Q6_COMPARE_ITEMS: list[dict[str, Any]] = [
    # --- SO SÁNH 1: Luật Việc làm 38/2013 (2025) vs Luật Việc làm 74/2025 (2026) — 6 câu ---
    {
        "id": "BENCH_179",
        "category": "Q6_compare",
        "actor_role": "employee",
        "query": "So sánh điều kiện loại trừ hưởng trợ cấp thất nghiệp liên quan đến lương hưu giữa người nghỉ việc vào tháng 10/2025 và người nghỉ việc vào tháng 03/2026?",
        "event_date": "2026-03-15",
        "comparison_date": "2025-10-15",
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "38-2013-QH13:v2015:Art49:Cl1:Ptb",
            "74-2025-QH15:v2026:Art38:Cl1:Pta",
        ],
        "required_conditions": [
            {
                "condition_id": "C_UNEMPLOYMENT_ELIGIBILITY",
                "description": "So sánh điều kiện chấm dứt HĐLĐ hưởng BHTN giữa Luật 38/2013 và Luật 74/2025",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "74-2025-QH15:v2026:Art38:Cl1:Pta",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_UNEMPLOYMENT_EXCLUSIONS",
                "description": "Tháng 10/2025 (Luật 38/2013 Điều 49.1.b): chỉ loại trừ người 'hưởng lương hưu, trợ cấp mất sức lao động hằng tháng'. Tháng 03/2026 (Luật 74/2025 Điều 38.1.a): mở rộng loại trừ ngay cả 'người lao động nghỉ việc khi đủ điều kiện hưởng lương hưu'",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "38-2013-QH13:v2015:Art49:Cl1:Ptb",
            }
        ],
        "gold_answer_summary": "Khác biệt cốt lõi: Tại tháng 10/2025 (điểm b khoản 1 Điều 49 Luật 38/2013/QH13), chỉ loại trừ người đang 'hưởng lương hưu, trợ cấp mất sức lao động hằng tháng'. Từ 01/01/2026 (điểm a khoản 1 Điều 38 Luật 74/2025/QH15), phạm vi loại trừ được siết chặt thành 'người lao động nghỉ việc khi đủ điều kiện hưởng lương hưu' — tức dù chưa nộp hồ sơ hưởng lương hưu vẫn không được hưởng trợ cấp thất nghiệp.",
        "verification_notes": "So sánh 2 mốc 2025-10-15 (38/2013) vs 2026-03-15 (74/2025).",
    },
    {
        "id": "BENCH_180",
        "category": "Q6_compare",
        "actor_role": "employee",
        "query": "Thời gian chờ và thời điểm bắt đầu hưởng trợ cấp thất nghiệp kể từ ngày nộp đủ hồ sơ thay đổi như thế nào giữa tháng 11/2025 và tháng 02/2026?",
        "event_date": "2026-02-15",
        "comparison_date": "2025-11-15",
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "38-2013-QH13:v2015:Art49:Cl4",
            "38-2013-QH13:v2015:Art50:Cl3",
            "74-2025-QH15:v2026:Art38:Cl1:Ptd",
            "74-2025-QH15:v2026:Art39:Cl3",
        ],
        "required_conditions": [
            {
                "condition_id": "C_UNEMPLOYMENT_WAITING_AND_BENEFIT",
                "description": "Tháng 11/2025 (Luật 38/2013): chờ 15 ngày, hưởng từ ngày thứ 16. Tháng 02/2026 (Luật 74/2025): rút ngắn còn chờ 10 ngày làm việc, hưởng từ ngày làm việc thứ 11",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "74-2025-QH15:v2026:Art39:Cl3",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Thời gian chờ được rút ngắn đáng kể từ 01/01/2026: (1) Tháng 11/2025 (Điều 49.4 và Điều 50.3 Luật 38/2013/QH13): chưa tìm được việc làm sau 15 ngày và thời điểm hưởng tính từ ngày thứ 16 kể từ ngày nộp đủ hồ sơ; (2) Tháng 02/2026 (Điều 38.1.d và Điều 39.3 Luật 74/2025/QH15): rút xuống còn 10 ngày làm việc và bắt đầu hưởng từ ngày làm việc thứ 11 kể từ ngày nộp đủ hồ sơ.",
        "verification_notes": "So sánh 2 mốc 2025-11-15 vs 2026-02-15.",
    },
    {
        "id": "BENCH_181",
        "category": "Q6_compare",
        "actor_role": "both",
        "query": "So sánh mức trần tối đa hưởng trợ cấp thất nghiệp hằng tháng giữa quy định áp dụng tháng 09/2025 và quy định áp dụng tháng 04/2026 (đặc biệt đối với viên chức hưởng lương theo chế độ Nhà nước)?",
        "event_date": "2026-04-10",
        "comparison_date": "2025-09-10",
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "38-2013-QH13:v2015:Art50:Cl1",
            "74-2025-QH15:v2026:Art39:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_UNEMPLOYMENT_WAITING_AND_BENEFIT",
                "description": "Luật 38/2013 (09/2025) tách 2 mức trần: 05 lần mức lương cơ sở (khu vực Nhà nước) và 05 lần mức lương tối thiểu vùng (doanh nghiệp). Luật 74/2025 (04/2026) thống nhất 1 mức trần duy nhất: tối đa 05 lần mức lương tối thiểu tháng theo vùng",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "74-2025-QH15:v2026:Art39:Cl1",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Cùng giữ tỷ lệ 60% bình quân 06 tháng đóng BHTN nhưng thay đổi mức trần tối đa: (1) Tháng 09/2025 (Điều 50.1 Luật 38/2013): viên chức/khu vực hưởng lương Nhà nước bị giới hạn 05 lần mức lương cơ sở, còn khu vực doanh nghiệp là 05 lần mức lương tối thiểu vùng; (2) Tháng 04/2026 (Điều 39.1 Luật 74/2025): thống nhất mức trần chung cho mọi đối tượng là tối đa 05 lần mức lương tối thiểu tháng theo vùng tại tháng cuối cùng đóng BHTN.",
        "verification_notes": "So sánh Điều 50.1 Luật 38/2013 vs Điều 39.1 Luật 74/2025.",
    },
    {
        "id": "BENCH_182",
        "category": "Q6_compare",
        "actor_role": "employee",
        "query": "Đối với người lao động ký hợp đồng lao động ngắn hạn dưới 12 tháng, điều kiện loại hợp đồng thuộc diện tham gia BHTN và khung thời gian đóng đủ 12 tháng thay đổi ra sao giữa năm 2025 và năm 2026?",
        "event_date": "2026-05-01",
        "comparison_date": "2025-05-01",
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "38-2013-QH13:v2015:Art43:Cl1:Ptc",
            "38-2013-QH13:v2015:Art49:Cl2",
            "74-2025-QH15:v2026:Art31:Cl1:Pta",
            "74-2025-QH15:v2026:Art38:Cl1:Ptb",
        ],
        "required_conditions": [
            {
                "condition_id": "C_UNEMPLOYMENT_CONTRIBUTION_AND_FILING",
                "description": "Năm 2025 (Luật 38/2013): chỉ mở rộng từ HĐ mùa vụ/công việc đủ 03 tháng đến dưới 12 tháng. Năm 2026 (Luật 74/2025): mở rộng đối tượng tham gia xuống HĐLĐ xác định thời hạn từ đủ 01 tháng trở lên (Điều 31.1.a) và giữ cửa sổ đóng đủ 12 tháng trong 36 tháng cho HĐ từ đủ 01 tháng đến dưới 12 tháng (Điều 38.1.b)",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "74-2025-QH15:v2026:Art38:Cl1:Ptb",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Luật Việc làm 74/2025/QH15 (từ 01/01/2026) mở rộng độ bao phủ BHTN cho HĐ ngắn hạn so với Luật 38/2013: năm 2025 chỉ áp dụng với HĐ mùa vụ/công việc từ đủ 03 tháng đến dưới 12 tháng (Điều 43.1.c, 49.2 Luật 38/2013); sang năm 2026 mở rộng xuống tận HĐLĐ xác định thời hạn từ đủ 01 tháng trở lên (Điều 31.1.a Luật 74/2025) và áp dụng cửa sổ đóng đủ 12 tháng trong 36 tháng cho HĐ từ đủ 01 tháng đến dưới 12 tháng (Điều 38.1.b).",
        "verification_notes": "So sánh mở rộng đối tượng HĐ ngắn hạn (3 tháng -> 1 tháng) giữa 38/2013 và 74/2025.",
    },
    {
        "id": "BENCH_183",
        "category": "Q6_compare",
        "actor_role": "employee",
        "query": "Thời gian hưởng trợ cấp thất nghiệp tối đa (12 tháng) và công thức tính số tháng hưởng (36 tháng đầu = 03 tháng, mỗi 12 tháng tiếp theo thêm 01 tháng) có thay đổi gì giữa năm 2025 (Luật 38/2013) và năm 2026 (Luật 74/2025) không?",
        "event_date": "2026-04-01",
        "comparison_date": "2025-04-01",
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "38-2013-QH13:v2015:Art50:Cl2",
            "74-2025-QH15:v2026:Art39:Cl2",
        ],
        "required_conditions": [
            {
                "condition_id": "C_UNEMPLOYMENT_WAITING_AND_BENEFIT",
                "description": "Công thức số tháng hưởng và trần tối đa 12 tháng được GIỮ NGUYÊN giữa Điều 50.2 Luật 38/2013 và Điều 39.2 Luật 74/2025",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "74-2025-QH15:v2026:Art39:Cl2",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Không thay đổi. Cả khoản 2 Điều 50 Luật Việc làm 38/2013 (năm 2025) và khoản 2 Điều 39 Luật Việc làm 74/2025 (năm 2026) đều giữ nguyên công thức: đóng đủ 12 tháng đến đủ 36 tháng được hưởng 03 tháng trợ cấp thất nghiệp; sau đó cứ đóng đủ thêm 12 tháng hưởng thêm 01 tháng nhưng tối đa không quá 12 tháng.",
        "verification_notes": "Kiểm tra khả năng so sánh trung thực cả điểm KHÔNG đổi (tránh hallucinate khác biệt giả!).",
    },
    {
        "id": "BENCH_184",
        "category": "Q6_compare",
        "actor_role": "employee",
        "query": "So sánh căn cứ tính 06 tháng bình quân tiền lương đóng bảo hiểm thất nghiệp giữa tháng 12/2025 (Luật 38/2013) và tháng 03/2026 (Luật 74/2025) đối với người lao động có tháng gián đoạn trước khi nghỉ việc?",
        "event_date": "2026-03-20",
        "comparison_date": "2025-12-20",
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "38-2013-QH13:v2015:Art50:Cl1",
            "74-2025-QH15:v2026:Art39:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_UNEMPLOYMENT_WAITING_AND_BENEFIT",
                "description": "Luật 38/2013 (Điều 50.1) ghi '06 tháng liền kề trước khi thất nghiệp', trong khi Luật 74/2025 (Điều 39.1) làm rõ thành '06 tháng đã đóng bảo hiểm thất nghiệp gần nhất trước khi chấm dứt HĐLĐ'",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "74-2025-QH15:v2026:Art39:Cl1",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Có sự điều chỉnh làm rõ về thuật ngữ tính bình quân 06 tháng: khoản 1 Điều 50 Luật 38/2013 (12/2025) quy định '06 tháng liền kề trước khi thất nghiệp', còn khoản 1 Điều 39 Luật 74/2025 (03/2026) quy định chính xác hơn là '06 tháng đã đóng bảo hiểm thất nghiệp gần nhất trước khi chấm dứt hợp đồng lao động, hợp đồng làm việc hoặc chấm dứt làm việc' (tránh vướng mắc khi có tháng nghỉ không lương/gián đoạn đóng BHTN).",
        "verification_notes": "So sánh chi tiết câu chữ nguyên văn giữa 38/2013 Art50:Cl1 và 74/2025 Art39:Cl1.",
    },
    # --- SO SÁNH 2: BLLĐ 2019 bản gốc (v2021) vs Sửa đổi 2026 trong 18/VBHN-VPQH (Điều 139, 154, 61, 59) — 5 câu ---
    {
        "id": "BENCH_185",
        "category": "Q6_compare",
        "actor_role": "employee",
        "query": "So sánh thời gian nghỉ thai sản của lao động nữ sinh con thứ hai (sinh một con) giữa thời điểm tháng 06/2026 và thời điểm tháng 08/2026?",
        "event_date": "2026-08-15",
        "comparison_date": "2026-06-15",
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art139:Cl1",
            "45-2019-QH14:v2026-07:Art139:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_MATERNITY_LEAVE_DURATION",
                "description": "Tháng 06/2026 (Điều 139.1 bản v2021): nghỉ thai sản 06 tháng. Tháng 08/2026 (Điều 139.1 bản v2026-07 sửa bởi Luật Dân số 113/2025/QH15, hiệu lực 01/07/2026): sinh con thứ hai được nghỉ 07 tháng (nghỉ trước sinh vẫn tối đa 02 tháng)",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2026-07:Art139:Cl1",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Tăng thêm 01 tháng từ mốc 01/07/2026: (1) Tháng 06/2026 (khoản 1 Điều 139 BLLĐ 45/2019/QH14 bản gốc): lao động nữ sinh con thứ hai được nghỉ thai sản 06 tháng; (2) Tháng 08/2026 (khoản 1 Điều 139 sửa đổi theo Luật Dân số 113/2025/QH15, hiệu lực 01/07/2026): trường hợp sinh con thứ hai được nghỉ thai sản 07 tháng (thời gian nghỉ trước sinh vẫn không quá 02 tháng).",
        "verification_notes": "So sánh trực tiếp v2021:Art139:Cl1 (2026-06-15) vs v2026-07:Art139:Cl1 (2026-08-15).",
    },
    {
        "id": "BENCH_186",
        "category": "Q6_compare",
        "actor_role": "both",
        "query": "So sánh quy định về điều kiện lao động nữ đi làm lại sớm trước khi hết thời gian nghỉ thai sản (khoản 4 Điều 139) giữa tháng 05/2026 và tháng 09/2026: mốc tối thiểu 04 tháng có thay đổi khi Luật Dân số 113/2025 có hiệu lực không?",
        "event_date": "2026-09-01",
        "comparison_date": "2026-05-01",
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art139:Cl4",
            "45-2019-QH14:v2026-07:Art139:Cl4",
        ],
        "required_conditions": [
            {
                "condition_id": "C_MATERNITY_EARLY_RETURN",
                "description": "Luật Dân số 113/2025 chỉ sửa đổi khoản 1 Điều 139; khoản 4 Điều 139 giữ nguyên mốc nghỉ tối thiểu 04 tháng, báo trước, được NSDLĐ đồng ý và có xác nhận y tế",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2026-07:Art139:Cl4",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Không thay đổi. Luật Dân số 113/2025/QH15 (hiệu lực 01/07/2026) chỉ sửa đổi khoản 1 Điều 139 (tăng nghỉ thai sản con thứ hai lên 07 tháng), còn khoản 4 Điều 139 giữ nguyên hoàn toàn ở cả hai mốc: lao động nữ vẫn được đi làm sớm khi đã nghỉ ít nhất 04 tháng, báo trước, được NSDLĐ đồng ý và có xác nhận của cơ sở khám chữa bệnh có thẩm quyền.",
        "verification_notes": "Kiểm tra phân biệt chính xác khoản bị sửa (Cl1) vs khoản không bị sửa (Cl4) của Điều 139.",
    },
    {
        "id": "BENCH_187",
        "category": "Q6_compare",
        "actor_role": "employer",
        "query": "So sánh danh mục trường hợp người lao động nước ngoài làm việc tại Việt Nam không thuộc diện cấp giấy phép lao động tại Điều 154 Bộ luật Lao động giữa tháng 10/2025 và tháng 04/2026?",
        "event_date": "2026-04-10",
        "comparison_date": "2025-10-10",
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art154",
            "45-2019-QH14:v2026-01:Art154:Cl8a",
        ],
        "required_conditions": [
            {
                "condition_id": "C_FOREIGN_WORK_PERMIT_EXEMPTION",
                "description": "Tháng 10/2025 (bản v2021): gồm 9 khoản (1–9). Từ 01/01/2026 (bản v2026-01): bổ sung khoản 8a miễn giấy phép lao động cho 'Nhân lực công nghiệp công nghệ số chất lượng cao' theo Luật 71/2025/QH15",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2026-01:Art154:Cl8a",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Từ 01/01/2026, Điều 154 BLLĐ được bổ sung thêm một nhóm miễn giấy phép lao động mới: trong khi tháng 10/2025 (bản v2021) chỉ có 9 khoản (khoản 1 đến 9), từ 01/01/2026 (Luật Công nghiệp công nghệ số 71/2025/QH15, hợp nhất tại 18/VBHN-VPQH) bổ sung khoản 8a miễn giấy phép lao động cho 'nhân lực công nghiệp công nghệ số chất lượng cao theo quy định của pháp luật về công nghiệp công nghệ số'.",
        "verification_notes": "So sánh trực tiếp v2021:Art154 vs v2026-01:Art154:Cl8a.",
    },
    {
        "id": "BENCH_188",
        "category": "Q6_compare",
        "actor_role": "employer",
        "query": "So sánh quy định tại khoản 3 Điều 61 Bộ luật Lao động về việc doanh nghiệp tuyển người vào học nghề, tập nghề để làm việc cho mình giữa năm 2025 và năm 2026?",
        "event_date": "2026-03-15",
        "comparison_date": "2025-09-15",
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art61:Cl3",
            "45-2019-QH14:v2026-01:Art61:Cl3",
        ],
        "required_conditions": [
            {
                "condition_id": "C_VOCATIONAL_TRAINING_NO_TUITION",
                "description": "Năm 2025 (v2021): ghi 3 nội dung (không phải đăng ký hoạt động GDNN; không được thu học phí; phải ký hợp đồng đào tạo theo Luật GDNN). Từ 01/01/2026 (Luật 124/2025/QH15): rút gọn còn quy định không được thu học phí",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2026-01:Art61:Cl3",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Khoản 3 Điều 61 BLLĐ được sửa đổi theo hướng rút gọn từ 01/01/2026 (Luật Giáo dục nghề nghiệp 124/2025/QH15): bản năm 2025 (v2021) quy định NSDLĐ không phải đăng ký hoạt động giáo dục nghề nghiệp, không được thu học phí và phải ký hợp đồng đào tạo theo Luật GDNN; bản năm 2026 (v2026-01) chỉ còn quy định ngắn gọn 'Người sử dụng lao động tuyển người vào học nghề, tập nghề để làm việc cho mình thì không được thu học phí'.",
        "verification_notes": "So sánh chính xác v2021:Art61:Cl3 vs v2026-01:Art61:Cl3 đã xác minh trực tiếp từ PDF 18/VBHN-VPQH.",
    },
    {
        "id": "BENCH_189",
        "category": "Q6_compare",
        "actor_role": "employer",
        "query": "So sánh chính sách khuyến khích doanh nghiệp phối hợp với cơ sở giáo dục nghề nghiệp tại điểm a khoản 2 Điều 59 Bộ luật Lao động giữa tháng 11/2025 và tháng 02/2026?",
        "event_date": "2026-02-20",
        "comparison_date": "2025-11-20",
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art59:Cl2:Pta",
            "45-2019-QH14:v2026-01:Art59:Cl2:Pta",
        ],
        "required_conditions": [
            {
                "condition_id": "C_VOCATIONAL_COOPERATION",
                "description": "Từ 01/01/2026 (Luật 124/2025/QH15), điểm a khoản 2 Điều 59 bổ sung thêm 'chương trình giáo dục trung học nghề' bên cạnh các chương trình đào tạo trình độ sơ cấp, trung cấp, cao đẳng",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2026-01:Art59:Cl2:Pta",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Từ 01/01/2026 (điểm a khoản 1 Điều 43 Luật Giáo dục nghề nghiệp 124/2025/QH15), điểm a khoản 2 Điều 59 BLLĐ được sửa đổi để bổ sung cụ thể 'chương trình giáo dục trung học nghề' cùng các chương trình đào tạo trình độ sơ cấp, trung cấp, cao đẳng (thay cho cách diễn đạt cũ năm 2025 là 'các trình độ sơ cấp, trung cấp, cao đẳng và các chương trình đào tạo nghề nghiệp khác').",
        "verification_notes": "So sánh v2021:Art59:Cl2:Pta vs v2026-01:Art59:Cl2:Pta.",
    },
    # --- SO SÁNH 3: Hợp đồng lao động điện tử trước vs sau Nghị định 337/2025/NĐ-CP (2025 vs 2026) — 4 câu ---
    {
        "id": "BENCH_190",
        "category": "Q6_compare",
        "actor_role": "both",
        "query": "So sánh khung pháp lý điều chỉnh việc giao kết và chấm dứt hợp đồng lao động điện tử giữa tháng 10/2025 và tháng 08/2026?",
        "event_date": "2026-08-15",
        "comparison_date": "2025-10-15",
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art14:Cl1",
            "337-2025-ND-CP:v2026:Art06:Cl4",
            "337-2025-ND-CP:v2026:Art09:Cl1",
            "337-2025-ND-CP:v2026:Art09:Cl3",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ECONTRACT_VALID_EXECUTION",
                "description": "Tháng 10/2025 chỉ có nguyên tắc chung tại Điều 14.1 BLLĐ 2019 và Luật Giao dịch điện tử. Tháng 08/2026 áp dụng Nghị định chuyên biệt 337/2025/NĐ-CP: bắt buộc qua Nhà cung cấp eContract đủ điều kiện, ký số + dấu thời gian + chứng thực thông điệp dữ liệu, gửi Nền tảng gắn ID trong 24 giờ và gắn cùng ID khi chấm dứt",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "337-2025-ND-CP:v2026:Art09:Cl3",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Có bước tiến lớn về quy định chi tiết từ 2026: (1) Tháng 10/2025 mới chỉ có quy định khung tại khoản 1 Điều 14 BLLĐ 2019 công nhận giá trị HĐLĐ điện tử như văn bản giấy theo pháp luật giao dịch điện tử; (2) Tháng 08/2026 áp dụng Nghị định 337/2025/NĐ-CP (hiệu lực 01/01/2026) quy định chi tiết điều kiện eContract, xác thực định danh, ký số, dấu thời gian, chứng thực, gắn mã định danh ID trên Nền tảng trong 24 giờ (Điều 6.4) và yêu cầu chấm dứt HĐLĐ điện tử phải gắn cùng ID gốc (Điều 9.1, 9.3).",
        "verification_notes": "So sánh 2025-10-15 (chỉ có Art14.1 BLLĐ) vs 2026-08-15 (thêm NĐ 337/2025).",
    },
    {
        "id": "BENCH_191",
        "category": "Q6_compare",
        "actor_role": "employer",
        "query": "Việc chuyển đổi một hợp đồng lao động bản giấy sang dạng điện tử để thực hiện chấm dứt bằng thông điệp dữ liệu khác nhau thế nào giữa thời điểm tháng 09/2025 (chưa có Nghị định 337/2025) và tháng 09/2026?",
        "event_date": "2026-09-15",
        "comparison_date": "2025-09-15",
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art14:Cl1",
            "337-2025-ND-CP:v2026:Art08:Cl1",
            "337-2025-ND-CP:v2026:Art09:Cl2",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ECONTRACT_TERMINATION_PROCEDURE",
                "description": "Tháng 09/2025 chưa có trình tự chuyển đổi chuyên biệt cho HĐLĐ (chỉ dẫn chiếu chung Điều 14.1 BLLĐ). Tháng 09/2026 (Điều 8.1 & Điều 9.2 NĐ 337/2025) quy định bắt buộc 2 bước: xác thực định danh chủ thể + người có thẩm quyền của NSDLĐ ký số xác nhận chuyển đổi và gắn ID trước khi lập thông báo chấm dứt điện tử",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "337-2025-ND-CP:v2026:Art09:Cl2",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Tại tháng 09/2025 chưa có quy trình chuyển đổi chuyên biệt dành riêng cho hợp đồng lao động (chỉ áp dụng chung Điều 14.1 BLLĐ 2019 và pháp luật giao dịch điện tử). Đến tháng 09/2026, khoản 1 Điều 8 và khoản 2 Điều 9 Nghị định 337/2025/NĐ-CP quy định bắt buộc: muốn chấm dứt HĐLĐ bản giấy qua thông điệp dữ liệu phải chuyển đổi trước sang HĐLĐ điện tử (xác thực định danh các bên, người có thẩm quyền của NSDLĐ ký số xác nhận và gắn ID), rồi mới thực hiện chấm dứt HĐLĐ điện tử gắn cùng ID đó.",
        "verification_notes": "So sánh quy trình chuyển đổi giấy -> điện tử 2025 vs 2026.",
    },
    {
        "id": "BENCH_192",
        "category": "Q6_compare",
        "actor_role": "both",
        "query": "So sánh giá trị pháp lý và yêu cầu áp dụng của hợp đồng lao động điện tử đã ký vào tháng 05/2025 (đang tiếp tục thực hiện qua năm 2026) với hợp đồng lao động điện tử ký mới vào tháng 08/2026?",
        "event_date": "2026-08-10",
        "comparison_date": "2025-05-10",
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art14:Cl1",
            "337-2025-ND-CP:v2026:Art06:Cl4",
            "337-2025-ND-CP:v2026:Art29:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ECONTRACT_TRANSITIONAL",
                "description": "HĐ ký tháng 05/2025 được tiếp tục thực hiện đến hết hạn theo pháp luật lao động & giao dịch điện tử và có giá trị tương đương (Điều 29.1 NĐ 337/2025); còn HĐ ký mới tháng 08/2026 bắt buộc tuân thủ đầy đủ chuẩn eContract, ký số, dấu thời gian, chứng thực và gắn ID trong 24 giờ (Điều 6.4)",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "337-2025-ND-CP:v2026:Art29:Cl1",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Cả hai đều có giá trị pháp lý như văn bản giấy (Điều 14.1 BLLĐ và Điều 29.1 NĐ 337/2025), nhưng khác nhau về yêu cầu tuân thủ kỹ thuật: HĐLĐ điện tử đã ký tháng 05/2025 được hưởng quy định chuyển tiếp (tiếp tục thực hiện đến hết thời hạn mà không phải ký lại theo Điều 29.1), trong khi HĐLĐ điện tử ký mới vào tháng 08/2026 phải đáp ứng đầy đủ điều kiện tại Điều 6 và Điều 7 NĐ 337/2025/NĐ-CP (thực hiện qua Nhà cung cấp eContract, xác thực định danh, ký số, dấu thời gian, chứng thực và gửi Nền tảng gắn ID trong 24 giờ).",
        "verification_notes": "So sánh HĐ chuyển tiếp (05/2025) vs HĐ ký mới (08/2026) theo Điều 29.1 và Điều 6.4 NĐ 337/2025.",
    },
    {
        "id": "BENCH_193",
        "category": "Q6_compare",
        "actor_role": "employer",
        "query": "So sánh cách xác định thời điểm có hiệu lực của hợp đồng lao động điện tử giữa quy định chung của Bộ luật Lao động năm 2025 và quy định chi tiết tại Nghị định 337/2025/NĐ-CP áp dụng năm 2026?",
        "event_date": "2026-07-15",
        "comparison_date": "2025-07-15",
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art23",
            "337-2025-ND-CP:v2026:Art07",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ECONTRACT_VALID_EXECUTION",
                "description": "Điều 23 BLLĐ 2019 quy định chung HĐLĐ có hiệu lực kể từ ngày hai bên giao kết (trừ khi thỏa thuận khác); Điều 7 NĐ 337/2025 (năm 2026) cụ thể hóa mốc hiệu lực cho HĐLĐ điện tử là thời điểm bên sau cùng ký số, gắn dấu thời gian và có chứng thực thông điệp dữ liệu của Nhà cung cấp eContract",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "337-2025-ND-CP:v2026:Art07",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Năm 2025 áp dụng quy định chung tại Điều 23 BLLĐ 2019: HĐLĐ có hiệu lực kể từ ngày hai bên giao kết (trừ khi hai bên có thỏa thuận hoặc pháp luật quy định khác). Năm 2026, Điều 7 Nghị định 337/2025/NĐ-CP cụ thể hóa thời điểm có hiệu lực của HĐLĐ điện tử là kể từ thời điểm bên sau cùng ký số, dấu thời gian gắn kèm chữ ký số của các chủ thể giao kết và chứng thực thông điệp dữ liệu của Nhà cung cấp eContract vào HĐLĐ điện tử (trừ khi các bên có thỏa thuận khác).",
        "verification_notes": "So sánh Điều 23 BLLĐ 2019 vs Điều 7 NĐ 337/2025/NĐ-CP.",
    },
    # --- SO SÁNH 4: Bộ luật Lao động 2012 (2020) vs Bộ luật Lao động 2019 (2021/2026) — 7 câu ---
    {
        "id": "BENCH_194",
        "category": "Q6_compare",
        "actor_role": "employee",
        "query": "So sánh quyền đơn phương chấm dứt hợp đồng lao động xác định thời hạn của người lao động giữa năm 2020 (BLLĐ 2012) và năm 2026 (BLLĐ 2019)?",
        "event_date": "2026-04-01",
        "comparison_date": "2020-04-01",
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "10-2012-QH13:v2013:Art37:Cl1",
            "10-2012-QH13:v2013:Art37:Cl2",
            "45-2019-QH14:v2021:Art35:Cl1",
            "45-2019-QH14:v2021:Art35:Cl2",
        ],
        "required_conditions": [
            {
                "condition_id": "C_EE_UNILATERAL_GROUND_AND_NOTICE",
                "description": "Năm 2020 (Điều 37 BLLĐ 2012): NLĐ HĐ xác định thời hạn BẮT BUỘC phải có lý do luật định (a–g) mới được nghỉ và vẫn phải báo trước 3/30 ngày. Năm 2026 (Điều 35 BLLĐ 2019): bãi bỏ yêu cầu lý do (chỉ cần báo trước 30 ngày / 3 ngày làm việc) và bổ sung 7 trường hợp được nghỉ ngay không cần báo trước tại khoản 2",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art35:Cl1",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_EMPLOYEE_NO_NOTICE_NEEDED",
                "description": "BLLĐ 2019 bổ sung cơ chế miễn báo trước hoàn toàn tại khoản 2 Điều 35 (BLLĐ 2012 không có cơ chế miễn hoàn toàn cho trường hợp bị chậm lương/ngược đãi)",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art35:Cl2",
            }
        ],
        "gold_answer_summary": "Hai thay đổi mang tính bước ngoặt từ 01/01/2021: (1) Bãi bỏ yêu cầu lý do: năm 2020 (Điều 37.1 BLLĐ 2012), NLĐ ký HĐ xác định thời hạn bắt buộc có 1 trong 7 lý do luật định mới được đơn phương chấm dứt; năm 2026 (Điều 35.1 BLLĐ 2019), NLĐ không cần lý do, chỉ cần báo trước (30 ngày cho HĐ 12–36 tháng; 3 ngày làm việc cho HĐ <12 tháng); (2) Bổ sung quyền nghỉ ngay không báo trước: năm 2020 bị chậm lương/ngược đãi vẫn phải báo trước 3 ngày làm việc (Điều 37.2.a BLLĐ 2012), còn năm 2026 được nghỉ ngay không cần báo trước (Điều 35.2 BLLĐ 2019).",
        "verification_notes": "So sánh kinh điển Điều 37 BLLĐ 2012 vs Điều 35 BLLĐ 2019.",
    },
    {
        "id": "BENCH_195",
        "category": "Q6_compare",
        "actor_role": "employer",
        "query": "So sánh các căn cứ cho phép người sử dụng lao động đơn phương chấm dứt hợp đồng lao động giữa năm 2020 (Điều 38 BLLĐ 2012) và năm 2026 (Điều 36 BLLĐ 2019): BLLĐ 2019 đã bổ sung thêm những căn cứ mới quan trọng nào?",
        "event_date": "2026-05-01",
        "comparison_date": "2020-05-01",
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "10-2012-QH13:v2013:Art38:Cl1",
            "45-2019-QH14:v2021:Art36:Cl1",
            "45-2019-QH14:v2021:Art36:Cl3",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ER_LEGAL_GROUND",
                "description": "BLLĐ 2012 Điều 38.1 chỉ có 4 căn cứ (a-d); BLLĐ 2019 Điều 36.1 bổ sung thêm 3 căn cứ mới: (đ) NLĐ đủ tuổi nghỉ hưu Điều 169; (e) NLĐ tự ý bỏ việc >= 05 ngày làm việc liên tục không lý do chính đáng (miễn báo trước tại Điều 36.3); (g) NLĐ cung cấp thông tin không trung thực ảnh hưởng tuyển dụng",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art36:Cl1",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_EMPLOYER_NO_NOTICE_NEEDED",
                "description": "BLLĐ 2019 bổ sung khoản 3 Điều 36 miễn báo trước cho NSDLĐ ở điểm d và điểm e (BLLĐ 2012 không có khoản miễn báo trước này)",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art36:Cl3",
            }
        ],
        "gold_answer_summary": "So với 4 căn cứ của Điều 38.1 BLLĐ 2012 (năm 2020), Điều 36.1 BLLĐ 2019 (năm 2026) bổ sung 3 căn cứ mới quan trọng: (1) NLĐ đủ tuổi nghỉ hưu theo Điều 169 (điểm đ); (2) NLĐ tự ý bỏ việc không có lý do chính đáng từ 05 ngày làm việc liên tục trở lên (điểm e); (3) NLĐ cung cấp không trung thực thông tin theo Điều 16.2 ảnh hưởng tuyển dụng (điểm g). Đồng thời BLLĐ 2019 bổ sung khoản 3 Điều 36 miễn báo trước cho NSDLĐ trong trường hợp điểm d và điểm e.",
        "verification_notes": "So sánh 10-2012 Art38:Cl1 vs 45-2019 Art36:Cl1 + Cl3.",
    },
    {
        "id": "BENCH_196",
        "category": "Q6_compare",
        "actor_role": "both",
        "query": "So sánh thời hạn thanh toán các khoản quyền lợi khi chấm dứt hợp đồng lao động trong điều kiện bình thường giữa năm 2020 (BLLĐ 2012) và năm 2026 (BLLĐ 2019)?",
        "event_date": "2026-03-10",
        "comparison_date": "2020-03-10",
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "10-2012-QH13:v2013:Art47:Cl2",
            "45-2019-QH14:v2021:Art48:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_TERMINATION_SETTLEMENT",
                "description": "BLLĐ 2012 (Điều 47.2) quy định 07 ngày làm việc; BLLĐ 2019 (Điều 48.1) nới rộng lên 14 ngày làm việc (cả hai đều giữ trần kéo dài tối đa 30 ngày cho trường hợp đặc biệt, và BLLĐ 2019 liệt kê cụ thể 4 trường hợp đặc biệt)",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art48:Cl1",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Thời hạn thanh toán chuẩn tăng gấp đôi từ 01/01/2021: năm 2020 (khoản 2 Điều 47 BLLĐ 2012) là 07 ngày làm việc; năm 2026 (khoản 1 Điều 48 BLLĐ 2019) là 14 ngày làm việc. Cả hai đều cho phép kéo dài tối đa 30 ngày trong trường hợp đặc biệt, nhưng Điều 48.1 BLLĐ 2019 liệt kê tường minh đúng 4 trường hợp đặc biệt (chấm dứt hoạt động; thay đổi cơ cấu/kinh tế; chia/tách/sáp nhập; thiên tai/dịch bệnh).",
        "verification_notes": "So sánh 10-2012 Art47:Cl2 vs 45-2019 Art48:Cl1.",
    },
    {
        "id": "BENCH_197",
        "category": "Q6_compare",
        "actor_role": "employer",
        "query": "So sánh nghĩa vụ thông báo trước 30 ngày khi cho nhiều người lao động thôi việc do thay đổi cơ cấu, công nghệ hoặc lý do kinh tế giữa năm 2020 (Điều 44 BLLĐ 2012) và năm 2026 (Điều 42 BLLĐ 2019)?",
        "event_date": "2026-06-01",
        "comparison_date": "2020-06-01",
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "10-2012-QH13:v2013:Art44:Cl3",
            "45-2019-QH14:v2021:Art42:Cl6",
        ],
        "required_conditions": [
            {
                "condition_id": "C_RESTRUCTURING_CONSULTATION_AND_NOTICE",
                "description": "Năm 2020 (Điều 44.3 BLLĐ 2012): thông báo trước 30 ngày cho 'cơ quan quản lý nhà nước về lao động cấp tỉnh'. Năm 2026 (Điều 42.6 BLLĐ 2019): thông báo trước 30 ngày cho 'Ủy ban nhân dân cấp tỉnh VÀ cho người lao động'",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art42:Cl6",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Có 2 điểm khác biệt quan trọng về chủ thể nhận thông báo trước 30 ngày: năm 2020 (khoản 3 Điều 44 BLLĐ 2012) chỉ yêu cầu thông báo trước 30 ngày cho 'cơ quan quản lý nhà nước về lao động cấp tỉnh' (Sở LĐTBXH); năm 2026 (khoản 6 Điều 42 BLLĐ 2019) đổi cơ quan nhận thành 'Ủy ban nhân dân cấp tỉnh' ĐỒNG THỜI bổ sung bắt buộc phải thông báo trước 30 ngày 'cho người lao động'.",
        "verification_notes": "So sánh 10-2012 Art44:Cl3 vs 45-2019 Art42:Cl6.",
    },
    {
        "id": "BENCH_198",
        "category": "Q6_compare",
        "actor_role": "employer",
        "query": "So sánh danh mục hành vi bị xử lý kỷ luật sa thải giữa năm 2020 (Điều 126 BLLĐ 2012) và năm 2026 (Điều 125 BLLĐ 2019): BLLĐ 2019 đã bổ sung hành vi mới đáng chú ý nào và điều chỉnh cách tính ngày tự ý bỏ việc ra sao?",
        "event_date": "2026-04-15",
        "comparison_date": "2020-04-15",
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "10-2012-QH13:v2013:Art126:Cl1",
            "10-2012-QH13:v2013:Art126:Cl3",
            "45-2019-QH14:v2021:Art125:Cl2",
            "45-2019-QH14:v2021:Art125:Cl4",
        ],
        "required_conditions": [
            {
                "condition_id": "C_DISMISSAL_GROUND",
                "description": "BLLĐ 2019 (Điều 125.2) bổ sung hành vi 'quấy rối tình dục tại nơi làm việc được quy định trong nội quy lao động'; và đổi khung tính ngày bỏ việc ở Điều 125.4 từ '05 ngày trong 01 tháng hoặc 20 ngày trong 01 năm' (BLLĐ 2012 Điều 126.3) sang '05 ngày cộng dồn trong 30 ngày hoặc 20 ngày cộng dồn trong 365 ngày tính từ ngày đầu tiên tự ý bỏ việc'",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art125:Cl4",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Hai điểm cải tiến rõ rệt của Điều 125 BLLĐ 2019 (năm 2026) so với Điều 126 BLLĐ 2012 (năm 2020): (1) Bổ sung rõ hành vi 'quấy rối tình dục tại nơi làm việc được quy định trong nội quy lao động' vào căn cứ sa thải (khoản 2 Điều 125); (2) Chuẩn hóa cách đếm ngày bỏ việc từ '05 ngày cộng dồn trong 01 tháng / 20 ngày cộng dồn trong 01 năm' (Điều 126.3 BLLĐ 2012) thành '05 ngày cộng dồn trong thời hạn 30 ngày hoặc 20 ngày cộng dồn trong thời hạn 365 ngày tính từ ngày đầu tiên tự ý bỏ việc' (khoản 4 Điều 125).",
        "verification_notes": "So sánh 10-2012 Art126 vs 45-2019 Art125.",
    },
    {
        "id": "BENCH_199",
        "category": "Q6_compare",
        "actor_role": "employee",
        "query": "So sánh đối tượng được bảo vệ khỏi việc NSDLĐ đơn phương chấm dứt hợp đồng lao động liên quan đến thai sản và nuôi con dưới 12 tháng tuổi giữa năm 2020 (Điều 39 BLLĐ 2012) và năm 2026 (Điều 37 BLLĐ 2019)?",
        "event_date": "2026-05-15",
        "comparison_date": "2020-05-15",
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "10-2012-QH13:v2013:Art39:Cl3",
            "10-2012-QH13:v2013:Art39:Cl4",
            "45-2019-QH14:v2021:Art37:Cl3",
        ],
        "required_conditions": [],
        "applicable_exceptions": [
            {
                "exception_id": "E_MATERNITY_AND_CHILD_UNDER_12M",
                "description": "BLLĐ 2012 (Điều 39.3 dẫn chiếu Điều 155.3) bảo vệ nuôi con <12 tháng cho 'lao động nữ'; BLLĐ 2019 (Điều 37.3) mở rộng bảo vệ nuôi con dưới 12 tháng tuổi cho chung 'người lao động' (cả nam và nữ)",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art37:Cl3",
            }
        ],
        "gold_answer_summary": "BLLĐ 2019 mở rộng phạm vi bảo vệ bình đẳng giới so với BLLĐ 2012: năm 2020 (khoản 3, 4 Điều 39 và khoản 3 Điều 155 BLLĐ 2012), quy định cấm đơn phương chấm dứt vì lý do nuôi con dưới 12 tháng tuổi chỉ đặt cho 'lao động nữ'; đến năm 2026 (khoản 3 Điều 37 BLLĐ 2019), luật tách rõ 'lao động nữ mang thai; NGƯỜI LAO ĐỘNG đang nghỉ thai sản hoặc nuôi con dưới 12 tháng tuổi', qua đó bảo vệ cả lao động nam đang nuôi con dưới 12 tháng tuổi.",
        "verification_notes": "So sánh mở rộng bảo vệ lao động nam nuôi con <12 tháng giữa 10-2012 Art39 vs 45-2019 Art37.3.",
    },
    {
        "id": "BENCH_200",
        "category": "Q6_compare",
        "actor_role": "both",
        "query": "So sánh nghĩa vụ bồi thường vi phạm thời hạn báo trước của người sử dụng lao động khi đơn phương chấm dứt hợp đồng lao động trái pháp luật giữa năm 2020 (Điều 42 BLLĐ 2012) và năm 2026 (Điều 41 BLLĐ 2019)?",
        "event_date": "2026-06-10",
        "comparison_date": "2020-06-10",
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "10-2012-QH13:v2013:Art42:Cl5",
            "45-2019-QH14:v2021:Art41:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ILLEGAL_EMPLOYER_OBLIGATIONS",
                "description": "Cả Điều 42.5 BLLĐ 2012 (2020) và đoạn 4 khoản 1 Điều 41 BLLĐ 2019 (2026) đều giữ nguyên nghĩa vụ bồi thường thêm khoản tiền tương ứng với tiền lương theo HĐLĐ trong những ngày không báo trước; BLLĐ 2019 bổ sung rõ nghĩa vụ đóng thêm cả bảo hiểm thất nghiệp (BHTN) trong những ngày không được làm việc",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art41:Cl1",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Về khoản bồi thường vi phạm thời hạn báo trước: cả khoản 5 Điều 42 BLLĐ 2012 (năm 2020) và khoản 1 Điều 41 BLLĐ 2019 (năm 2026) đều giữ nguyên quy định NSDLĐ phải bồi thường thêm một khoản tiền tương ứng với tiền lương trong những ngày không báo trước. Tuy nhiên, BLLĐ 2019 bổ sung quan trọng ở khoản 1 Điều 41 là buộc NSDLĐ phải đóng thêm cả BẢO HIỂM THẤT NGHIỆP (ngoài BHXH, BHYT như BLLĐ 2012) cho những ngày NLĐ không được làm việc.",
        "verification_notes": "So sánh 10-2012 Art42 vs 45-2019 Art41 (giữ nguyên bồi thường báo trước + bổ sung đóng BHTN!).",
    },
]
