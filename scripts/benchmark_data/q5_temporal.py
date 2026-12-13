"""Nhóm Q5_temporal: 30 câu hỏi suy luận theo mốc thời gian trên cả 4 mốc chuyển giao pháp luật."""

from __future__ import annotations

from typing import Any

Q5_TEMPORAL_ITEMS: list[dict[str, Any]] = [
    # --- MỐC 1: 01/01/2026 BẢO HIỂM THẤT NGHIỆP (Luật 38/2013 vs Luật 74/2025) — 8 câu ---
    {
        "id": "BENCH_149",
        "category": "Q5_temporal",
        "actor_role": "employee",
        "query": "Ngày 15/10/2025, anh Hoàng nộp đủ hồ sơ đề nghị hưởng trợ cấp thất nghiệp tại trung tâm dịch vụ việc làm sau khi chấm dứt hợp đồng lao động đúng luật. Tại thời điểm tháng 10/2025 đó, anh Hoàng phải chờ bao nhiêu ngày và bắt đầu hưởng trợ cấp thất nghiệp từ ngày thứ mấy?",
        "event_date": "2025-10-15",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "38-2013-QH13:v2015:Art49:Cl4",
            "38-2013-QH13:v2015:Art50:Cl3",
        ],
        "required_conditions": [
            {
                "condition_id": "C_UNEMPLOYMENT_WAITING_AND_BENEFIT",
                "description": "Tại ngày 15/10/2025 áp dụng Luật Việc làm 38/2013/QH13: chưa tìm được việc làm sau 15 ngày và thời điểm hưởng tính từ ngày thứ 16 kể từ ngày nộp đủ hồ sơ",
                "expected_status": "SATISFIED",
                "supporting_citation": "38-2013-QH13:v2015:Art50:Cl3",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Tại ngày 15/10/2025, văn bản đang có hiệu lực là Luật Việc làm 38/2013/QH13 (chưa áp dụng Luật 74/2025). Theo khoản 4 Điều 49 và khoản 3 Điều 50 Luật 38/2013, anh Hoàng chờ 15 ngày và thời điểm hưởng trợ cấp thất nghiệp được tính từ ngày thứ 16 kể từ ngày nộp đủ hồ sơ.",
        "verification_notes": "Mốc trước 01/01/2026 -> chỉ dùng 38-2013-QH13.",
    },
    {
        "id": "BENCH_150",
        "category": "Q5_temporal",
        "actor_role": "employee",
        "query": "Ngày 12/02/2026, chị Linh nộp đủ hồ sơ hưởng trợ cấp thất nghiệp tại trung tâm dịch vụ việc làm sau khi chấm dứt hợp đồng lao động hợp pháp. Tại thời điểm tháng 02/2026, chị Linh bắt đầu được hưởng trợ cấp thất nghiệp kể từ ngày nào?",
        "event_date": "2026-02-12",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "74-2025-QH15:v2026:Art38:Cl1:Ptd",
            "74-2025-QH15:v2026:Art39:Cl3",
        ],
        "required_conditions": [
            {
                "condition_id": "C_UNEMPLOYMENT_WAITING_AND_BENEFIT",
                "description": "Tại ngày 12/02/2026 áp dụng Luật Việc làm 74/2025/QH15: chưa tìm được việc làm sau 10 ngày làm việc và bắt đầu hưởng từ ngày làm việc thứ 11 kể từ ngày nộp đủ hồ sơ",
                "expected_status": "SATISFIED",
                "supporting_citation": "74-2025-QH15:v2026:Art39:Cl3",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Tại ngày 12/02/2026, Luật Việc làm 74/2025/QH15 đã có hiệu lực (từ 01/01/2026, thay thế Luật 38/2013). Theo điểm d khoản 1 Điều 38 và khoản 3 Điều 39 Luật 74/2025, thời điểm hưởng trợ cấp thất nghiệp của chị Linh là ngày làm việc thứ 11 kể từ ngày nộp đủ hồ sơ.",
        "verification_notes": "Mốc sau 01/01/2026 -> chỉ dùng 74-2025-QH15.",
    },
    {
        "id": "BENCH_151",
        "category": "Q5_temporal",
        "actor_role": "employee",
        "query": "Vào ngày 10/11/2025, bác Hưng chấm dứt hợp đồng lao động đúng luật (đã đóng BHTN 10 năm), lúc đó bác vừa đủ tuổi và đủ năm đóng BHXH nhưng CHƯA làm thủ tục và CHƯA hưởng lương hưu hằng tháng. Theo pháp luật có hiệu lực ngày 10/11/2025, bác Hưng có bị loại trừ khỏi diện hưởng trợ cấp thất nghiệp vì 'hưởng lương hưu' không?",
        "event_date": "2025-11-10",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "LEGAL",
        "gold_citations": [
            "38-2013-QH13:v2015:Art49:Cl1:Ptb",
        ],
        "required_conditions": [
            {
                "condition_id": "C_UNEMPLOYMENT_ELIGIBILITY",
                "description": "Tại ngày 10/11/2025 áp dụng Luật 38/2013/QH13: điểm b khoản 1 Điều 49 chỉ loại trừ người 'Hưởng lương hưu, trợ cấp mất sức lao động hằng tháng' (chưa mở rộng sang 'đủ điều kiện hưởng lương hưu')",
                "expected_status": "SATISFIED",
                "supporting_citation": "38-2013-QH13:v2015:Art49:Cl1:Ptb",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_UNEMPLOYMENT_EXCLUSIONS",
                "description": "Điểm b khoản 1 Điều 49 Luật 38/2013 chỉ loại trừ khi đang hưởng lương hưu hằng tháng -> bác Hưng chưa hưởng lương hưu nên không bị loại trừ tại mốc 11/2025",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "38-2013-QH13:v2015:Art49:Cl1:Ptb",
            }
        ],
        "gold_answer_summary": "Không bị loại trừ tại thời điểm 10/11/2025. Ngày 10/11/2025 vẫn áp dụng Luật Việc làm 38/2013/QH13; điểm b khoản 1 Điều 49 chỉ loại trừ trường hợp 'hưởng lương hưu, trợ cấp mất sức lao động hằng tháng' (quy định loại trừ ngay khi 'đủ điều kiện hưởng lương hưu' của Luật 74/2025 chỉ có hiệu lực từ 01/01/2026).",
        "verification_notes": "Bẫy mốc thời gian cực sắc bén giữa Luật 38/2013 (11/2025) vs Luật 74/2025 (01/2026).",
    },
    {
        "id": "BENCH_152",
        "category": "Q5_temporal",
        "actor_role": "employee",
        "query": "Ngày 20/01/2026, bác Tân chấm dứt hợp đồng lao động đúng luật sau 20 năm đóng BHTN. Bác đã đủ tuổi và đủ số năm đóng BHXH để hưởng lương hưu nhưng cố tình chưa nộp hồ sơ hưu trí để xin hưởng trợ cấp thất nghiệp trước. Tại thời điểm tháng 01/2026, hồ sơ xin trợ cấp thất nghiệp của bác Tân có hợp lệ không?",
        "event_date": "2026-01-20",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "74-2025-QH15:v2026:Art38:Cl1:Pta",
        ],
        "required_conditions": [
            {
                "condition_id": "C_UNEMPLOYMENT_ELIGIBILITY",
                "description": "Từ 01/01/2026 áp dụng Luật Việc làm 74/2025/QH15: điểm a khoản 1 Điều 38 loại trừ rõ 'người lao động nghỉ việc khi đủ điều kiện hưởng lương hưu'",
                "expected_status": "VIOLATED",
                "supporting_citation": "74-2025-QH15:v2026:Art38:Cl1:Pta",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_UNEMPLOYMENT_EXCLUSIONS",
                "description": "Ngoại lệ loại trừ khi đủ điều kiện hưởng lương hưu tại Điều 38.1.a Luật 74/2025 bị kích hoạt",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "74-2025-QH15:v2026:Art38:Cl1:Pta",
            }
        ],
        "gold_answer_summary": "Không hợp lệ (không được hưởng). Từ ngày 01/01/2026, Luật Việc làm 74/2025/QH15 có hiệu lực; theo điểm a khoản 1 Điều 38, người lao động nghỉ việc khi đã 'đủ điều kiện hưởng lương hưu' bị loại trừ khỏi diện hưởng trợ cấp thất nghiệp dù chưa làm thủ tục nhận lương hưu.",
        "verification_notes": "Cặp đối xứng trực tiếp với BENCH_151 ở 2 bên mốc 01/01/2026.",
    },
    {
        "id": "BENCH_153",
        "category": "Q5_temporal",
        "actor_role": "employee",
        "query": "Ngày 22/12/2025 (trước khi Luật Việc làm mới có hiệu lực), anh Tùng đã nộp đủ hồ sơ đề nghị hưởng trợ cấp thất nghiệp nhưng đến tháng 01/2026 trung tâm dịch vụ việc làm mới giải quyết chi trả. Theo quy định chuyển tiếp của Luật Việc làm 2025, hồ sơ nộp ngày 22/12/2025 của anh Tùng sẽ được giải quyết theo Luật 38/2013 hay Luật 74/2025?",
        "event_date": "2026-01-05",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "74-2025-QH15:v2026:Art55:Cl4",
        ],
        "required_conditions": [
            {
                "condition_id": "C_TRANSITIONAL_UNEMPLOYMENT",
                "description": "Khoản 4 Điều 55 Luật Việc làm 74/2025 quy định chuyển tiếp: người lao động đã nộp hồ sơ đề nghị hưởng chế độ BHTN trước ngày 01/01/2026 thì tiếp tục giải quyết theo quy định của Luật Việc làm 38/2013/QH13",
                "expected_status": "SATISFIED",
                "supporting_citation": "74-2025-QH15:v2026:Art55:Cl4",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Được giải quyết theo Luật Việc làm 38/2013/QH13. Theo quy định chuyển tiếp tại khoản 4 Điều 55 Luật Việc làm 74/2025/QH15, người lao động đã nộp hồ sơ đề nghị hưởng chế độ bảo hiểm thất nghiệp trước ngày 01/01/2026 thì tiếp tục thực hiện theo quy định của Luật Việc làm số 38/2013/QH13.",
        "verification_notes": "Kiểm tra điều khoản chuyển tiếp cực quan trọng tại 74-2025-QH15:v2026:Art55:Cl4!",
    },
    {
        "id": "BENCH_154",
        "category": "Q5_temporal",
        "actor_role": "employee",
        "query": "Chị Mai là viên chức thuộc đơn vị sự nghiệp công lập hưởng lương theo chế độ tiền lương do Nhà nước quy định, chấm dứt hợp đồng làm việc đúng luật vào tháng 09/2025. Tại thời điểm tháng 09/2025 đó, mức trần tối đa trợ cấp thất nghiệp hằng tháng của chị Mai bị khống chế theo mức lương cơ sở hay mức lương tối thiểu vùng?",
        "event_date": "2025-09-18",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "38-2013-QH13:v2015:Art50:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_UNEMPLOYMENT_WAITING_AND_BENEFIT",
                "description": "Tại tháng 09/2025 (Luật 38/2013 Điều 50.1), người hưởng chế độ tiền lương do Nhà nước quy định chịu trần tối đa không quá 05 lần MỨC LƯƠNG CƠ SỞ",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "38-2013-QH13:v2015:Art50:Cl1",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Tại tháng 09/2025 áp dụng khoản 1 Điều 50 Luật Việc làm 38/2013/QH13: đối với người lao động thuộc đối tượng thực hiện chế độ tiền lương do Nhà nước quy định, mức hưởng trợ cấp thất nghiệp hằng tháng tối đa không quá 05 lần MỨC LƯƠNG CƠ SỞ (chưa thống nhất về 05 lần mức lương tối thiểu vùng như Luật 74/2025 từ 01/01/2026).",
        "verification_notes": "Kiểm tra sự thay đổi trần mức hưởng khu vực công tại 38-2013 Art50:Cl1 vs 74-2025 Art39:Cl1.",
    },
    {
        "id": "BENCH_155",
        "category": "Q5_temporal",
        "actor_role": "employee",
        "query": "Anh Quang là viên chức hưởng chế độ tiền lương do Nhà nước quy định, chấm dứt hợp đồng làm việc đúng luật vào tháng 03/2026 và nộp hồ sơ hưởng trợ cấp thất nghiệp. Tại thời điểm tháng 03/2026, mức hưởng trợ cấp thất nghiệp hằng tháng tối đa của anh Quang bị khống chế theo trần nào?",
        "event_date": "2026-03-18",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "74-2025-QH15:v2026:Art39:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_UNEMPLOYMENT_WAITING_AND_BENEFIT",
                "description": "Từ 01/01/2026 (Luật 74/2025 Điều 39.1), trần trợ cấp thất nghiệp thống nhất cho mọi đối tượng là tối đa 05 lần mức lương tối thiểu tháng theo vùng do Chính phủ công bố",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "74-2025-QH15:v2026:Art39:Cl1",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Tại tháng 03/2026 áp dụng khoản 1 Điều 39 Luật Việc làm 74/2025/QH15: mức hưởng tối đa hằng tháng được thống nhất áp dụng chung là không quá 05 lần mức lương tối thiểu tháng theo vùng do Chính phủ công bố tại tháng cuối cùng đóng BHTN (không còn phân biệt 05 lần mức lương cơ sở như Luật 38/2013).",
        "verification_notes": "Đối xứng với BENCH_154 sau mốc 01/01/2026.",
    },
    {
        "id": "BENCH_156",
        "category": "Q5_temporal",
        "actor_role": "employee",
        "query": "Ngày 05/12/2025, anh Sơn ký hợp đồng lao động theo mùa vụ thời hạn 05 tháng và chấm dứt đúng luật. Tại thời điểm tháng 12/2025 đó, Luật Việc làm nào đang có hiệu lực điều chỉnh điều kiện tham gia và hưởng bảo hiểm thất nghiệp cho hợp đồng này?",
        "event_date": "2025-12-05",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "38-2013-QH13:v2015:Art43:Cl1",
            "38-2013-QH13:v2015:Art49:Cl2",
        ],
        "required_conditions": [
            {
                "condition_id": "C_UNEMPLOYMENT_CONTRIBUTION_AND_FILING",
                "description": "Tại ngày 05/12/2025 vẫn áp dụng Luật Việc làm 38/2013/QH13 (Điều 43.1.c: HĐ mùa vụ/công việc từ đủ 03 tháng đến dưới 12 tháng thuộc diện BHTN, và Điều 49.2: đóng đủ 12 tháng trong 36 tháng)",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "38-2013-QH13:v2015:Art49:Cl2",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Tại ngày 05/12/2025, văn bản có hiệu lực là Luật Việc làm 38/2013/QH13 (hiệu lực đến hết 31/12/2025). Theo điểm c khoản 1 Điều 43 và khoản 2 Điều 49 Luật 38/2013, hợp đồng mùa vụ/công việc từ đủ 03 tháng đến dưới 12 tháng thuộc diện tham gia BHTN và cần đóng đủ 12 tháng trong 36 tháng trước khi chấm dứt.",
        "verification_notes": "Mốc sát biên 05/12/2025 (26 ngày trước khi Luật 38/2013 hết hiệu lực).",
    },
    # --- MỐC 2: 01/01/2026 HỢP ĐỒNG LAO ĐỘNG ĐIỆN TỬ (Nghị định 337/2025/NĐ-CP) — 7 câu ---
    {
        "id": "BENCH_157",
        "category": "Q5_temporal",
        "actor_role": "employer",
        "query": "Ngày 15/11/2025, một doanh nghiệp muốn giao kết và chấm dứt hợp đồng lao động điện tử với nhân viên. Tại thời điểm tháng 11/2025 đó, doanh nghiệp đã bị bắt buộc áp dụng Nghị định 337/2025/NĐ-CP về việc gắn mã định danh ID trên Nền tảng hợp đồng lao động điện tử chưa?",
        "event_date": "2025-11-15",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art14:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ECONTRACT_VALID_EXECUTION",
                "description": "Tại ngày 15/11/2025, Nghị định 337/2025/NĐ-CP chưa được ban hành và chưa có hiệu lực (chỉ có hiệu lực từ 01/01/2026); việc giao kết HĐLĐ điện tử lúc đó chỉ điều chỉnh theo khoản 1 Điều 14 BLLĐ 2019 và Luật Giao dịch điện tử",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art14:Cl1",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Chưa áp dụng. Tại ngày 15/11/2025, Nghị định 337/2025/NĐ-CP chưa có hiệu lực (ban hành 24/12/2025, hiệu lực từ 01/01/2026). Do đó tại tháng 11/2025, HĐLĐ điện tử chỉ áp dụng nguyên tắc tại khoản 1 Điều 14 BLLĐ 2019 và pháp luật giao dịch điện tử, chưa có nghĩa vụ gắn mã định danh ID trên Nền tảng HĐLĐ điện tử.",
        "verification_notes": "Kiểm tra KHÔNG được trích dẫn anachronistic `337-2025-ND-CP` tại `event_date = 2025-11-15`!",
    },
    {
        "id": "BENCH_158",
        "category": "Q5_temporal",
        "actor_role": "employer",
        "query": "Một doanh nghiệp đã ký hợp đồng lao động điện tử thời hạn 24 tháng với nhân viên từ tháng 06/2025 (trước ngày Nghị định 337/2025/NĐ-CP có hiệu lực). Đến tháng 03/2026 hợp đồng này vẫn đang còn hiệu lực. Doanh nghiệp có bắt buộc phải hủy hợp đồng cũ để ký lại theo chuẩn eContract gắn ID của Nghị định 337/2025/NĐ-CP không?",
        "event_date": "2026-03-10",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "LEGAL",
        "gold_citations": [
            "337-2025-ND-CP:v2026:Art29:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ECONTRACT_TRANSITIONAL",
                "description": "Khoản 1 Điều 29 NĐ 337/2025 quy định chuyển tiếp: HĐLĐ điện tử đã giao kết trước ngày 01/01/2026 còn hiệu lực được tiếp tục thực hiện đến hết thời hạn theo pháp luật lao động và giao dịch điện tử và có giá trị tương đương",
                "expected_status": "SATISFIED",
                "supporting_citation": "337-2025-ND-CP:v2026:Art29:Cl1",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Không bắt buộc hủy hay ký lại. Theo quy định chuyển tiếp tại khoản 1 Điều 29 Nghị định 337/2025/NĐ-CP, HĐLĐ điện tử đã giao kết trước ngày 01/01/2026 và còn hiệu lực được tiếp tục thực hiện đến hết thời hạn theo pháp luật lao động và pháp luật giao dịch điện tử, đồng thời có giá trị tương đương HĐLĐ điện tử đáp ứng điều kiện của Nghị định 337/2025.",
        "verification_notes": "Kiểm tra điều khoản chuyển tiếp 337-2025-ND-CP:v2026:Art29:Cl1.",
    },
    {
        "id": "BENCH_159",
        "category": "Q5_temporal",
        "actor_role": "both",
        "query": "Vào tháng 12/2025, công ty và nhân viên đã bắt đầu xác lập dự thảo hợp đồng lao động điện tử nhưng đến ngày 05/01/2026 mới ký hoàn tất. Theo quy định chuyển tiếp tại Nghị định 337/2025/NĐ-CP, hợp đồng đang xác lập dở dang qua mốc 01/01/2026 này được xử lý thế nào?",
        "event_date": "2026-01-05",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "337-2025-ND-CP:v2026:Art29:Cl2",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ECONTRACT_TRANSITIONAL",
                "description": "Khoản 2 Điều 29 NĐ 337/2025: HĐLĐ điện tử xác lập trước 01/01/2026 nhưng chưa thực hiện xong thì tiếp tục thực hiện theo pháp luật lao động và giao dịch điện tử, trừ khi các bên thỏa thuận áp dụng NĐ 337/2025",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "337-2025-ND-CP:v2026:Art29:Cl2",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Theo khoản 2 Điều 29 Nghị định 337/2025/NĐ-CP, HĐLĐ điện tử được xác lập trước ngày 01/01/2026 và đến ngày Nghị định có hiệu lực chưa thực hiện xong thì tiếp tục thực hiện theo pháp luật lao động và pháp luật giao dịch điện tử, trừ trường hợp các bên thỏa thuận áp dụng quy định của Nghị định 337/2025/NĐ-CP.",
        "verification_notes": "Kiểm tra quy định chuyển tiếp cho hợp đồng dở dang tại 337-2025-ND-CP:v2026:Art29:Cl2.",
    },
    {
        "id": "BENCH_160",
        "category": "Q5_temporal",
        "actor_role": "employer",
        "query": "Ngày 20/08/2026, công ty ký phụ lục sửa đổi và thông báo chấm dứt một hợp đồng lao động điện tử mới giao kết trong năm 2026. Văn bản quy phạm pháp luật cụ thể nào điều chỉnh trình tự kỹ thuật và yêu cầu gắn ID của thông báo chấm dứt này?",
        "event_date": "2026-08-20",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "337-2025-ND-CP:v2026:Art09:Cl1",
            "337-2025-ND-CP:v2026:Art09:Cl3",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ECONTRACT_ID_BINDING",
                "description": "Tại ngày 20/08/2026 áp dụng Nghị định 337/2025/NĐ-CP (Điều 9.1 & 9.3): thực hiện ký số, dấu thời gian, chứng thực eContract như giao kết và bắt buộc gắn cùng ID hợp đồng gốc",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "337-2025-ND-CP:v2026:Art09:Cl3",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Tại tháng 08/2026, văn bản điều chỉnh trực tiếp là Nghị định 337/2025/NĐ-CP (hiệu lực từ 01/01/2026, nền tảng vận hành chậm nhất từ 01/07/2026). Theo khoản 1 và khoản 3 Điều 9, phụ lục sửa đổi và thông báo chấm dứt thực hiện theo quy trình tại Điều 5, 6, 7 (trừ khi có thỏa thuận khác) và bắt buộc gắn cùng mã định danh ID của HĐLĐ gốc.",
        "verification_notes": "Mốc sau 01/07/2026 vận hành nền tảng NĐ 337/2025.",
    },
    {
        "id": "BENCH_161",
        "category": "Q5_temporal",
        "actor_role": "employer",
        "query": "Tháng 09/2026, công ty muốn số hóa một hợp đồng lao động bản giấy sang hợp đồng lao động điện tử để sau đó làm thủ tục tạm hoãn hoặc chấm dứt trực tuyến. Ai là người phải ký số xác nhận tính chính xác của bản chuyển đổi và bản chuyển đổi có phải gắn ID không?",
        "event_date": "2026-09-10",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "337-2025-ND-CP:v2026:Art08:Cl1:Pta",
            "337-2025-ND-CP:v2026:Art08:Cl1:Ptb",
            "337-2025-ND-CP:v2026:Art09:Cl2",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ECONTRACT_TERMINATION_PROCEDURE",
                "description": "Chủ thể giao kết HĐ giấy phải được xác thực định danh điện tử; người có thẩm quyền của NSDLĐ phải ký số xác nhận tính chính xác, đầy đủ so với bản gốc; và HĐLĐ điện tử sau chuyển đổi phải được gắn ID",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "337-2025-ND-CP:v2026:Art08:Cl1:Ptb",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Theo khoản 1 Điều 8 và khoản 2 Điều 9 Nghị định 337/2025/NĐ-CP: (1) Chủ thể giao kết HĐLĐ bản giấy phải được xác thực theo pháp luật định danh và xác thực điện tử; (2) Người có thẩm quyền của NGƯỜI SỬ DỤNG LAO ĐỘNG phải ký số vào bản HĐLĐ điện tử được chuyển đổi để xác nhận tính chính xác, đầy đủ so với bản gốc; (3) HĐLĐ điện tử sau chuyển đổi BẮT BUỘC phải được gắn ID.",
        "verification_notes": "Đối chiếu 337-2025-ND-CP:v2026:Art08:Cl1:Pta, Ptb và Art09:Cl2.",
    },
    {
        "id": "BENCH_162",
        "category": "Q5_temporal",
        "actor_role": "both",
        "query": "Ngày 10/10/2026, công ty sử dụng một ứng dụng ký điện tử thông thường không có Giấy phép kinh doanh dịch vụ tin cậy chứng thực thông điệp dữ liệu để giao kết và chấm dứt hợp đồng lao động điện tử. Đơn vị cung cấp phần mềm này có đủ tư cách Nhà cung cấp eContract theo quy định đang có hiệu lực không?",
        "event_date": "2026-10-10",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "337-2025-ND-CP:v2026:Art06:Cl3:Ptc",
            "337-2025-ND-CP:v2026:Art05:Cl2",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ECONTRACT_VALID_EXECUTION",
                "description": "Nhà cung cấp eContract bắt buộc phải có Giấy phép kinh doanh dịch vụ tin cậy với loại dịch vụ chứng thực thông điệp dữ liệu theo pháp luật giao dịch điện tử (Điều 6.3.c NĐ 337/2025)",
                "expected_status": "VIOLATED",
                "supporting_citation": "337-2025-ND-CP:v2026:Art06:Cl3:Ptc",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Không đủ điều kiện. Theo khoản 2 Điều 5 và điểm c khoản 3 Điều 6 Nghị định 337/2025/NĐ-CP, Nhà cung cấp eContract bắt buộc phải có Giấy phép kinh doanh dịch vụ tin cậy với loại hình dịch vụ được phép kinh doanh là cung cấp dịch vụ chứng thực thông điệp dữ liệu theo pháp luật giao dịch điện tử.",
        "verification_notes": "Kiểm tra điều kiện Nhà cung cấp eContract tại 337-2025-ND-CP:v2026:Art06:Cl3:Ptc.",
    },
    {
        "id": "BENCH_163",
        "category": "Q5_temporal",
        "actor_role": "employer",
        "query": "Ngày 25/02/2026, doanh nghiệp muốn thuê một chuyên gia nước ngoài thuộc diện nhân lực công nghiệp công nghệ số chất lượng cao làm việc dài hạn tại Việt Nam. Doanh nghiệp có bắt buộc phải xin giấy phép lao động cho chuyên gia này trước khi ký hợp đồng lao động không?",
        "event_date": "2026-02-25",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "LEGAL",
        "gold_citations": [
            "45-2019-QH14:v2026-01:Art154:Cl8a",
        ],
        "required_conditions": [
            {
                "condition_id": "C_FOREIGN_WORK_PERMIT_EXEMPTION",
                "description": "Từ 01/01/2026, khoản 8a Điều 154 BLLĐ (bổ sung bởi Luật 71/2025/QH15) miễn giấy phép lao động cho nhân lực công nghiệp công nghệ số chất lượng cao",
                "expected_status": "SATISFIED",
                "supporting_citation": "45-2019-QH14:v2026-01:Art154:Cl8a",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Không bắt buộc xin giấy phép lao động. Kể từ ngày 01/01/2026, khoản 8a Điều 154 Bộ luật Lao động (được bổ sung bởi khoản 4 Điều 49 Luật Công nghiệp công nghệ số 71/2025/QH15, hợp nhất tại 18/VBHN-VPQH) quy định nhân lực công nghiệp công nghệ số chất lượng cao thuộc diện không phải cấp giấy phép lao động.",
        "verification_notes": "Kiểm tra trực tiếp phiên bản sửa đổi `45-2019-QH14:v2026-01:Art154:Cl8a` có hiệu lực từ 01/01/2026!",
    },
    # --- MỐC 3: 01/07/2026 ĐIỀU 139 NGHỈ THAI SẢN (Luật Dân số 113/2025/QH15) — 8 câu ---
    {
        "id": "BENCH_164",
        "category": "Q5_temporal",
        "actor_role": "employee",
        "query": "Chị Lan dự sinh con thứ hai vào ngày 10/06/2026 (sinh một con bình thường). Tại thời điểm ngày 10/06/2026, theo Điều 139 Bộ luật Lao động đang có hiệu lực, chị Lan được nghỉ thai sản trước và sau khi sinh là bao nhiêu tháng?",
        "event_date": "2026-06-10",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art139:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_MATERNITY_LEAVE_DURATION",
                "description": "Tại ngày 10/06/2026 (trước mốc 01/07/2026), bản đang có hiệu lực là Điều 139.1 bản v2021: nghỉ thai sản là 06 tháng (chưa áp dụng mức 07 tháng cho con thứ hai)",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art139:Cl1",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "06 tháng. Tại ngày 10/06/2026, quy định sửa đổi của Luật Dân số 113/2025/QH15 (tăng lên 07 tháng khi sinh con thứ hai) CHƯA có hiệu lực (chỉ có hiệu lực từ 01/07/2026). Do đó tại thời điểm 10/06/2026 vẫn áp dụng khoản 1 Điều 139 BLLĐ 2019 bản gốc: lao động nữ được nghỉ thai sản trước và sau khi sinh con là 06 tháng (nghỉ trước sinh không quá 02 tháng).",
        "verification_notes": "Mốc trước 01/07/2026 -> phải trả bản `v2021:Art139:Cl1` (06 tháng), KHÔNG trả bản `v2026-07`!",
    },
    {
        "id": "BENCH_165",
        "category": "Q5_temporal",
        "actor_role": "employee",
        "query": "Chị Mai sinh con thứ hai vào ngày 18/07/2026 (sinh một con). Theo Bộ luật Lao động có hiệu lực tại ngày 18/07/2026, chị Mai được nghỉ thai sản trước và sau khi sinh bao nhiêu tháng, và thời gian nghỉ trước khi sinh tối đa bao lâu?",
        "event_date": "2026-07-18",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2026-07:Art139:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_MATERNITY_LEAVE_DURATION",
                "description": "Từ 01/07/2026 (khoản 1 Điều 139 sửa đổi bởi Luật Dân số 113/2025/QH15): trường hợp sinh con thứ hai được nghỉ thai sản trước và sau khi sinh con là 07 tháng; thời gian nghỉ trước khi sinh không quá 02 tháng",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2026-07:Art139:Cl1",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "07 tháng (và thời gian nghỉ trước khi sinh không quá 02 tháng). Từ ngày 01/07/2026, khoản 1 Điều 139 BLLĐ (sửa đổi theo khoản 1 Điều 29 Luật Dân số 113/2025/QH15, hợp nhất tại 18/VBHN-VPQH) quy định trường hợp sinh con thứ hai, lao động nữ được nghỉ thai sản trước và sau khi sinh con là 07 tháng.",
        "verification_notes": "Mốc sau 01/07/2026 -> phải trả bản `v2026-07:Art139:Cl1` (07 tháng)!",
    },
    {
        "id": "BENCH_166",
        "category": "Q5_temporal",
        "actor_role": "employee",
        "query": "Chị Thảo sinh con đầu lòng (con thứ nhất, sinh đơn) vào ngày 20/08/2026. Chị Thảo nghe nói luật mới từ tháng 07/2026 tăng thời gian nghỉ thai sản lên 07 tháng nên xin nghỉ thai sản 07 tháng. Yêu cầu nghỉ thai sản 07 tháng của chị Thảo có đúng quy định mới không?",
        "event_date": "2026-08-20",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2026-07:Art139:Cl1",
            "45-2019-QH14:v2026-07:Art139:Cl3",
        ],
        "required_conditions": [
            {
                "condition_id": "C_MATERNITY_LEAVE_DURATION",
                "description": "Khoản 1 Điều 139 sửa đổi (hiệu lực 01/07/2026) chỉ áp dụng mức 07 tháng cho trường hợp SINH CON THỨ HAI; sinh con thứ nhất (sinh đơn) vẫn là 06 tháng (muốn nghỉ thêm phải thỏa thuận nghỉ không lương theo khoản 3)",
                "expected_status": "VIOLATED",
                "supporting_citation": "45-2019-QH14:v2026-07:Art139:Cl1",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Không đúng. Khoản 1 Điều 139 BLLĐ sửa đổi (hiệu lực từ 01/07/2026 theo Luật Dân số 113/2025/QH15) giữ nguyên mức 06 tháng đối với trường hợp sinh con đầu lòng (sinh đơn) và chỉ quy định 07 tháng đối với 'trường hợp sinh con thứ hai'. Nếu muốn nghỉ thêm tháng thứ 7, chị Thảo phải thỏa thuận nghỉ không hưởng lương với công ty theo khoản 3 Điều 139.",
        "verification_notes": "Bẫy đọc kỹ Điều 139.1 bản v2026-07: chỉ con thứ hai mới 07 tháng, con thứ nhất vẫn 06 tháng!",
    },
    {
        "id": "BENCH_167",
        "category": "Q5_temporal",
        "actor_role": "employee",
        "query": "Ngày 25/08/2026, chị Hằng sinh đôi lần đầu (02 con trong cùng một lần sinh). Theo khoản 1 Điều 139 Bộ luật Lao động đang có hiệu lực tại tháng 08/2026, tổng thời gian nghỉ thai sản của chị Hằng là bao nhiêu tháng?",
        "event_date": "2026-08-25",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2026-07:Art139:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_MATERNITY_LEAVE_DURATION",
                "description": "Mức cơ bản 06 tháng cộng thêm 01 tháng cho con thứ hai trong ca sinh đôi theo đoạn 2 khoản 1 Điều 139 -> tổng cộng 07 tháng",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2026-07:Art139:Cl1",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "07 tháng. Theo khoản 1 Điều 139 BLLĐ (bản hiệu lực từ 01/07/2026), mức nghỉ cơ bản là 06 tháng và trường hợp sinh đôi trở lên thì tính từ con thứ hai trở đi, cứ mỗi con người mẹ được nghỉ thêm 01 tháng → sinh đôi được nghỉ 06 + 01 = 07 tháng.",
        "verification_notes": "Đối chiếu đoạn 2 khoản 1 Điều 139 phiên bản v2026-07.",
    },
    {
        "id": "BENCH_168",
        "category": "Q5_temporal",
        "actor_role": "employer",
        "query": "Tháng 09/2026, chị Nga sinh con thứ hai (được nghỉ thai sản 07 tháng theo quy định mới từ 01/07/2026). Sau khi đã nghỉ đủ 04 tháng, chị Nga có nguyện vọng đi làm lại sớm, đã báo trước, được công ty đồng ý và có giấy xác nhận của bệnh viện rằng đi làm sớm không hại sức khỏe. Công ty đồng ý cho chị đi làm sớm ở tháng thứ 5 (khi chưa hết 07 tháng) có hợp pháp không và chế độ tiền lương, thai sản ra sao?",
        "event_date": "2026-09-15",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "LEGAL",
        "gold_citations": [
            "45-2019-QH14:v2026-07:Art139:Cl1",
            "45-2019-QH14:v2026-07:Art139:Cl4",
        ],
        "required_conditions": [
            {
                "condition_id": "C_MATERNITY_EARLY_RETURN",
                "description": "Đáp ứng đủ 4 điều kiện tại khoản 4 Điều 139: đã nghỉ ít nhất 04 tháng, báo trước, được NSDLĐ đồng ý và có xác nhận y tế có thẩm quyền -> hợp pháp và vẫn hưởng song song lương + trợ cấp thai sản",
                "expected_status": "SATISFIED",
                "supporting_citation": "45-2019-QH14:v2026-07:Art139:Cl4",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Hoàn toàn hợp pháp. Khoản 4 Điều 139 BLLĐ (hợp nhất bản hiệu lực 01/07/2026) cho phép lao động nữ trở lại làm việc trước khi hết thời gian nghỉ thai sản (7 tháng) nếu đã nghỉ ít nhất 04 tháng, báo trước, được NSDLĐ đồng ý và có xác nhận của cơ sở khám chữa bệnh có thẩm quyền. Khi đi làm sớm, ngoài tiền lương do công ty trả, chị Nga vẫn tiếp tục được hưởng trợ cấp thai sản theo pháp luật BHXH.",
        "verification_notes": "Kiểm tra khoản 4 Điều 139 bản v2026-07 (vẫn giữ mốc tối thiểu 04 tháng!).",
    },
    {
        "id": "BENCH_169",
        "category": "Q5_temporal",
        "actor_role": "employer",
        "query": "Ngày 28/06/2026 (trước mốc 01/07/2026), phòng nhân sự cần cập nhật quy chế nội bộ về thời gian nghỉ thai sản cho nhân viên nữ sinh con thứ hai ngay trong tháng 06/2026. Tại ngày 28/06/2026, phiên bản Điều 139 nào của Bộ luật Lao động đang có hiệu lực áp dụng?",
        "event_date": "2026-06-28",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art139:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_MATERNITY_LEAVE_DURATION",
                "description": "Ngày 28/06/2026 vẫn thuộc khoảng hiệu lực [2021-01-01 .. 2026-06-30] của Điều 139 bản gốc 45/2019/QH14 (06 tháng); bản sửa đổi Luật Dân số 113/2025 chỉ có hiệu lực từ 01/07/2026",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art139:Cl1",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Tại ngày 28/06/2026, phiên bản đang có hiệu lực vẫn là Điều 139 Bộ luật Lao động 45/2019/QH14 bản gốc (hiệu lực đến hết 30/06/2026, quy định nghỉ thai sản 06 tháng). Nội dung sửa đổi tăng lên 07 tháng cho con thứ hai theo Luật Dân số 113/2025/QH15 chỉ bắt đầu có hiệu lực kể từ ngày 01/07/2026.",
        "verification_notes": "Kiểm tra mốc sát biên 28/06/2026 (2 ngày trước khi v2021:Art139 hết hiệu lực!).",
    },
    {
        "id": "BENCH_170",
        "category": "Q5_temporal",
        "actor_role": "employer",
        "query": "Chị Vy sinh con thứ hai vào ngày 02/07/2026 và nghỉ thai sản 07 tháng. Đến đầu tháng 02/2027 (khi hết 07 tháng nghỉ thai sản) chị quay lại làm việc nhưng vị trí trưởng nhóm cũ của chị đã bị giao cho người khác và công ty định điều chị sang vị trí thấp hơn giảm 30% lương. Công ty làm vậy có đúng luật không?",
        "event_date": "2026-07-02",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2026-07:Art139:Cl1",
            "45-2019-QH14:v2021:Art140",
        ],
        "required_conditions": [
            {
                "condition_id": "C_MATERNITY_JOB_GUARANTEE",
                "description": "Chị Vy sinh con thứ hai ngày 02/07/2026 được nghỉ hợp pháp 07 tháng (Điều 139.1 v2026-07); khi trở lại làm việc được bảo đảm việc làm cũ không giảm lương, nếu không còn việc cũ phải bố trí việc khác có mức lương KHÔNG thấp hơn trước khi nghỉ (Điều 140)",
                "expected_status": "VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art140",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Trái pháp luật. Sinh con thứ hai ngày 02/07/2026 thuộc diện nghỉ thai sản 07 tháng theo Điều 139.1 sửa đổi (hiệu lực 01/07/2026). Theo Điều 140 BLLĐ 2019, khi trở lại làm việc sau kỳ nghỉ thai sản, chị Vy được bảo đảm việc làm cũ không bị cắt giảm lương; nếu không còn việc làm cũ thì công ty phải bố trí công việc khác với mức lương KHÔNG thấp hơn mức lương trước khi nghỉ thai sản.",
        "verification_notes": "Mốc sát biên 02/07/2026 kết hợp Điều 139.1 v2026-07 + Điều 140.",
    },
    {
        "id": "BENCH_171",
        "category": "Q5_temporal",
        "actor_role": "employer",
        "query": "Tháng 03/2026, công ty tuyển người vào học nghề tại nơi làm việc để làm việc cho công ty. Theo Bộ luật Lao động phiên bản sửa đổi có hiệu lực từ ngày 01/01/2026 (Luật Giáo dục nghề nghiệp 124/2025/QH15), khoản 3 Điều 61 quy định nghĩa vụ của người sử dụng lao động khi tuyển người vào học nghề, tập nghề như thế nào?",
        "event_date": "2026-03-12",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2026-01:Art61:Cl3",
        ],
        "required_conditions": [
            {
                "condition_id": "C_VOCATIONAL_TRAINING_NO_TUITION",
                "description": "Từ 01/01/2026, khoản 3 Điều 61 sửa đổi (Luật 124/2025/QH15) quy định gọn: 'Người sử dụng lao động tuyển người vào học nghề, tập nghề để làm việc cho mình thì không được thu học phí'",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2026-01:Art61:Cl3",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Từ ngày 01/01/2026, khoản 3 Điều 61 BLLĐ (sửa đổi theo điểm b khoản 1 Điều 43 Luật Giáo dục nghề nghiệp 124/2025/QH15, hợp nhất tại 18/VBHN-VPQH) quy định ngắn gọn: người sử dụng lao động tuyển người vào học nghề, tập nghề để làm việc cho mình thì không được thu học phí (đã lược bỏ cụm quy định cũ về đăng ký hoạt động giáo dục nghề nghiệp và ký hợp đồng đào tạo theo Luật GDNN 2014).",
        "verification_notes": "Kiểm tra trực tiếp phiên bản sửa đổi `45-2019-QH14:v2026-01:Art61:Cl3`!",
    },
    # --- MỐC 4: 01/01/2021 BLLĐ 2012 vs BLLĐ 2019 — 7 câu ---
    {
        "id": "BENCH_172",
        "category": "Q5_temporal",
        "actor_role": "employee",
        "query": "Vào ngày 15/06/2020, anh Minh đang làm việc theo hợp đồng lao động xác định thời hạn 24 tháng. Anh Minh muốn nghỉ việc chỉ vì tìm được công ty khác lương cao hơn (không thuộc lý do luật định nào) và gửi đơn báo trước 30 ngày rồi nghỉ. Xét theo pháp luật có hiệu lực tại tháng 06/2020, anh Minh đơn phương nghỉ việc như vậy có hợp pháp không?",
        "event_date": "2020-06-15",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "10-2012-QH13:v2013:Art37:Cl1",
            "10-2012-QH13:v2013:Art41",
        ],
        "required_conditions": [
            {
                "condition_id": "C_EE_UNILATERAL_GROUND_AND_NOTICE",
                "description": "Tại tháng 06/2020 áp dụng BLLĐ 2012 (10/2012/QH13): theo khoản 1 Điều 37, NLĐ ký HĐ xác định thời hạn BẮT BUỘC phải có một trong các lý do luật định (điểm a đến g) khi đơn phương chấm dứt trước hạn; nghỉ vì nơi khác lương cao hơn là trái luật",
                "expected_status": "VIOLATED",
                "supporting_citation": "10-2012-QH13:v2013:Art37:Cl1",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Trái pháp luật tại thời điểm tháng 06/2020. Ngày 15/06/2020 áp dụng Bộ luật Lao động 2012 (10/2012/QH13): theo khoản 1 Điều 37, NLĐ ký HĐ xác định thời hạn khi đơn phương chấm dứt trước thời hạn BẮT BUỘC phải có một trong các lý do luật định (a–g) kèm thời hạn báo trước. Việc chỉ báo trước 30 ngày không có lý do để sang công ty khác là đơn phương trái pháp luật theo Điều 41 BLLĐ 2012.",
        "verification_notes": "Mốc trước 01/01/2021 -> 10-2012-QH13:v2013:Art37:Cl1 (kết luận ILLEGAL, ngược hoàn toàn với BLLĐ 2019!).",
    },
    {
        "id": "BENCH_173",
        "category": "Q5_temporal",
        "actor_role": "employee",
        "query": "Vào ngày 15/06/2021, anh Minh ký hợp đồng lao động xác định thời hạn 24 tháng, tìm được chỗ làm mới lương cao hơn nên nộp đơn xin nghỉ việc không cần nêu lý do và báo trước đúng 30 ngày rồi nghỉ. Xét theo pháp luật có hiệu lực tại tháng 06/2021, việc nghỉ việc của anh Minh có hợp pháp không?",
        "event_date": "2021-06-15",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "LEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art35:Cl1:Ptb",
        ],
        "required_conditions": [
            {
                "condition_id": "C_EE_UNILATERAL_GROUND_AND_NOTICE",
                "description": "Từ 01/01/2021 áp dụng BLLĐ 2019 (45/2019/QH14): khoản 1 Điều 35 bỏ yêu cầu phải có lý do, chỉ cần báo trước ít nhất 30 ngày cho HĐ 12-36 tháng",
                "expected_status": "SATISFIED",
                "supporting_citation": "45-2019-QH14:v2021:Art35:Cl1:Ptb",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Hoàn toàn hợp pháp. Từ 01/01/2021, Bộ luật Lao động 2019 (45/2019/QH14) thay thế BLLĐ 2012; điểm b khoản 1 Điều 35 cho phép người lao động ký HĐ xác định thời hạn 12–36 tháng đơn phương chấm dứt hợp đồng không cần lý do, chỉ cần báo trước ít nhất 30 ngày.",
        "verification_notes": "Cặp đối xứng trực tiếp với BENCH_172 ở 2 bên mốc 01/01/2021!",
    },
    {
        "id": "BENCH_174",
        "category": "Q5_temporal",
        "actor_role": "employee",
        "query": "Vào tháng 08/2020, chị Lan ký hợp đồng lao động xác định thời hạn 24 tháng nhưng bị công ty chậm trả lương không đúng thời hạn thỏa thuận. Tại thời điểm tháng 08/2020 đó, chị Lan có được quyền nghỉ ngay lập tức không cần báo trước hay vẫn phải báo trước ít nhất 03 ngày làm việc?",
        "event_date": "2020-08-10",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "10-2012-QH13:v2013:Art37:Cl1:Ptb",
            "10-2012-QH13:v2013:Art37:Cl2:Pta",
        ],
        "required_conditions": [
            {
                "condition_id": "C_EE_UNILATERAL_GROUND_AND_NOTICE",
                "description": "Tại tháng 08/2020 áp dụng BLLĐ 2012: theo điểm b khoản 1 và điểm a khoản 2 Điều 37, khi bị chậm trả lương, NLĐ VẪN phải báo trước ít nhất 03 ngày làm việc (chưa được miễn báo trước hoàn toàn như Điều 35.2.b BLLĐ 2019)",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "10-2012-QH13:v2013:Art37:Cl2:Pta",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Phải báo trước ít nhất 03 ngày làm việc. Tại tháng 08/2020 đang áp dụng Bộ luật Lao động 2012 (10/2012/QH13): điểm b khoản 1 và điểm a khoản 2 Điều 37 quy định khi không được trả lương đầy đủ hoặc không đúng hạn, NLĐ có quyền đơn phương chấm dứt nhưng vẫn phải báo trước ít nhất 03 ngày làm việc (quyền nghỉ ngay không báo trước chỉ có từ 01/01/2021 theo BLLĐ 2019).",
        "verification_notes": "Bẫy mốc 2020 cực tinh tế: BLLĐ 2012 cần báo trước 03 ngày làm việc kể cả khi bị chậm lương!",
    },
    {
        "id": "BENCH_175",
        "category": "Q5_temporal",
        "actor_role": "employer",
        "query": "Vào tháng 10/2020, một nhân viên tự ý bỏ việc liên tục 05 ngày làm việc không có lý do chính đáng. Tại thời điểm tháng 10/2020 đó, công ty có quyền đơn phương chấm dứt hợp đồng lao động không cần báo trước theo Điều 38 BLLĐ 2012 không, hay phải xử lý kỷ luật sa thải?",
        "event_date": "2020-10-15",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "10-2012-QH13:v2013:Art38:Cl1",
            "10-2012-QH13:v2013:Art126:Cl3",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ER_LEGAL_GROUND",
                "description": "Tại tháng 10/2020 áp dụng BLLĐ 2012: khoản 1 Điều 38 KHÔNG có căn cứ đơn phương chấm dứt vì tự ý bỏ việc >= 5 ngày liên tục (căn cứ này mới được bổ sung vào Điều 36.1.e BLLĐ 2019); năm 2020 bắt buộc phải họp xử lý kỷ luật sa thải theo khoản 3 Điều 126 BLLĐ 2012",
                "expected_status": "VIOLATED",
                "supporting_citation": "10-2012-QH13:v2013:Art38:Cl1",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Không được đơn phương chấm dứt không báo trước tại thời điểm tháng 10/2020 (phải họp kỷ luật sa thải). Khoản 1 Điều 38 BLLĐ 2012 chỉ có 4 căn cứ đơn phương chấm dứt của NSDLĐ, không có quy định tự ý bỏ việc 05 ngày liên tục (điểm e khoản 1 Điều 36 chỉ xuất hiện từ BLLĐ 2019). Tại năm 2020, công ty phải xử lý kỷ luật sa thải theo khoản 3 Điều 126 BLLĐ 2012.",
        "verification_notes": "Sự khác biệt rất hay giữa Điều 38.1 BLLĐ 2012 (chỉ có 4 căn cứ) vs Điều 36.1 BLLĐ 2019 (7 căn cứ gồm bỏ việc 5 ngày liên tục).",
    },
    {
        "id": "BENCH_176",
        "category": "Q5_temporal",
        "actor_role": "employer",
        "query": "Vào tháng 09/2020, doanh nghiệp chấm dứt hợp đồng lao động hợp pháp với nhân viên trong điều kiện bình thường. Theo quy định có hiệu lực tại tháng 09/2020, thời hạn chuẩn để hai bên thanh toán đầy đủ các khoản quyền lợi là mấy ngày làm việc?",
        "event_date": "2020-09-12",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "10-2012-QH13:v2013:Art47:Cl2",
        ],
        "required_conditions": [
            {
                "condition_id": "C_TERMINATION_SETTLEMENT",
                "description": "Tại tháng 09/2020 áp dụng khoản 2 Điều 47 BLLĐ 2012: thời hạn thanh toán chuẩn là 07 ngày làm việc (trường hợp đặc biệt tối đa 30 ngày) — khác với 14 ngày làm việc của BLLĐ 2019",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "10-2012-QH13:v2013:Art47:Cl2",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "07 ngày làm việc. Tại tháng 09/2020 áp dụng khoản 2 Điều 47 Bộ luật Lao động 2012 (10/2012/QH13): trong thời hạn 07 ngày làm việc kể từ ngày chấm dứt HĐLĐ, hai bên có trách nhiệm thanh toán đầy đủ các khoản liên quan đến quyền lợi của mỗi bên (trường hợp đặc biệt có thể kéo dài nhưng không quá 30 ngày). Mốc 14 ngày làm việc chỉ áp dụng từ 01/01/2021 theo Điều 48.1 BLLĐ 2019.",
        "verification_notes": "Mốc 07 ngày làm việc (BLLĐ 2012 Art47.2) vs 14 ngày làm việc (BLLĐ 2019 Art48.1)!",
    },
    {
        "id": "BENCH_177",
        "category": "Q5_temporal",
        "actor_role": "employer",
        "query": "Ngày 20/11/2020, công ty có ý định đơn phương chấm dứt hợp đồng lao động với một nhân viên nữ đang nghỉ việc riêng được công ty đồng ý. Văn bản và điều luật nào đang có hiệu lực tại thời điểm tháng 11/2020 cấm hành vi này?",
        "event_date": "2020-11-20",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "10-2012-QH13:v2013:Art39:Cl2",
        ],
        "required_conditions": [],
        "applicable_exceptions": [
            {
                "exception_id": "E_ANNUAL_OR_PERSONAL_LEAVE",
                "description": "Tại ngày 20/11/2020, quy định cấm đang có hiệu lực là khoản 2 Điều 39 Bộ luật Lao động 10/2012/QH13 (không phải Điều 37 BLLĐ 2019 chưa có hiệu lực)",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "10-2012-QH13:v2013:Art39:Cl2",
            }
        ],
        "gold_answer_summary": "Trái pháp luật theo khoản 2 Điều 39 Bộ luật Lao động 2012 (10/2012/QH13) đang có hiệu lực tại ngày 20/11/2020 (cấm NSDLĐ thực hiện quyền đơn phương chấm dứt khi NLĐ đang nghỉ hằng năm, nghỉ việc riêng và những trường hợp nghỉ khác được NSDLĐ đồng ý). Không trích dẫn Điều 37 BLLĐ 2019 vì đến 01/01/2021 mới có hiệu lực.",
        "verification_notes": "Kiểm tra Temporal Citation Accuracy: mốc 20/11/2020 phải dẫn 10-2012 Art39:Cl2, không dẫn 45-2019 Art37:Cl2!",
    },
    {
        "id": "BENCH_178",
        "category": "Q5_temporal",
        "actor_role": "employer",
        "query": "Vào tháng 04/2020, một doanh nghiệp cho nhiều người lao động thôi việc do thay đổi cơ cấu theo Bộ luật Lao động lúc đó. Trước khi cho thôi việc, doanh nghiệp phải thông báo trước 30 ngày cho cơ quan nhà nước nào theo quy định hiệu lực năm 2020?",
        "event_date": "2020-04-20",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "10-2012-QH13:v2013:Art44:Cl3",
        ],
        "required_conditions": [
            {
                "condition_id": "C_RESTRUCTURING_CONSULTATION_AND_NOTICE",
                "description": "Tại năm 2020 áp dụng khoản 3 Điều 44 BLLĐ 2012: phải báo trước 30 ngày cho 'cơ quan quản lý nhà nước về lao động cấp tỉnh' (khác với BLLĐ 2019 Điều 42.6 ghi 'Ủy ban nhân dân cấp tỉnh và cho người lao động')",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "10-2012-QH13:v2013:Art44:Cl3",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Tại tháng 04/2020 áp dụng khoản 3 Điều 44 Bộ luật Lao động 2012 (10/2012/QH13): việc cho thôi việc nhiều người lao động chỉ được tiến hành sau khi đã trao đổi với tổ chức đại diện tập thể lao động tại cơ sở và thông báo trước 30 ngày cho 'cơ quan quản lý nhà nước về lao động cấp tỉnh' (từ 01/01/2021 theo Điều 42.6 BLLĐ 2019 đổi thành thông báo trước 30 ngày cho Ủy ban nhân dân cấp tỉnh và cho người lao động).",
        "verification_notes": "Chi tiết tinh tế tại 10-2012-QH13:v2013:Art44:Cl3 vs 45-2019-QH14:v2021:Art42:Cl6!",
    },
]
