"""Nhóm Q4_multihop: 44 câu hỏi suy luận liên điều khoản/liên văn bản (26 đủ dữ kiện + 18 thiếu dữ kiện)."""

from __future__ import annotations

from typing import Any

Q4_MULTIHOP_ITEMS: list[dict[str, Any]] = [
    # --- PHẦN A: 26 CÂU SUY LUẬN MULTI-HOP ĐỦ DỮ KIỆN (BENCH_105 .. BENCH_130) ---
    {
        "id": "BENCH_105",
        "category": "Q4_multihop",
        "actor_role": "employee",
        "query": "Chị Lan làm việc tại công ty được 4 năm theo hợp đồng không xác định thời hạn (mức lương bình quân 6 tháng cuối 20 triệu/tháng, trong đó 2 tháng thử việc đầu chưa đóng BHTN, còn lại đóng BHTN đầy đủ). Tháng 04/2026, khi chị đang nuôi con 10 tháng tuổi, công ty vẫn đơn phương chấm dứt hợp đồng không báo trước 45 ngày. Chị Lan không muốn quay lại làm việc. Tổng hợp tất cả các quyền lợi tài chính và bảo hiểm thất nghiệp mà chị Lan được hưởng (giả sử chị mất 3 tháng chờ xét xử và đã đóng đủ BHTN)?",
        "event_date": "2026-04-15",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art37:Cl3",
            "45-2019-QH14:v2021:Art39",
            "45-2019-QH14:v2021:Art41:Cl1",
            "45-2019-QH14:v2021:Art41:Cl2",
            "145-2020-ND-CP:v2021:Art08:Cl3:Pta",
            "74-2025-QH15:v2026:Art38:Cl1:Pta",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ER_NOTICE_PERIOD",
                "description": "Vi phạm thời hạn báo trước 45 ngày (phải bồi thường thêm 45 ngày lương)",
                "expected_status": "VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art41:Cl1",
            },
            {
                "condition_id": "C_ILLEGAL_EMPLOYER_OBLIGATIONS",
                "description": "Phải trả lương + đóng BHXH/BHYT/BHTN 3 tháng không được làm việc, bồi thường ít nhất 02 tháng lương, bồi thường 45 ngày không báo trước và trợ cấp thôi việc cho 2 tháng thử việc làm tròn thành 1/2 năm (= 0,25 tháng lương)",
                "expected_status": "VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art41:Cl2",
            },
            {
                "condition_id": "C_UNEMPLOYMENT_ELIGIBILITY",
                "description": "Vì NSDLĐ (không phải NLĐ) đơn phương trái pháp luật nên chị Lan vẫn đủ điều kiện nộp hồ sơ hưởng trợ cấp thất nghiệp theo Luật 74/2025",
                "expected_status": "SATISFIED",
                "supporting_citation": "74-2025-QH15:v2026:Art38:Cl1:Pta",
            },
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_MATERNITY_AND_CHILD_UNDER_12M",
                "description": "Vi phạm điều cấm đơn phương chấm dứt với NLĐ đang nuôi con dưới 12 tháng tuổi (Điều 37.3)",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art37:Cl3",
            }
        ],
        "gold_answer_summary": "Công ty chấm dứt trái pháp luật (vi phạm cả Điều 37.3 lẫn báo trước 45 ngày). Do chị Lan không quay lại (Điều 41.1, 41.2), công ty phải trả: (1) tiền lương và đóng BHXH/BHYT/BHTN 3 tháng không làm việc; (2) ít nhất 02 tháng lương; (3) khoản bồi thường 45 ngày không báo trước; (4) trợ cấp thôi việc tính cả 02 tháng thử việc (làm tròn 1/2 năm = 0,25 tháng lương theo Điều 8.3 NĐ 145/2020). Đồng thời chị Lan vẫn đủ điều kiện hưởng BHTN theo Luật 74/2025 vì lỗi đơn phương trái luật thuộc về NSDLĐ.",
        "verification_notes": "Multi-hop 3 văn bản: BLLĐ 2019 + NĐ 145/2020 + Luật Việc làm 74/2025.",
    },
    {
        "id": "BENCH_106",
        "category": "Q4_multihop",
        "actor_role": "employer",
        "query": "Anh Nam (Giám đốc điều hành theo Luật Doanh nghiệp, HĐ không xác định thời hạn) tự ý nghỉ việc ngang vào tháng 05/2026 mà chỉ báo trước 30 ngày (không thuộc trường hợp miễn báo trước) và trước đó đã được công ty tài trợ khóa học thạc sĩ có ký hợp đồng đào tạo nghề cam kết làm việc 3 năm. Hỏi anh Nam phải chịu những trách nhiệm pháp lý nào với công ty và có được hưởng trợ cấp thôi việc cũng như trợ cấp thất nghiệp không?",
        "event_date": "2026-05-12",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "145-2020-ND-CP:v2021:Art07:Cl1:Ptb",
            "145-2020-ND-CP:v2021:Art07:Cl2:Pta",
            "45-2019-QH14:v2021:Art39",
            "45-2019-QH14:v2021:Art40",
            "74-2025-QH15:v2026:Art38:Cl1:Pta",
        ],
        "required_conditions": [
            {
                "condition_id": "C_EE_UNILATERAL_GROUND_AND_NOTICE",
                "description": "Người quản lý doanh nghiệp HĐ không xác định thời hạn phải báo trước 120 ngày; báo 30 ngày là thiếu 90 ngày -> đơn phương trái pháp luật",
                "expected_status": "VIOLATED",
                "supporting_citation": "145-2020-ND-CP:v2021:Art07:Cl2:Pta",
            },
            {
                "condition_id": "C_ILLEGAL_EMPLOYEE_OBLIGATIONS",
                "description": "Không được trợ cấp thôi việc; bồi thường 1/2 tháng lương + 90 ngày tiền lương vi phạm báo trước; hoàn trả chi phí đào tạo theo Điều 62",
                "expected_status": "VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art40",
            },
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_SPECIAL_OCCUPATION_NOTICE",
                "description": "Giám đốc điều hành thuộc ngành nghề đặc thù Điều 7.1.b NĐ 145/2020 -> báo trước 120 ngày",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "145-2020-ND-CP:v2021:Art07:Cl1:Ptb",
            },
            {
                "exception_id": "E_UNEMPLOYMENT_EXCLUSIONS",
                "description": "Đơn phương chấm dứt trái pháp luật bị loại trừ hưởng BHTN theo Điều 38.1.a Luật 74/2025",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "74-2025-QH15:v2026:Art38:Cl1:Pta",
            },
        ],
        "gold_answer_summary": "Anh Nam đơn phương chấm dứt trái pháp luật vì là người quản lý doanh nghiệp phải báo trước 120 ngày (Điều 7 NĐ 145/2020) nhưng chỉ báo 30 ngày (thiếu 90 ngày). Theo Điều 40 BLLĐ 2019, anh Nam: (1) không được trợ cấp thôi việc; (2) bồi thường nửa tháng lương + 90 ngày lương không báo trước; (3) hoàn trả chi phí đào tạo nghề theo Điều 62. Ngoài ra, do đơn phương trái luật, anh cũng bị loại trừ khỏi trợ cấp thất nghiệp theo Điều 38.1.a Luật 74/2025.",
        "verification_notes": "Multi-hop 3 văn bản: NĐ 145 Điều 7 + BLLĐ Điều 39, 40, 62 + Luật 74/2025 Điều 38.1.a.",
    },
    {
        "id": "BENCH_107",
        "category": "Q4_multihop",
        "actor_role": "employer",
        "query": "Nhân viên kinh doanh tự ý bỏ việc 05 ngày làm việc không liên tục trong vòng 25 ngày (nghỉ thứ Hai và thứ Ba tuần 1, thứ Tư tuần 2, thứ Năm và thứ Sáu tuần 3) không có lý do chính đáng. Tháng 04/2026, công ty áp dụng điểm e khoản 1 Điều 36 để đơn phương chấm dứt hợp đồng ngay không cần báo trước và không tổ chức họp kỷ luật. Công ty có chọn đúng căn cứ và quy trình không?",
        "event_date": "2026-04-24",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art36:Cl1:Pte",
            "45-2019-QH14:v2021:Art125:Cl4",
            "45-2019-QH14:v2021:Art122:Cl1",
            "145-2020-ND-CP:v2021:Art70:Cl2:Pta",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ER_LEGAL_GROUND",
                "description": "Điểm e khoản 1 Điều 36 đòi hỏi bỏ việc >= 05 ngày làm việc LIÊN TỤC (bỏ việc ngắt quãng 5 ngày cộng dồn không đủ điều kiện áp dụng Điều 36.1.e)",
                "expected_status": "VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art36:Cl1:Pte",
            },
            {
                "condition_id": "C_DISCIPLINARY_PROCEDURE",
                "description": "Trường hợp 05 ngày cộng dồn trong 30 ngày phải xử lý kỷ luật sa thải theo Điều 125.4 kèm trình tự họp báo trước 05 ngày làm việc (Điều 122.1 & Điều 70 NĐ 145/2020)",
                "expected_status": "VIOLATED",
                "supporting_citation": "145-2020-ND-CP:v2021:Art70:Cl2:Pta",
            },
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Sai căn cứ và trái pháp luật. Điểm e khoản 1 Điều 36 chỉ áp dụng khi NLĐ tự ý bỏ việc từ 05 ngày làm việc LIÊN TỤC trở lên. Trường hợp tự ý bỏ việc 05 ngày cộng dồn (ngắt quãng) trong 30 ngày thuộc khoản 4 Điều 125, công ty bắt buộc phải tiến hành họp xử lý kỷ luật sa thải đúng trình tự tại Điều 122 BLLĐ và Điều 70 NĐ 145/2020 (thông báo họp trước ít nhất 05 ngày làm việc).",
        "verification_notes": "Phân biệt cốt lõi giữa Art36.1.e (5 ngày làm việc liên tục -> đơn phương miễn báo trước) vs Art125.4 (5 ngày cộng dồn/30 ngày -> phải họp kỷ luật sa thải).",
    },
    {
        "id": "BENCH_108",
        "category": "Q4_multihop",
        "actor_role": "employer",
        "query": "Anh Hải tự ý bỏ việc liên tục 06 ngày làm việc không lý do chính đáng vào tháng 03/2026 nên công ty ra văn bản đơn phương chấm dứt hợp đồng không cần báo trước theo điểm e khoản 1 Điều 36. Hỏi công ty có phải trả trợ cấp thôi việc cho anh Hải không, và anh Hải có còn quyền hưởng trợ cấp thất nghiệp nếu đã đóng đủ 24 tháng BHTN không?",
        "event_date": "2026-03-20",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art36:Cl1:Pte",
            "45-2019-QH14:v2021:Art36:Cl3",
            "45-2019-QH14:v2021:Art46:Cl1",
            "145-2020-ND-CP:v2021:Art08:Cl1:Ptb",
            "74-2025-QH15:v2026:Art38:Cl1:Pta",
        ],
        "required_conditions": [
            {
                "condition_id": "C_SEVERANCE_ELIGIBILITY",
                "description": "Không được hưởng trợ cấp thôi việc theo điểm b khoản 1 Điều 8 NĐ 145/2020 và Điều 46.1 BLLĐ",
                "expected_status": "VIOLATED",
                "supporting_citation": "145-2020-ND-CP:v2021:Art08:Cl1:Ptb",
            },
            {
                "condition_id": "C_UNEMPLOYMENT_ELIGIBILITY",
                "description": "Do NSDLĐ chấm dứt đúng luật theo Điều 36.1.e (không phải NLĐ đơn phương trái luật và không đủ điều kiện lương hưu), anh Hải vẫn được nộp hồ sơ hưởng BHTN nếu đủ các điều kiện khác tại Điều 38 Luật 74/2025",
                "expected_status": "SATISFIED",
                "supporting_citation": "74-2025-QH15:v2026:Art38:Cl1:Pta",
            },
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_SEVERANCE_EXCLUSIONS",
                "description": "Tự ý bỏ việc >= 5 ngày làm việc liên tục bị loại trừ khỏi trợ cấp thôi việc",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "145-2020-ND-CP:v2021:Art08:Cl1:Ptb",
            }
        ],
        "gold_answer_summary": "Hai chế độ khác nhau hoàn toàn: (1) Về trợ cấp thôi việc: công ty KHÔNG phải trả vì khoản 1 Điều 46 BLLĐ và điểm b khoản 1 Điều 8 NĐ 145/2020 loại trừ rõ trường hợp tự ý bỏ việc >= 5 ngày làm việc liên tục; (2) Về trợ cấp thất nghiệp: điểm a khoản 1 Điều 38 Luật 74/2025 chỉ loại trừ NLĐ đơn phương trái luật hoặc đủ điều kiện lương hưu, nên khi bị NSDLĐ đơn phương chấm dứt theo Điều 36.1.e, anh Hải vẫn đủ điều kiện về chấm dứt HĐLĐ để hưởng BHTN nếu đáp ứng đủ thời gian đóng và hạn nộp 03 tháng.",
        "verification_notes": "Multi-hop 3 văn bản đối chiếu trợ cấp thôi việc vs BHTN cho Điều 36.1.e.",
    },
    {
        "id": "BENCH_109",
        "category": "Q4_multihop",
        "actor_role": "employer",
        "query": "Do tái cơ cấu thu gọn bộ máy theo Điều 42 vào tháng 05/2026, công ty dự kiến cho thôi việc 10 nhân viên, trong đó có 01 nhân viên là Ủy viên Ban chấp hành công đoàn cơ sở và 02 nhân viên đã làm việc 3 năm (đóng BHTN đủ cả 3 năm). Công ty cần thực hiện thêm thủ tục đặc biệt gì đối với cán bộ công đoàn và mức trợ cấp mất việc làm phải trả cho 02 nhân viên làm việc 3 năm là bao nhiêu?",
        "event_date": "2026-05-14",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art42:Cl6",
            "45-2019-QH14:v2021:Art44:Cl1",
            "45-2019-QH14:v2021:Art47:Cl1",
            "145-2020-ND-CP:v2021:Art08:Cl2",
            "45-2019-QH14:v2021:Art177:Cl3",
        ],
        "required_conditions": [
            {
                "condition_id": "C_RESTRUCTURING_CONSULTATION_AND_NOTICE",
                "description": "Phải lập phương án sử dụng lao động (Điều 44), trao đổi ý kiến tổ chức đại diện NLĐ và báo trước 30 ngày cho UBND cấp tỉnh và NLĐ (Điều 42.6)",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art42:Cl6",
            },
            {
                "condition_id": "C_JOB_LOSS_ALLOWANCE_PAYMENT",
                "description": "02 nhân viên đã làm >= 12 tháng dù đóng đủ BHTN cả 3 năm vẫn bắt buộc được trả trợ cấp mất việc làm tối thiểu bằng 02 tháng tiền lương (Điều 47.1 & Điều 8.2 NĐ 145/2020)",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "145-2020-ND-CP:v2021:Art08:Cl2",
            },
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_UNION_REPRESENTATIVE_PROTECTION",
                "description": "Với Ủy viên BCH công đoàn cơ sở, cần tuân thủ cơ chế bảo vệ đặc biệt tại khoản 3 Điều 177 khi đơn phương chấm dứt (thỏa thuận bằng văn bản với ban lãnh đạo tổ chức đại diện NLĐ; nếu không thỏa thuận được phải báo cơ quan lao động cấp tỉnh và chờ 30 ngày)",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art177:Cl3",
            }
        ],
        "gold_answer_summary": "Công ty phải: (1) xây dựng phương án sử dụng lao động (Điều 44), trao đổi ý kiến công đoàn cơ sở và báo trước 30 ngày cho UBND cấp tỉnh và NLĐ (Điều 42.6); (2) đối với Ủy viên BCH công đoàn cơ sở, phải thỏa thuận bằng văn bản với ban lãnh đạo tổ chức đại diện NLĐ tại cơ sở theo Điều 177.3 (nếu không thỏa thuận được thì báo cơ quan lao động cấp tỉnh và chờ 30 ngày); (3) với 02 nhân viên làm việc 3 năm dù đã đóng đủ BHTN, theo Điều 47.1 BLLĐ và Điều 8.2 NĐ 145/2020 vẫn phải chi trả trợ cấp mất việc làm tối thiểu bằng 02 tháng tiền lương bình quân 6 tháng liền kề.",
        "verification_notes": "Multi-hop 5 điều khoản across BLLĐ 2019 + NĐ 145/2020.",
    },
    {
        "id": "BENCH_110",
        "category": "Q4_multihop",
        "actor_role": "employee",
        "query": "Chị Hà làm việc từ 01/01/2018 đến 30/06/2026 theo hợp đồng không xác định thời hạn, trong đó có 2 tháng thử việc (chưa đóng BHTN), 6 tháng nghỉ thai sản (không đóng BHTN nhưng được tính là thời gian làm việc thực tế), còn lại đóng BHTN đầy đủ. Nay hai bên thỏa thuận chấm dứt hợp đồng lao động. Tổng thời gian để tính trợ cấp thôi việc cho chị Hà là bao nhiêu năm và hưởng bao nhiêu tháng lương?",
        "event_date": "2026-06-30",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art46:Cl1",
            "45-2019-QH14:v2021:Art46:Cl2",
            "145-2020-ND-CP:v2021:Art08:Cl3:Pta",
            "145-2020-ND-CP:v2021:Art08:Cl3:Ptc",
        ],
        "required_conditions": [
            {
                "condition_id": "C_SEVERANCE_CALCULATION_TIME_AND_WAGE",
                "description": "Cả 2 tháng thử việc và 6 tháng nghỉ chế độ BHXH thai sản đều được tính vào thời gian làm việc thực tế (Điều 8.3.a NĐ 145/2020) và không đóng BHTN -> tổng cộng 8 tháng, làm tròn >= 6 tháng thành 01 năm -> hưởng 0,5 tháng tiền lương",
                "expected_status": "SATISFIED",
                "supporting_citation": "145-2020-ND-CP:v2021:Art08:Cl3:Pta",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Theo điểm a khoản 3 Điều 8 Nghị định 145/2020/NĐ-CP, tổng thời gian làm việc thực tế để tính trợ cấp thôi việc bao gồm cả thời gian thử việc (2 tháng) và thời gian nghỉ hưởng chế độ thai sản theo pháp luật BHXH (6 tháng). Vì 8 tháng này không đóng BHTN nên sau khi trừ thời gian đóng BHTN còn lại 8 tháng; theo điểm c khoản 3 Điều 8 (từ đủ 6 tháng trở lên làm tròn thành 1 năm), chị Hà được tính 01 năm → hưởng 0,5 tháng tiền lương bình quân 6 tháng liền kề (Điều 46 BLLĐ).",
        "verification_notes": "Multi-hop tính toán chính xác: thử việc (2m) + thai sản (6m) = 8m -> làm tròn 1 năm -> 0.5 tháng lương!",
    },
    {
        "id": "BENCH_111",
        "category": "Q4_multihop",
        "actor_role": "employer",
        "query": "Một chuyên gia nước ngoài thuộc diện nhân lực công nghiệp công nghệ số chất lượng cao vào làm việc cho công ty công nghệ tại Việt Nam từ tháng 02/2026 (không thuộc diện cấp giấy phép lao động). Tháng 06/2026, công ty cho rằng người này không có giấy phép lao động nên ra thông báo chấm dứt hợp đồng lao động theo khoản 12 Điều 34 (giấy phép lao động hết hiệu lực). Quyết định của công ty có hợp pháp không?",
        "event_date": "2026-06-10",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2026-01:Art154:Cl8a",
            "45-2019-QH14:v2021:Art34:Cl12",
            "45-2019-QH14:v2021:Art39",
        ],
        "required_conditions": [
            {
                "condition_id": "C_FOREIGN_WORK_PERMIT_EXEMPTION",
                "description": "Từ 01/01/2026, nhân lực công nghiệp công nghệ số chất lượng cao không thuộc diện cấp giấy phép lao động (khoản 8a Điều 154 bổ sung bởi Luật 71/2025/QH15) nên không thể áp dụng căn cứ hết hiệu lực giấy phép lao động tại Điều 34.12",
                "expected_status": "VIOLATED",
                "supporting_citation": "45-2019-QH14:v2026-01:Art154:Cl8a",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Trái pháp luật. Theo khoản 8a Điều 154 BLLĐ (được bổ sung bởi Luật Công nghiệp công nghệ số 71/2025/QH15, hiệu lực từ 01/01/2026, hợp nhất trong 18/VBHN-VPQH), nhân lực công nghiệp công nghệ số chất lượng cao không thuộc diện cấp giấy phép lao động. Do đó, công ty không thể viện dẫn căn cứ giấy phép lao động hết hiệu lực tại khoản 12 Điều 34 để chấm dứt hợp đồng.",
        "verification_notes": "Multi-hop Temporal + Termination kết hợp Điều 154.8a (sửa 01/01/2026) với Điều 34.12!",
    },
    {
        "id": "BENCH_112",
        "category": "Q4_multihop",
        "actor_role": "employer",
        "query": "Doanh nghiệp ký hợp đồng lao động bản giấy xác định thời hạn 24 tháng với anh Sơn từ năm 2025. Tháng 08/2026, anh Sơn thường xuyên không hoàn thành công việc theo quy chế đánh giá hợp lệ. Công ty muốn chấm dứt hợp đồng với anh Sơn bằng hình thức thông điệp dữ liệu qua hệ thống eContract. Hãy nêu đầy đủ các bước bắt buộc cả về nội dung luật lao động (thời hạn báo trước, ngoại lệ cấm) lẫn hình thức giao dịch điện tử theo Nghị định 337/2025/NĐ-CP?",
        "event_date": "2026-08-20",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art36:Cl1:Pta",
            "45-2019-QH14:v2021:Art36:Cl2:Ptb",
            "45-2019-QH14:v2021:Art37",
            "337-2025-ND-CP:v2026:Art08:Cl1",
            "337-2025-ND-CP:v2026:Art09:Cl2",
            "337-2025-ND-CP:v2026:Art09:Cl3",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ER_LEGAL_GROUND",
                "description": "Đủ căn cứ theo Quy chế đánh giá hợp lệ (Điều 36.1.a) và báo trước ít nhất 30 ngày cho HĐ 24 tháng (Điều 36.2.b), đồng thời không vi phạm Điều 37",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art36:Cl2:Ptb",
            },
            {
                "condition_id": "C_ECONTRACT_TERMINATION_PROCEDURE",
                "description": "Vì hợp đồng gốc là bản giấy, phải chuyển đổi sang HĐLĐ điện tử (xác thực định danh, NSDLĐ ký số xác nhận và gắn ID theo Điều 8.1) trước khi lập thông báo chấm dứt điện tử gắn cùng ID (Điều 9.2, 9.3 NĐ 337/2025)",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "337-2025-ND-CP:v2026:Art09:Cl2",
            },
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_ELECTRONIC_FROM_PAPER_CONVERSION",
                "description": "Bắt buộc chuyển đổi HĐ giấy sang HĐ điện tử theo Điều 8.1 trước khi chấm dứt qua thông điệp dữ liệu",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "337-2025-ND-CP:v2026:Art08:Cl1",
            }
        ],
        "gold_answer_summary": "Cần đáp ứng đủ cả hai tầng: (1) Nội dung BLLĐ 2019: có hồ sơ đánh giá theo quy chế hợp lệ (Điều 36.1.a), kiểm tra không thuộc diện cấm Điều 37, báo trước ít nhất 30 ngày (Điều 36.2.b); (2) Hình thức NĐ 337/2025/NĐ-CP: do HĐ gốc là bản giấy, trước hết phải chuyển đổi sang HĐLĐ điện tử (xác thực định danh, người có thẩm quyền của NSDLĐ ký số xác nhận và gắn ID theo Điều 8.1), sau đó mới phát hành thông báo chấm dứt qua eContract ký số, dấu thời gian, chứng thực và gắn cùng ID của hợp đồng đó (Điều 9.2, 9.3).",
        "verification_notes": "Multi-hop BLLĐ 2019 + NĐ 337/2025/NĐ-CP.",
    },
    {
        "id": "BENCH_113",
        "category": "Q4_multihop",
        "actor_role": "employee",
        "query": "Chị Quyên ký hợp đồng không xác định thời hạn, đang nghỉ thai sản sinh con thứ hai từ ngày 15/07/2026 (được nghỉ thai sản 07 tháng theo quy định mới). Sang đầu tháng thứ 7 của kỳ nghỉ thai sản (tháng 01/2027), công ty cho rằng chị nghỉ quá 06 tháng không đi làm lại nên đơn phương chấm dứt hợp đồng lao động với lý do tự ý bỏ việc quá 05 ngày làm việc liên tục. Công ty làm vậy có hợp pháp không?",
        "event_date": "2026-07-15",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2026-07:Art139:Cl1",
            "45-2019-QH14:v2021:Art37:Cl3",
            "45-2019-QH14:v2021:Art137:Cl3",
            "45-2019-QH14:v2021:Art140",
            "45-2019-QH14:v2021:Art36:Cl1:Pte",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ER_LEGAL_GROUND",
                "description": "Từ 01/07/2026, sinh con thứ hai được nghỉ thai sản 07 tháng theo khoản 1 Điều 139 sửa đổi (Luật Dân số 113/2025), nên tháng thứ 7 vẫn là thời gian nghỉ thai sản hợp pháp, không phải tự ý bỏ việc",
                "expected_status": "VIOLATED",
                "supporting_citation": "45-2019-QH14:v2026-07:Art139:Cl1",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_MATERNITY_AND_CHILD_UNDER_12M",
                "description": "Tháng thứ 7 vẫn đang trong kỳ nghỉ thai sản (và nuôi con dưới 12 tháng tuổi) nên bị cấm tuyệt đối đơn phương chấm dứt theo Điều 37.3, Điều 137.3 và được bảo đảm việc làm theo Điều 140",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "45-2019-QH14:v2026-07:Art139:Cl1",
            }
        ],
        "gold_answer_summary": "Trái pháp luật nghiêm trọng. Từ 01/07/2026, theo khoản 1 Điều 139 BLLĐ (sửa đổi bởi Luật Dân số 113/2025/QH15), lao động nữ sinh con thứ hai được nghỉ thai sản là 07 tháng (không còn 06 tháng). Do đó ở tháng thứ 7 chị Quyên vẫn đang nghỉ thai sản hợp pháp (không phải bỏ việc theo Điều 36.1.e), đồng thời công ty vi phạm điều cấm tại Điều 37.3, Điều 137.3 và nghĩa vụ bảo đảm việc làm tại Điều 140.",
        "verification_notes": "Multi-hop Temporal + Exception siêu đắt giá kết nối Luật Dân số 113/2025 (Điều 139.1 mới) với Điều 36.1.e, 37.3, 137.3, 140!",
    },
    {
        "id": "BENCH_114",
        "category": "Q4_multihop",
        "actor_role": "employer",
        "query": "Nhân viên kho có hành vi trộm cắp tài sản công ty vào ngày 10/01/2026. Đúng lúc chuẩn bị họp kỷ luật vào tháng 03/2026 thì nhân viên bị công an tạm giam để điều tra đến hết ngày 15/11/2026 mới có kết luận trả về (tổng thời gian đã qua hơn 10 tháng). Đến ngày 05/01/2027 (sau 12 tháng kể từ ngày xảy ra hành vi, nhưng chỉ mới 51 ngày sau khi kết thúc tạm giam), công ty mở cuộc họp kỷ luật đúng thủ tục và ra quyết định sa thải. Quyết định này còn trong thời hiệu không?",
        "event_date": "2026-11-15",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "LEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art123:Cl1",
            "45-2019-QH14:v2021:Art123:Cl2",
            "45-2019-QH14:v2021:Art122:Cl4:Ptb",
            "45-2019-QH14:v2021:Art125:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_DISCIPLINARY_STATUTE_LIMITATION",
                "description": "Khi hết thời gian tạm cấm xử lý kỷ luật (tạm giam theo Điều 122.4.b) mà thời hiệu 12 tháng còn lại không đủ 60 ngày (chỉ còn 56 ngày đến 10/01/2027) thì được kéo dài thời hiệu nhưng không quá 60 ngày kể từ ngày hết thời gian tạm cấm (đến 14/01/2027) -> xử lý ngày 05/01/2027 là còn thời hiệu",
                "expected_status": "SATISFIED",
                "supporting_citation": "45-2019-QH14:v2021:Art123:Cl2",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_DISCIPLINARY_PROHIBITED_PERIODS",
                "description": "Thời gian bị tạm giam thuộc Điều 122.4.b làm kích hoạt quy tắc kéo dài thời hiệu tối đa 60 ngày tại Điều 123.2",
                "expected_status": "TRIGGERED_WAIVED",
                "supporting_citation": "45-2019-QH14:v2021:Art123:Cl2",
            }
        ],
        "gold_answer_summary": "Còn trong thời hiệu (hợp pháp). Hành vi trộm cắp tài sản có thời hiệu 12 tháng (Điều 123.1). Tuy nhiên, do nhân viên bị tạm giam theo Điều 122.4.b đến hết 15/11/2026 (thời hiệu còn lại dưới 60 ngày), nên theo khoản 2 Điều 123 BLLĐ 2019 thời hiệu được kéo dài thêm nhưng tối đa không quá 60 ngày kể từ ngày hết thời gian tạm cấm (tức đến khoảng 14/01/2027). Ra quyết định ngày 05/01/2027 (ngày thứ 51) là đúng hạn.",
        "verification_notes": "Multi-hop thời hiệu + tạm cấm: Điều 122.4.b + Điều 123.1 + Điều 123.2.",
    },
    {
        "id": "BENCH_115",
        "category": "Q4_multihop",
        "actor_role": "employee",
        "query": "Anh Kiên bị công ty sa thải trái pháp luật vào tháng 02/2026 (đã làm việc 6 năm, lương 15 triệu/tháng). Tòa án tuyên hủy quyết định sa thải, buộc công ty nhận anh trở lại làm việc, trả lương 4 tháng không được làm việc và 02 tháng tiền lương bồi thường. Nhưng khi anh Kiên quay lại, vị trí Trưởng ca cũ của anh đã giải thể không còn nữa, dù anh Kiên vẫn muốn tiếp tục làm việc tại công ty. Hai bên phải giải quyết tiếp thế nào theo pháp luật?",
        "event_date": "2026-06-10",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art41:Cl1",
            "45-2019-QH14:v2021:Art41:Cl3",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ILLEGAL_EMPLOYER_OBLIGATIONS",
                "description": "Nếu không còn vị trí cũ mà NLĐ vẫn muốn làm việc thì hai bên thỏa thuận sửa đổi, bổ sung HĐLĐ; nếu sau đó NSDLĐ không muốn nhận lại và NLĐ đồng ý thì trả thêm tối thiểu 02 tháng lương + trợ cấp thôi việc",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art41:Cl1",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Theo đoạn 3 khoản 1 Điều 41 BLLĐ 2019, trường hợp không còn vị trí, công việc đã giao kết mà người lao động vẫn muốn làm việc thì hai bên phải thỏa thuận để sửa đổi, bổ sung hợp đồng lao động sang vị trí phù hợp khác (ngoài các khoản lương/BHXH những ngày không làm việc và tối thiểu 02 tháng lương). Chỉ khi NSDLĐ không muốn nhận lại VÀ NLĐ đồng ý thì mới chấm dứt kèm trợ cấp thôi việc và khoản thỏa thuận thêm tối thiểu 02 tháng lương (khoản 3 Điều 41).",
        "verification_notes": "Multi-hop các nhánh khoản 1 và khoản 3 Điều 41.",
    },
    {
        "id": "BENCH_116",
        "category": "Q4_multihop",
        "actor_role": "employee",
        "query": "Chị Hoa ký hợp đồng 12 tháng, làm được 8 tháng thì có bầu tháng thứ 4 và bác sĩ bệnh viện phụ sản xác nhận tiếp tục đứng máy sẽ gây nguy hiểm cho thai nhi. Chị gửi thông báo kèm xác nhận bệnh viện xin nghỉ ngay vào ngày 10/04/2026. Chị Hoa có bị mất quyền hưởng trợ cấp thất nghiệp (nếu trước đó đã đóng đủ 18 tháng BHTN từ công ty cũ và công ty này) và có được trợ cấp thôi việc tại công ty này không?",
        "event_date": "2026-04-10",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art35:Cl2:Ptdd",
            "45-2019-QH14:v2021:Art138:Cl1",
            "45-2019-QH14:v2021:Art46:Cl1",
            "74-2025-QH15:v2026:Art38:Cl1:Pta",
            "74-2025-QH15:v2026:Art38:Cl1:Ptb",
        ],
        "required_conditions": [
            {
                "condition_id": "C_SEVERANCE_ELIGIBILITY",
                "description": "Chỉ mới làm 8 tháng tại công ty hiện tại (< 12 tháng) nên chưa đủ điều kiện hưởng trợ cấp thôi việc tại công ty này",
                "expected_status": "VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art46:Cl1",
            },
            {
                "condition_id": "C_UNEMPLOYMENT_ELIGIBILITY",
                "description": "Đơn phương chấm dứt đúng luật theo Điều 35.2.đ & Điều 138.1, và đã đóng đủ 18 >= 12 tháng BHTN trong 24 tháng nên VẪN đủ điều kiện hưởng BHTN theo Luật 74/2025",
                "expected_status": "SATISFIED",
                "supporting_citation": "74-2025-QH15:v2026:Art38:Cl1:Pta",
            },
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_PREGNANT_DOCTOR_ADVICE",
                "description": "Lao động nữ mang thai nghỉ theo chỉ định y tế được miễn báo trước (Điều 35.2.đ + Điều 138.1), nên chấm dứt là hợp pháp",
                "expected_status": "TRIGGERED_WAIVED",
                "supporting_citation": "45-2019-QH14:v2021:Art138:Cl1",
            }
        ],
        "gold_answer_summary": "Chị Hoa nghỉ việc hợp pháp nhờ ngoại lệ miễn báo trước theo chỉ định bác sĩ (Điều 35.2.đ và Điều 138.1 BLLĐ). Về quyền lợi: (1) Trợ cấp thôi việc: KHÔNG được hưởng tại công ty hiện tại vì mới làm việc 8 tháng (chưa đủ 12 tháng theo Điều 46.1); (2) Trợ cấp thất nghiệp: VẪN ĐƯỢC hưởng theo Điều 38 Luật 74/2025 vì chấm dứt hợp pháp và đã đóng cộng dồn đủ 18 tháng BHTN trong 24 tháng (nếu nộp hồ sơ đúng hạn 03 tháng và chưa có việc sau 10 ngày làm việc).",
        "verification_notes": "Multi-hop 4 góc độ: miễn báo trước thai kỳ + không đủ 12m thôi việc + vẫn đủ 18m BHTN Luật 74/2025.",
    },
    {
        "id": "BENCH_117",
        "category": "Q4_multihop",
        "actor_role": "employer",
        "query": "Anh Minh đang trong thời gian thử việc 60 ngày cho vị trí kỹ sư (chưa ký HĐLĐ chính thức) thì có hành vi đánh nhau tại văn phòng vào ngày thứ 30. Công ty có cần phải tổ chức cuộc họp xử lý kỷ luật sa thải báo trước 05 ngày làm việc theo Điều 122 BLLĐ và Điều 70 NĐ 145/2020 không, hay được hủy bỏ hợp đồng thử việc ngay lập tức?",
        "event_date": "2026-05-06",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "LEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art27:Cl2",
            "45-2019-QH14:v2021:Art25:Cl2",
        ],
        "required_conditions": [
            {
                "condition_id": "C_PROBATION_TERMINATION",
                "description": "Đang trong thời gian thử việc hợp lệ (ngày 30/60 cho trình độ đại học), mỗi bên có quyền hủy bỏ hợp đồng thử việc ngay mà không cần báo trước, không cần quy trình kỷ luật sa thải và không phải bồi thường",
                "expected_status": "SATISFIED",
                "supporting_citation": "45-2019-QH14:v2021:Art27:Cl2",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Được hủy bỏ hợp đồng thử việc ngay lập tức (hợp pháp). Vì anh Minh đang trong thời hạn thử việc hợp lệ (30/60 ngày theo Điều 25.2), theo khoản 2 Điều 27 BLLĐ 2019 công ty có quyền hủy bỏ hợp đồng thử việc mà không cần báo trước, không phải bồi thường và không bắt buộc áp dụng quy trình họp xử lý kỷ luật sa thải (Điều 122, Điều 70 NĐ 145/2020).",
        "verification_notes": "Multi-hop phân biệt hủy hợp đồng thử việc (Điều 27.2) vs quy trình sa thải (Điều 122/70).",
    },
    {
        "id": "BENCH_118",
        "category": "Q4_multihop",
        "actor_role": "both",
        "query": "Công ty cổ phần A bán lại toàn bộ chi nhánh nhà hàng cho Công ty B vào tháng 04/2026 (chuyển nhượng quyền sở hữu tài sản). 15 nhân viên tại chi nhánh nhà hàng chuyển sang làm việc tiếp cho Công ty B, còn 05 nhân viên không bố trí được việc buộc phải chấm dứt hợp đồng. Trách nhiệm lập phương án sử dụng lao động và chi trả trợ cấp mất việc làm cho 05 nhân viên này thuộc về công ty nào và thanh toán trong bao lâu?",
        "event_date": "2026-04-20",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art43:Cl1",
            "45-2019-QH14:v2021:Art43:Cl2",
            "45-2019-QH14:v2021:Art47:Cl1",
            "45-2019-QH14:v2021:Art48:Cl1:Ptc",
        ],
        "required_conditions": [
            {
                "condition_id": "C_LABOR_UTILIZATION_PLAN",
                "description": "Công ty A (NSDLĐ trước đó) phải lập phương án sử dụng lao động theo Điều 44; cả NSDLĐ cũ và NSDLĐ kế tiếp (Công ty B) cùng chịu trách nhiệm thực hiện phương án",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art43:Cl2",
            },
            {
                "condition_id": "C_JOB_LOSS_ALLOWANCE_PAYMENT",
                "description": "05 nhân viên bị chấm dứt HĐLĐ được trả trợ cấp mất việc làm theo Điều 47; thời hạn thanh toán có thể kéo dài tối đa 30 ngày theo điểm c khoản 1 Điều 48",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art48:Cl1:Ptc",
            },
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Theo Điều 43 BLLĐ 2019: Công ty A phải lập phương án sử dụng lao động (Điều 44); cả Công ty A và Công ty B (NSDLĐ kế tiếp) có trách nhiệm cùng thực hiện phương án sử dụng lao động. Đối với 05 nhân viên bị thôi việc (làm việc >= 12 tháng), họ được hưởng trợ cấp mất việc làm theo Điều 47 (mỗi năm 1 tháng, tối thiểu 2 tháng lương). Vì thuộc trường hợp chuyển nhượng tài sản doanh nghiệp, thời hạn thanh toán được phép kéo dài nhưng tối đa không quá 30 ngày (Điều 48.1.c).",
        "verification_notes": "Multi-hop Điều 43 + Điều 44 + Điều 47 + Điều 48.1.c.",
    },
    {
        "id": "BENCH_119",
        "category": "Q4_multihop",
        "actor_role": "employee",
        "query": "Anh Phúc từng làm cho Công ty A 3 năm (có 1 năm không đóng BHTN), sau đó Công ty A sáp nhập vào Công ty B và anh chuyển tiếp sang làm cho Công ty B thêm 4 năm nữa (đóng BHTN đủ cả 4 năm). Đến tháng 05/2026 anh Phúc thỏa thuận chấm dứt hợp đồng lao động với Công ty B. Công ty B chỉ tính thời gian làm việc tại Công ty B (nên nói anh không còn thời gian chưa đóng BHTN để hưởng trợ cấp thôi việc). Công ty B tính vậy đúng hay sai?",
        "event_date": "2026-05-15",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "145-2020-ND-CP:v2021:Art08:Cl4:Pta",
            "145-2020-ND-CP:v2021:Art08:Cl4:Ptc",
            "45-2019-QH14:v2021:Art46:Cl1",
            "45-2019-QH14:v2021:Art43:Cl2",
        ],
        "required_conditions": [
            {
                "condition_id": "C_SEVERANCE_CALCULATION_TIME_AND_WAGE",
                "description": "Khi sáp nhập doanh nghiệp và chuyển tiếp NLĐ, NSDLĐ kế tiếp (Công ty B) phải tính cộng gộp cả thời gian làm việc tại Công ty A trước khi sáp nhập để tính trợ cấp thôi việc (khoản 4 Điều 8 NĐ 145/2020)",
                "expected_status": "VIOLATED",
                "supporting_citation": "145-2020-ND-CP:v2021:Art08:Cl4:Ptc",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Sai pháp luật. Theo khoản 4 Điều 8 Nghị định 145/2020/NĐ-CP, khi người lao động tiếp tục làm việc cho NSDLĐ kế tiếp sau chia, tách, hợp nhất, sáp nhập doanh nghiệp thì khi chấm dứt HĐLĐ sau này, NSDLĐ kế tiếp (Công ty B) có trách nhiệm tính trả trợ cấp thôi việc cho cả thời gian làm việc thực tế tại Công ty A trước đó (bao gồm 1 năm chưa đóng BHTN = 0,5 tháng tiền lương).",
        "verification_notes": "Multi-hop NĐ 145 Điều 8.4 + BLLĐ Điều 43 + Điều 46.",
    },
    {
        "id": "BENCH_120",
        "category": "Q4_multihop",
        "actor_role": "employee",
        "query": "Anh Bình đã ký liên tiếp 02 hợp đồng lao động với cùng một công ty: HĐ 1 thời hạn 12 tháng (lương 10 triệu), sau khi hết hạn công ty không ký tiếp ngay mà để anh làm tiếp thêm 45 ngày rồi mới đơn phương chấm dứt bằng văn bản báo trước 30 ngày (lý do không đạt KPI theo quy chế hợp lệ). Công ty báo trước 30 ngày có đủ thời hạn không?",
        "event_date": "2026-04-28",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art20:Cl2:Ptb",
            "45-2019-QH14:v2021:Art36:Cl2:Pta",
            "45-2019-QH14:v2021:Art39",
        ],
        "required_conditions": [
            {
                "condition_id": "C_CONTRACT_TYPE_CONVERSION",
                "description": "Quá 30 ngày kể từ ngày HĐ xác định thời hạn hết hạn mà không ký HĐ mới thì HĐ 12 tháng đã đương nhiên trở thành HĐLĐ không xác định thời hạn (Điều 20.2.b)",
                "expected_status": "VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art20:Cl2:Ptb",
            },
            {
                "condition_id": "C_ER_NOTICE_PERIOD",
                "description": "Do đã chuyển thành HĐ không xác định thời hạn nên công ty phải báo trước ít nhất 45 ngày, báo 30 ngày là vi phạm",
                "expected_status": "VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art36:Cl2:Pta",
            },
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Không đủ (trái pháp luật). Theo điểm b khoản 2 Điều 20 BLLĐ 2019, khi HĐ xác định thời hạn hết hạn quá 30 ngày (anh Bình làm tiếp 45 ngày) mà hai bên không ký HĐLĐ mới thì hợp đồng đó đương nhiên trở thành HĐLĐ không xác định thời hạn. Vì vậy công ty bắt buộc phải báo trước ít nhất 45 ngày theo Điều 36.2.a chứ không phải 30 ngày.",
        "verification_notes": "Multi-hop kinh điển: chuyển hóa loại hợp đồng tại Điều 20.2.b -> đổi thời hạn báo trước 30 -> 45 ngày tại Điều 36.2.a!",
    },
    {
        "id": "BENCH_121",
        "category": "Q4_multihop",
        "actor_role": "employer",
        "query": "Doanh nghiệp bị tòa án mở thủ tục phá sản và ngừng hoạt động hoàn toàn vào tháng 06/2026 nên toàn bộ hợp đồng lao động chấm dứt. Công ty hiện chỉ còn một khoản tài sản hạn chế, còn nợ tiền lương, trợ cấp thôi việc của công nhân và nợ thuế, nợ ngân hàng. Theo Bộ luật Lao động, các khoản tiền lương, BHXH, trợ cấp thôi việc của người lao động có được ưu tiên thanh toán trước không và thời hạn thanh toán tối đa bao nhiêu ngày?",
        "event_date": "2026-06-15",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art48:Cl1:Pta",
            "45-2019-QH14:v2021:Art48:Cl2",
            "45-2019-QH14:v2021:Art34:Cl7",
        ],
        "required_conditions": [
            {
                "condition_id": "C_TERMINATION_SETTLEMENT",
                "description": "Tiền lương, BHXH, BHYT, BHTN, trợ cấp thôi việc và quyền lợi khác của NLĐ được ưu tiên thanh toán khi doanh nghiệp chấm dứt hoạt động/giải thể/phá sản (Điều 48.2); thời hạn thanh toán được phép kéo dài nhưng tối đa không quá 30 ngày (Điều 48.1.a)",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art48:Cl2",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Có được ưu tiên thanh toán. Theo khoản 2 Điều 48 BLLĐ 2019, tiền lương, BHXH, BHYT, BHTN, trợ cấp thôi việc và các quyền lợi khác của NLĐ theo thỏa ước lao động tập thể, HĐLĐ được ưu tiên thanh toán trong trường hợp doanh nghiệp, hợp tác xã bị chấm dứt hoạt động, bị giải thể, phá sản. Thời hạn thanh toán trong trường hợp chấm dứt hoạt động có thể kéo dài nhưng tối đa không quá 30 ngày (Điều 48.1.a).",
        "verification_notes": "Multi-hop Điều 34.7 + Điều 48.1.a + Điều 48.2.",
    },
    {
        "id": "BENCH_122",
        "category": "Q4_multihop",
        "actor_role": "employee",
        "query": "Anh Tuấn ký HĐLĐ 24 tháng, bị công ty sa thải vào ngày 10/03/2026 do nghỉ không phép 03 ngày cộng dồn trong tháng (chưa đủ 05 ngày). Hỏi: (1) quyết định sa thải có hợp pháp không; (2) nếu anh Tuấn không muốn quay lại làm việc thì anh được yêu cầu bồi thường như thế nào; và (3) công ty có phải trả sổ BHXH cho anh không?",
        "event_date": "2026-03-10",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art125:Cl4",
            "45-2019-QH14:v2021:Art41:Cl1",
            "45-2019-QH14:v2021:Art41:Cl2",
            "45-2019-QH14:v2021:Art48:Cl3:Pta",
            "145-2020-ND-CP:v2021:Art73",
        ],
        "required_conditions": [
            {
                "condition_id": "C_DISMISSAL_GROUND",
                "description": "Tự ý bỏ việc 03 ngày cộng dồn trong tháng chưa đạt ngưỡng 05 ngày cộng dồn trong 30 ngày tại Điều 125.4 -> sa thải trái pháp luật",
                "expected_status": "VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art125:Cl4",
            },
            {
                "condition_id": "C_ILLEGAL_EMPLOYER_OBLIGATIONS",
                "description": "Sa thải trái pháp luật áp dụng nghĩa vụ bồi thường tương tự đơn phương trái pháp luật tại Điều 41 (trả lương & đóng BH những ngày không làm việc + ít nhất 02 tháng lương + trợ cấp thôi việc nếu đủ điều kiện) và hoàn tất chốt, trả sổ BHXH theo Điều 48.3.a",
                "expected_status": "VIOLATED",
                "supporting_citation": "145-2020-ND-CP:v2021:Art73",
            },
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "(1) Sa thải trái pháp luật vì mới bỏ việc 03 ngày (chưa đủ ngưỡng 05 ngày cộng dồn trong 30 ngày tại Điều 125.4); (2) Theo Điều 73 NĐ 145/2020 và Điều 41 BLLĐ, khi sa thải trái pháp luật mà anh Tuấn không muốn quay lại, công ty phải trả lương + đóng BHXH/BHYT/BHTN những ngày không làm việc + bồi thường ít nhất 02 tháng lương + trợ cấp thôi việc nếu đủ điều kiện; (3) Công ty bắt buộc hoàn tất xác nhận thời gian đóng BHXH/BHTN và trả lại giấy tờ gốc theo Điều 48.3.a.",
        "verification_notes": "Multi-hop Art125.4 + ND145 Art73 + BLLĐ Art41 + Art48.3.a.",
    },
    {
        "id": "BENCH_123",
        "category": "Q4_multihop",
        "actor_role": "employee",
        "query": "Anh Lộc ký hợp đồng 12 tháng làm việc cho công ty nước ngoài tại TP.HCM với mức lương đóng BHTN 6 tháng gần nhất là 50 triệu đồng/tháng (vùng I, giả sử lương tối thiểu vùng I là 4,96 triệu/tháng). Anh đã đóng BHTN đủ 48 tháng, chấm dứt hợp đồng đúng luật vào tháng 04/2026, nộp hồ sơ ngày 04/05/2026 và chưa tìm được việc sau 10 ngày làm việc. Hỏi anh Lộc được hưởng trợ cấp thất nghiệp mấy tháng, mức tối đa hằng tháng bị khống chế theo trần nào và bắt đầu hưởng từ ngày làm việc thứ mấy?",
        "event_date": "2026-04-20",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "74-2025-QH15:v2026:Art38:Cl1",
            "74-2025-QH15:v2026:Art39:Cl1",
            "74-2025-QH15:v2026:Art39:Cl2",
            "74-2025-QH15:v2026:Art39:Cl3",
        ],
        "required_conditions": [
            {
                "condition_id": "C_UNEMPLOYMENT_WAITING_AND_BENEFIT",
                "description": "Đóng đủ 48 tháng -> hưởng 04 tháng (36 tháng đầu = 3 tháng + thêm 12 tháng = 1 tháng); 60% của 50 triệu = 30 triệu vượt trần nên chỉ hưởng tối đa 05 lần mức lương tối thiểu vùng I (24,8 triệu/tháng); hưởng từ ngày làm việc thứ 11 kể từ ngày nộp đủ hồ sơ",
                "expected_status": "SATISFIED",
                "supporting_citation": "74-2025-QH15:v2026:Art39:Cl1",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Theo Điều 38 và Điều 39 Luật Việc làm 74/2025/QH15: (1) Thời gian hưởng: đóng đủ 48 tháng được hưởng 04 tháng (36 tháng đầu = 03 tháng, thêm 12 tháng = 01 tháng); (2) Mức hưởng: 60% × 50 triệu = 30 triệu nhưng bị khống chế trần tối đa 05 lần mức lương tối thiểu tháng theo vùng (5 × 4,96 = 24,8 triệu/tháng); (3) Thời điểm hưởng: từ ngày làm việc thứ 11 kể từ ngày nộp đủ hồ sơ.",
        "verification_notes": "Multi-hop tính mức trần, số tháng hưởng và thời điểm hưởng theo Luật 74/2025 Điều 39.1, 39.2, 39.3.",
    },
    {
        "id": "BENCH_124",
        "category": "Q4_multihop",
        "actor_role": "employer",
        "query": "Chị Lan ký hợp đồng 24 tháng, bị công ty nợ lương 40 ngày không phải do bất khả kháng nên chị gửi đơn nghỉ ngay không báo trước 30 ngày vào tháng 04/2026. Công ty cho rằng chị nghỉ không báo trước nên từ chối trả trợ cấp thôi việc (chị đã làm 2 năm gồm 2 tháng thử việc), không chốt sổ BHXH và đòi chị bồi thường 30 ngày lương. Cách xử lý của công ty có hợp pháp không?",
        "event_date": "2026-04-14",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art35:Cl2:Ptb",
            "45-2019-QH14:v2021:Art46:Cl1",
            "45-2019-QH14:v2021:Art48:Cl1",
            "45-2019-QH14:v2021:Art48:Cl3:Pta",
            "145-2020-ND-CP:v2021:Art08:Cl3:Pta",
        ],
        "required_conditions": [
            {
                "condition_id": "C_TERMINATION_SETTLEMENT",
                "description": "Chị Lan chấm dứt hợp pháp nên công ty bắt buộc trả đủ lương nợ, trả trợ cấp thôi việc cho 2 tháng thử việc (làm tròn 1/2 năm = 0,25 tháng lương) trong 14 ngày làm việc và chốt trả sổ BHXH",
                "expected_status": "VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art48:Cl3:Pta",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_EMPLOYEE_NO_NOTICE_NEEDED",
                "description": "Bị trả lương không đúng thời hạn (không phải bất khả kháng) nên chị Lan được miễn báo trước theo Điều 35.2.b -> không vi phạm và không phải bồi thường",
                "expected_status": "TRIGGERED_WAIVED",
                "supporting_citation": "45-2019-QH14:v2021:Art35:Cl2:Ptb",
            }
        ],
        "gold_answer_summary": "Trái pháp luật hoàn toàn. Vì công ty chậm lương 40 ngày không phải bất khả kháng, chị Lan có quyền nghỉ ngay không cần báo trước (Điều 35.2.b) nên không phải bồi thường. Công ty bắt buộc phải thanh toán hết lương nợ, trả trợ cấp thôi việc cho 2 tháng thử việc (làm tròn 1/2 năm = 0,25 tháng lương theo Điều 46 BLLĐ & Điều 8.3 NĐ 145/2020) trong 14 ngày làm việc và hoàn tất chốt trả sổ BHXH (Điều 48.1, 48.3).",
        "verification_notes": "Multi-hop quyền miễn báo trước Điều 35.2.b kéo theo nghĩa vụ Điều 46 + Điều 48 + NĐ 145 Điều 8.3.",
    },
    {
        "id": "BENCH_125",
        "category": "Q4_multihop",
        "actor_role": "employer",
        "query": "Anh Dũng làm việc theo hợp đồng lao động 36 tháng với vị trí trưởng phòng kỹ thuật (không thuộc nhóm người quản lý doanh nghiệp theo Luật Doanh nghiệp). Công ty muốn đơn phương chấm dứt hợp đồng do anh thường xuyên không hoàn thành công việc theo quy chế đánh giá hợp lệ. Hỏi: (1) anh Dũng có bị áp dụng mức báo trước đặc thù 120 ngày không; (2) công ty cần báo trước bao nhiêu ngày; và (3) nếu anh đang nghỉ hằng năm thì công ty xử lý thế nào?",
        "event_date": "2026-05-08",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "145-2020-ND-CP:v2021:Art07:Cl1:Ptb",
            "45-2019-QH14:v2021:Art36:Cl1:Pta",
            "45-2019-QH14:v2021:Art36:Cl2:Ptb",
            "45-2019-QH14:v2021:Art37:Cl2",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ER_NOTICE_PERIOD",
                "description": "Không thuộc người quản lý doanh nghiệp theo Luật Doanh nghiệp nên áp dụng thời hạn báo trước thông thường 30 ngày cho HĐ 36 tháng (Điều 36.2.b)",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art36:Cl2:Ptb",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_SPECIAL_OCCUPATION_NOTICE",
                "description": "Trưởng phòng không phải người quản lý doanh nghiệp theo Luật Doanh nghiệp nên không áp dụng 120 ngày tại Điều 7.1.b NĐ 145/2020",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "145-2020-ND-CP:v2021:Art07:Cl1:Ptb",
            },
            {
                "exception_id": "E_ANNUAL_OR_PERSONAL_LEAVE",
                "description": "Không được thực hiện quyền đơn phương chấm dứt trong thời gian anh Dũng đang nghỉ hằng năm (Điều 37.2) — phải chờ hết kỳ nghỉ phép",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art37:Cl2",
            },
        ],
        "gold_answer_summary": "(1) Không áp dụng 120 ngày vì trưởng phòng không thuộc 'người quản lý doanh nghiệp' theo Luật Doanh nghiệp (Điều 7.1.b NĐ 145/2020); (2) Với HĐ xác định thời hạn 36 tháng, công ty cần báo trước ít nhất 30 ngày bằng văn bản (Điều 36.2.b); (3) Nếu anh Dũng đang nghỉ hằng năm thì bị cấm thực hiện quyền đơn phương theo Điều 37.2, công ty phải chờ anh đi làm lại mới được thông báo đơn phương.",
        "verification_notes": "Multi-hop kiểm tra ranh giới Điều 7.1.b NĐ 145 + Điều 36.2.b + Điều 37.2.",
    },
    {
        "id": "BENCH_126",
        "category": "Q4_multihop",
        "actor_role": "employee",
        "query": "Anh Sơn là nhân viên hợp đồng không xác định thời hạn, tham gia đánh bạc tại nơi làm việc và bị công ty sa thải hợp pháp vào tháng 04/2026 (đã họp kỷ luật đủ thủ tục). Sau khi bị sa thải, công ty giữ lại 10 ngày tiền lương thực tế anh Sơn đã làm trong tháng 04 và giữ luôn bản chính bằng đại học của anh để phạt vi phạm kỷ luật. Công ty làm vậy đúng hay sai luật?",
        "event_date": "2026-04-22",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art127:Cl2",
            "45-2019-QH14:v2021:Art48:Cl1",
            "45-2019-QH14:v2021:Art48:Cl3:Pta",
            "45-2019-QH14:v2021:Art17:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_TERMINATION_SETTLEMENT",
                "description": "Kể cả khi bị sa thải hợp pháp, NSDLĐ vẫn bị cấm phạt tiền/cắt lương thay cho hoặc kèm xử lý kỷ luật (Điều 127.2), cấm giữ bản chính văn bằng (Điều 17.1) và phải thanh toán đủ tiền lương những ngày đã làm + trả lại giấy tờ gốc trong 14 ngày làm việc (Điều 48.1, 48.3)",
                "expected_status": "VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art48:Cl3:Pta",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Trái pháp luật. Dù sa thải hợp pháp, NSDLĐ vẫn bị nghiêm cấm dùng hình thức phạt tiền, cắt lương để xử lý kỷ luật (Điều 127.2) và cấm giữ bản chính giấy tờ tùy thân, văn bằng, chứng chỉ của NLĐ (Điều 17.1). Công ty phải thanh toán đủ 10 ngày lương anh Sơn đã làm việc và trả lại bản chính bằng đại học, chốt sổ BHXH trong 14 ngày làm việc (Điều 48.1, 48.3).",
        "verification_notes": "Multi-hop Điều 17.1 + Điều 127.2 + Điều 48.1 + Điều 48.3.a.",
    },
    {
        "id": "BENCH_127",
        "category": "Q4_multihop",
        "actor_role": "employer",
        "query": "Anh Hải là thuyền viên tàu biển Việt Nam chạy tuyến quốc tế ký hợp đồng 24 tháng và đang là thành viên ban lãnh đạo công đoàn cơ sở của công ty vận tải biển. Công ty có căn cứ theo Điều 36.1.a để đơn phương chấm dứt hợp đồng với anh Hải vào tháng 06/2026. Công ty phải đồng thời tuân thủ những điều kiện đặc biệt nào về thời hạn báo trước và thủ tục bảo vệ cán bộ công đoàn?",
        "event_date": "2026-06-12",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art36:Cl1:Pta",
            "45-2019-QH14:v2021:Art36:Cl2:Ptd",
            "145-2020-ND-CP:v2021:Art07:Cl1:Ptc",
            "145-2020-ND-CP:v2021:Art07:Cl2:Pta",
            "45-2019-QH14:v2021:Art177:Cl3",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ER_NOTICE_PERIOD",
                "description": "Thuyền viên tàu chạy tuyến quốc tế HĐ 24 tháng phải báo trước ít nhất 120 ngày (Điều 7.1.c & 7.2.a NĐ 145/2020)",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "145-2020-ND-CP:v2021:Art07:Cl2:Pta",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_SPECIAL_OCCUPATION_NOTICE",
                "description": "Áp dụng thời hạn báo trước đặc thù 120 ngày cho thuyền viên tàu hoạt động nước ngoài",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "145-2020-ND-CP:v2021:Art07:Cl1:Ptc",
            },
            {
                "exception_id": "E_UNION_REPRESENTATIVE_PROTECTION",
                "description": "Phải thỏa thuận bằng văn bản với ban lãnh đạo tổ chức đại diện NLĐ tại cơ sở; nếu không đạt thỏa thuận phải báo cáo cơ quan chuyên môn về lao động thuộc UBND cấp tỉnh và chỉ được quyết định sau 30 ngày (Điều 177.3)",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art177:Cl3",
            },
        ],
        "gold_answer_summary": "Công ty phải tuân thủ đồng thời 2 cơ chế đặc biệt: (1) Thời hạn báo trước đặc thù ít nhất 120 ngày do anh Hải là thuyền viên tàu VN hoạt động nước ngoài ký HĐ >= 12 tháng (Điều 7.1.c, 7.2.a NĐ 145/2020); (2) Thủ tục bảo vệ cán bộ công đoàn theo Điều 177.3 BLLĐ: phải thỏa thuận bằng văn bản với ban lãnh đạo tổ chức đại diện NLĐ tại cơ sở, nếu không thỏa thuận được thì báo cơ quan lao động thuộc UBND cấp tỉnh và chờ đủ 30 ngày mới được quyết định.",
        "verification_notes": "Multi-hop 2 ngoại lệ đồng thời: ngành đặc thù NĐ 145 Điều 7 + cán bộ công đoàn BLLĐ Điều 177.3.",
    },
    {
        "id": "BENCH_128",
        "category": "Q4_multihop",
        "actor_role": "both",
        "query": "Anh Trung ký hợp đồng lao động điện tử qua eContract đúng quy định vào tháng 07/2026 (có gắn ID). Đến tháng 10/2026 anh nộp đơn đơn phương chấm dứt hợp đồng lao động (HĐ 12 tháng, báo trước 30 ngày) qua hệ thống eContract nhưng sau 15 ngày anh muốn rút lại đơn xin nghỉ việc. Để hủy bỏ việc đơn phương chấm dứt hợp đồng lao động điện tử này hợp lệ, hai bên cần thỏa mãn những điều kiện gì theo BLLĐ và Nghị định 337/2025/NĐ-CP?",
        "event_date": "2026-10-15",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art38",
            "337-2025-ND-CP:v2026:Art09:Cl1",
            "337-2025-ND-CP:v2026:Art09:Cl3",
        ],
        "required_conditions": [
            {
                "condition_id": "C_CANCEL_TERMINATION",
                "description": "Phải hủy bỏ trước khi hết thời hạn báo trước 30 ngày, thông báo bằng văn bản (hoặc thông điệp dữ liệu tương đương) và bắt buộc có sự đồng ý của NSDLĐ (Điều 38 BLLĐ)",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art38",
            },
            {
                "condition_id": "C_ECONTRACT_ID_BINDING",
                "description": "Giao dịch sửa đổi/hủy thông báo chấm dứt HĐLĐ điện tử thực hiện theo Điều 9.1 (ký số, dấu thời gian, chứng thực, trừ khi có thỏa thuận khác) và gắn cùng ID của HĐLĐ gốc (Điều 9.3 NĐ 337/2025)",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "337-2025-ND-CP:v2026:Art09:Cl3",
            },
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Cần đáp ứng đồng thời: (1) Về nội dung (Điều 38 BLLĐ 2019): thực hiện trước khi hết thời hạn báo trước 30 ngày (ngày thứ 15 là kịp), có thông báo bằng văn bản/thông điệp dữ liệu và BẮT BUỘC được công ty đồng ý; (2) Về hình thức điện tử (Điều 9.1, 9.3 NĐ 337/2025/NĐ-CP): thực hiện xác thực định danh, ký số, dấu thời gian, chứng thực qua eContract (trừ khi hai bên có thỏa thuận khác) và gắn cùng ID của hợp đồng gốc để bảo đảm lịch sử giao dịch.",
        "verification_notes": "Multi-hop Điều 38 BLLĐ + Điều 9 NĐ 337/2025.",
    },
    {
        "id": "BENCH_129",
        "category": "Q4_multihop",
        "actor_role": "employee",
        "query": "Chị Vy làm việc cho công ty theo HĐLĐ không xác định thời hạn được 3 năm (có 1 tháng thử việc chưa đóng BHTN). Tháng 03/2026 chị báo trước đủ 45 ngày để đơn phương nghỉ việc, nhưng công ty không ký quyết định cho nghỉ và trì hoãn chốt sổ BHXH đến tận tháng 07/2026 (quá 4 tháng) khiến chị Vy bị quá hạn 03 tháng không nộp được hồ sơ hưởng trợ cấp thất nghiệp. Hỏi công ty đã vi phạm nghĩa vụ gì và chị Vy có còn hưởng được trợ cấp thôi việc cho 1 tháng thử việc không?",
        "event_date": "2026-03-15",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art35:Cl1:Pta",
            "45-2019-QH14:v2021:Art48:Cl1",
            "45-2019-QH14:v2021:Art48:Cl3:Pta",
            "145-2020-ND-CP:v2021:Art08:Cl3:Pta",
            "145-2020-ND-CP:v2021:Art08:Cl3:Ptc",
            "74-2025-QH15:v2026:Art38:Cl1:Ptc",
        ],
        "required_conditions": [
            {
                "condition_id": "C_TERMINATION_SETTLEMENT",
                "description": "Chị Vy báo trước đủ 45 ngày là chấm dứt hợp pháp (không cần công ty đồng ý); công ty vi phạm nghĩa vụ thanh toán trong 14 ngày làm việc và hoàn thành xác nhận BHXH/BHTN theo Điều 48.1, 48.3.a",
                "expected_status": "VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art48:Cl3:Pta",
            },
            {
                "condition_id": "C_SEVERANCE_CALCULATION_TIME_AND_WAGE",
                "description": "1 tháng thử việc chưa đóng BHTN (từ đủ 01 tháng đến dưới 06 tháng) được làm tròn thành 1/2 năm -> chị Vy được hưởng 0,25 tháng tiền lương trợ cấp thôi việc (Điều 8.3.a, 8.3.c NĐ 145/2020)",
                "expected_status": "SATISFIED",
                "supporting_citation": "145-2020-ND-CP:v2021:Art08:Cl3:Ptc",
            },
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Công ty vi phạm nghiêm trọng Điều 48 BLLĐ 2019: chị Vy đã báo trước đủ 45 ngày theo Điều 35.1.a nên quyền đơn phương chấm dứt tự phát sinh hiệu lực mà không cần công ty đồng ý; công ty phải thanh toán quyền lợi trong 14 ngày làm việc và hoàn tất xác nhận thời gian đóng BHXH/BHTN (Điều 48.3.a) để chị kịp nộp hồ sơ BHTN trong hạn 03 tháng (Điều 38.1.c Luật 74/2025). Đồng thời, chị Vy VẪN được hưởng trợ cấp thôi việc cho 01 tháng thử việc (làm tròn 1/2 năm = 0,25 tháng lương theo Điều 8.3 NĐ 145/2020).",
        "verification_notes": "Multi-hop 3 văn bản: BLLĐ Điều 35, 48 + NĐ 145 Điều 8.3 + Luật 74/2025 Điều 38.1.c.",
    },
    {
        "id": "BENCH_130",
        "category": "Q4_multihop",
        "actor_role": "employer",
        "query": "Một doanh nghiệp sử dụng dưới 10 người lao động nên không bắt buộc ban hành nội quy lao động bằng văn bản (nhưng có ghi rõ quy định kỷ luật trong hợp đồng lao động). Tháng 05/2026, một nhân viên có hành vi cố ý gây thiệt hại nghiêm trọng về tài sản (đã quy định mức thiệt hại trong hợp đồng lao động), công ty họp xử lý kỷ luật đúng trình tự có công đoàn cơ sở và ra quyết định sa thải. Quy định miễn lập nội quy bằng văn bản cho doanh nghiệp dưới 10 người có cho phép công ty xử lý kỷ luật sa thải không?",
        "event_date": "2026-05-18",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "LEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art118:Cl1",
            "45-2019-QH14:v2021:Art125:Cl2",
            "45-2019-QH14:v2021:Art127:Cl3",
            "145-2020-ND-CP:v2021:Art69:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_DISMISSAL_GROUND",
                "description": "Doanh nghiệp dưới 10 lao động không bắt buộc ban hành nội quy bằng văn bản nhưng phải thỏa thuận nội dung về kỷ luật lao động trong HĐLĐ (Điều 118.1 BLLĐ & Điều 69.1 NĐ 145/2020), thỏa mãn Điều 127.3 và Điều 125.2",
                "expected_status": "SATISFIED",
                "supporting_citation": "145-2020-ND-CP:v2021:Art69:Cl1",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Có được phép (hợp pháp). Theo khoản 1 Điều 118 BLLĐ 2019 và khoản 1 Điều 69 Nghị định 145/2020/NĐ-CP, NSDLĐ sử dụng dưới 10 lao động không bắt buộc ban hành nội quy lao động bằng văn bản nhưng phải thỏa thuận nội dung về kỷ luật lao động và trách nhiệm vật chất trong hợp đồng lao động. Khi hành vi đã được quy định rõ trong HĐLĐ (phù hợp Điều 127.3) và tuân thủ đúng thủ tục họp kỷ luật thì quyết định sa thải hợp pháp.",
        "verification_notes": "Multi-hop tinh tế: Điều 118.1 + Điều 125.2 + Điều 127.3 BLLĐ + Điều 69.1 NĐ 145/2020.",
    },
    # --- PHẦN B: 18 CÂU CỐ Ý THIẾU DỮ KIỆN (is_underspecified=True, CONDITIONAL_NEED_INFO) ---
    {
        "id": "BENCH_131",
        "category": "Q4_multihop",
        "actor_role": "employee",
        "query": "Hôm qua công ty gửi thông báo báo trước 15 ngày rồi cho tôi nghỉ việc. Công ty làm như vậy là đúng hay sai luật?",
        "event_date": "2026-05-10",
        "comparison_date": None,
        "is_underspecified": True,
        "gold_verdict": "CONDITIONAL_NEED_INFO",
        "gold_citations": [
            "45-2019-QH14:v2021:Art36:Cl1",
            "45-2019-QH14:v2021:Art36:Cl2",
            "45-2019-QH14:v2021:Art37",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ER_LEGAL_GROUND",
                "description": "Chưa rõ lý do công ty chấm dứt hợp đồng có thuộc một trong các căn cứ hợp pháp tại khoản 1 Điều 36 hay không",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art36:Cl1",
            },
            {
                "condition_id": "C_ER_NOTICE_PERIOD",
                "description": "Chưa rõ loại hợp đồng lao động (HĐ không xác định cần 45 ngày, HĐ 12-36 tháng cần 30 ngày, HĐ <12 tháng chỉ cần 3 ngày làm việc, hoặc ngành đặc thù 120 ngày / giúp việc gia đình 15 ngày)",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art36:Cl2",
            },
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_MATERNITY_AND_CHILD_UNDER_12M",
                "description": "Chưa rõ NLĐ có thuộc các trường hợp cấm đơn phương chấm dứt tại Điều 37 (ốm đau, nghỉ phép, mang thai, nuôi con dưới 12 tháng tuổi) hay được miễn báo trước theo Điều 36.3 không",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art37",
            }
        ],
        "gold_answer_summary": "Chưa đủ thông tin để kết luận đúng hay sai luật. Cần làm rõ tối thiểu 3 dữ kiện: (1) Loại hợp đồng lao động và công việc có thuộc ngành đặc thù hay không (nếu HĐ <12 tháng thì báo trước 15 ngày là đủ, nhưng nếu HĐ 12–36 tháng hay không xác định thì thiếu ngày); (2) Lý do chấm dứt có thuộc Điều 36.1 hay không (hoặc thuộc diện miễn báo trước Điều 36.3); (3) NLĐ có thuộc diện cấm đơn phương chấm dứt tại Điều 37 không.",
        "verification_notes": "Câu thiếu dữ kiện kinh điển (thiếu loại HĐ + lý do + ngoại lệ bảo vệ).",
    },
    {
        "id": "BENCH_132",
        "category": "Q4_multihop",
        "actor_role": "employee",
        "query": "Tôi gửi đơn xin nghỉ việc báo trước đúng 30 ngày vào tháng 06/2026 rồi nghỉ. Như vậy tôi có nghỉ đúng luật và có phải bồi thường gì cho công ty không?",
        "event_date": "2026-06-15",
        "comparison_date": None,
        "is_underspecified": True,
        "gold_verdict": "CONDITIONAL_NEED_INFO",
        "gold_citations": [
            "45-2019-QH14:v2021:Art35:Cl1",
            "45-2019-QH14:v2021:Art35:Cl2",
            "145-2020-ND-CP:v2021:Art07:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_EE_UNILATERAL_GROUND_AND_NOTICE",
                "description": "Chưa rõ loại hợp đồng lao động (nếu HĐ 12-36 tháng hoặc <12 tháng thì 30 ngày là đủ; nếu HĐ không xác định thời hạn cần 45 ngày)",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art35:Cl1",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_SPECIAL_OCCUPATION_NOTICE",
                "description": "Chưa rõ công việc có thuộc ngành nghề đặc thù (tổ lái, quản lý doanh nghiệp, thuyền viên) đòi hỏi báo trước 120 ngày hay không",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "145-2020-ND-CP:v2021:Art07:Cl1",
            },
            {
                "exception_id": "E_EMPLOYEE_NO_NOTICE_NEEDED",
                "description": "Chưa rõ có thuộc 7 trường hợp được miễn báo trước tại khoản 2 Điều 35 hay không",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art35:Cl2",
            },
        ],
        "gold_answer_summary": "Chưa đủ thông tin để kết luận chắc chắn. Nếu bạn ký HĐ xác định thời hạn 12–36 tháng (hoặc <12 tháng) và không làm ngành đặc thù thì báo trước 30 ngày là đúng luật. Ngược lại, nếu ký HĐ không xác định thời hạn (cần 45 ngày) hoặc làm ngành đặc thù theo Điều 7 NĐ 145/2020 (cần 120 ngày) và không thuộc diện miễn báo trước Điều 35.2 thì sẽ bị coi là đơn phương trái luật.",
        "verification_notes": "Thiếu loại hợp đồng + ngành nghề đặc thù + ngoại lệ Điều 35.2.",
    },
    {
        "id": "BENCH_133",
        "category": "Q4_multihop",
        "actor_role": "employer",
        "query": "Nhân viên kinh doanh của công ty tôi liên tục không đạt doanh số 2 tháng gần đây. Công ty báo trước 45 ngày bằng văn bản để cho nhân viên này nghỉ việc vào tháng 04/2026 thì có đúng luật không?",
        "event_date": "2026-04-12",
        "comparison_date": None,
        "is_underspecified": True,
        "gold_verdict": "CONDITIONAL_NEED_INFO",
        "gold_citations": [
            "45-2019-QH14:v2021:Art36:Cl1:Pta",
            "45-2019-QH14:v2021:Art37",
            "45-2019-QH14:v2021:Art177:Cl3",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ER_LEGAL_GROUND",
                "description": "Chưa rõ công ty đã ban hành Quy chế đánh giá mức độ hoàn thành công việc hợp lệ (có tham khảo ý kiến tổ chức đại diện NLĐ nếu có) và quy định rõ mức không đạt 2 tháng là 'thường xuyên không hoàn thành công việc' hay chưa",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art36:Cl1:Pta",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_MATERNITY_AND_CHILD_UNDER_12M",
                "description": "Chưa rõ nhân viên có đang ốm đau, nghỉ phép, mang thai, nuôi con dưới 12 tháng tuổi (Điều 37) hoặc là thành viên ban lãnh đạo công đoàn cơ sở (Điều 177.3) hay không",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art37",
            }
        ],
        "gold_answer_summary": "Chưa đủ dữ kiện để kết luận hợp pháp. Công ty cần xác minh thêm: (1) Đã ban hành hợp lệ Quy chế đánh giá mức độ hoàn thành công việc (có tham khảo ý kiến tổ chức đại diện NLĐ tại cơ sở nếu có) và chứng minh nhân viên không đạt đúng theo tiêu chí đó chưa (Điều 36.1.a); (2) Nhân viên có rơi vào các trường hợp cấm đơn phương chấm dứt tại Điều 37 hoặc là cán bộ công đoàn tại Điều 177.3 hay không; (3) Có thuộc chức danh quản lý doanh nghiệp cần báo trước 120 ngày không.",
        "verification_notes": "Thiếu Quy chế đánh giá (Điều 36.1.a) và tình trạng bảo vệ (Điều 37, 177.3).",
    },
    {
        "id": "BENCH_134",
        "category": "Q4_multihop",
        "actor_role": "employer",
        "query": "Một công nhân tự ý nghỉ làm không xin phép suốt 05 ngày liên tiếp trong tháng 05/2026. Công ty tôi có thể ra quyết định chấm dứt hợp đồng lao động ngay lập tức không báo trước được không?",
        "event_date": "2026-05-15",
        "comparison_date": None,
        "is_underspecified": True,
        "gold_verdict": "CONDITIONAL_NEED_INFO",
        "gold_citations": [
            "45-2019-QH14:v2021:Art36:Cl1:Pte",
            "45-2019-QH14:v2021:Art36:Cl3",
            "45-2019-QH14:v2021:Art125:Cl4",
            "45-2019-QH14:v2021:Art37",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ER_LEGAL_GROUND",
                "description": "Chưa rõ 05 ngày liên tiếp đó có phải là '05 ngày LÀM VIỆC liên tục' hay có dính ngày nghỉ hằng tuần/lễ, và chưa rõ người lao động có 'lý do chính đáng' (như thiên tai, bản thân/thân nhân bị ốm có xác nhận y tế theo Điều 125.4) hay không",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art36:Cl1:Pte",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_MATERNITY_AND_CHILD_UNDER_12M",
                "description": "Chưa rõ công nhân có đang thuộc diện cấm đơn phương chấm dứt tại Điều 37 (VD đang mang thai, nuôi con dưới 12 tháng tuổi) hoặc là cán bộ công đoàn theo Điều 177.3 hay không",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art37",
            }
        ],
        "gold_answer_summary": "Chưa thể khẳng định ngay. Để đơn phương chấm dứt không cần báo trước theo điểm e khoản 1 và khoản 3 Điều 36, công ty cần kiểm chứng 3 điểm đang thiếu: (1) 05 ngày đó phải là 05 ngày LÀM VIỆC liên tục (không tính ngày nghỉ hằng tuần/lễ); (2) Công nhân không có lý do chính đáng theo Điều 125.4 (ốm đau có xác nhận bệnh viện, thiên tai, hỏa hoạn...); (3) Không rơi vào điều cấm tại Điều 37 hoặc Điều 177.3.",
        "verification_notes": "Cực kỳ thực tế: '5 ngày liên tiếp' (dương lịch) khác '5 ngày làm việc liên tục', lại thiếu kiểm tra lý do chính đáng & Điều 37!",
    },
    {
        "id": "BENCH_135",
        "category": "Q4_multihop",
        "actor_role": "employee",
        "query": "Tôi làm việc cho công ty đã 5 năm và vừa xin nghỉ việc đúng luật vào tháng 04/2026. Công ty có phải trả trợ cấp thôi việc cho tôi không?",
        "event_date": "2026-04-20",
        "comparison_date": None,
        "is_underspecified": True,
        "gold_verdict": "CONDITIONAL_NEED_INFO",
        "gold_citations": [
            "45-2019-QH14:v2021:Art46:Cl1",
            "45-2019-QH14:v2021:Art46:Cl2",
            "145-2020-ND-CP:v2021:Art08:Cl1:Pta",
            "145-2020-ND-CP:v2021:Art08:Cl3",
        ],
        "required_conditions": [
            {
                "condition_id": "C_SEVERANCE_CALCULATION_TIME_AND_WAGE",
                "description": "Chưa rõ trong 5 năm làm việc có khoảng thời gian nào KHÔNG tham gia bảo hiểm thất nghiệp (như thời gian thử việc, nghỉ thai sản, nghỉ ốm dài ngày...) hay đã đóng BHTN đủ 100% thời gian",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "145-2020-ND-CP:v2021:Art08:Cl3",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_SEVERANCE_EXCLUSIONS",
                "description": "Chưa rõ người lao động đã đủ điều kiện hưởng lương hưu theo Điều 169 hay chưa (nếu đủ điều kiện lương hưu sẽ không được hưởng trợ cấp thôi việc)",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "145-2020-ND-CP:v2021:Art08:Cl1:Pta",
            }
        ],
        "gold_answer_summary": "Chưa đủ thông tin để xác định số tiền hay việc có được nhận hay không. Dù đã làm >= 12 tháng và nghỉ đúng luật, cần làm rõ thêm 2 dữ kiện: (1) Bạn đã đủ điều kiện hưởng lương hưu theo Điều 169 chưa (nếu đủ sẽ bị loại trừ theo Điều 46.1 & Điều 8.1.a NĐ 145/2020); (2) Trong 5 năm đó có thời gian nào chưa đóng BHTN (thử việc, nghỉ thai sản...) hay không — nếu toàn bộ 5 năm đều đóng BHTN thì thời gian tính trợ cấp thôi việc bằng 0.",
        "verification_notes": "Thiếu dữ kiện thời gian chưa đóng BHTN và điều kiện lương hưu.",
    },
    {
        "id": "BENCH_136",
        "category": "Q4_multihop",
        "actor_role": "employee",
        "query": "Tôi vừa chấm dứt hợp đồng lao động với công ty vào tháng 03/2026 và trước đó đã đóng bảo hiểm thất nghiệp tổng cộng 15 tháng. Tôi có chắc chắn được hưởng trợ cấp thất nghiệp không?",
        "event_date": "2026-03-20",
        "comparison_date": None,
        "is_underspecified": True,
        "gold_verdict": "CONDITIONAL_NEED_INFO",
        "gold_citations": [
            "74-2025-QH15:v2026:Art38:Cl1:Pta",
            "74-2025-QH15:v2026:Art38:Cl1:Ptb",
            "74-2025-QH15:v2026:Art38:Cl1:Ptc",
            "74-2025-QH15:v2026:Art38:Cl1:Ptd",
        ],
        "required_conditions": [
            {
                "condition_id": "C_UNEMPLOYMENT_CONTRIBUTION_AND_FILING",
                "description": "Chưa rõ 15 tháng đóng BHTN có nằm trong khung 24 tháng (hoặc 36 tháng với HĐ 1-<12 tháng) trước khi chấm dứt không, và có nộp đủ hồ sơ trong 03 tháng không",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "74-2025-QH15:v2026:Art38:Cl1:Ptb",
            },
            {
                "condition_id": "C_UNEMPLOYMENT_WAITING_AND_BENEFIT",
                "description": "Chưa rõ sau 10 ngày làm việc kể từ ngày nộp hồ sơ bạn có rơi vào trường hợp tìm được việc làm mới hoặc không thuộc diện hưởng theo Điều 38.1.d không",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "74-2025-QH15:v2026:Art38:Cl1:Ptd",
            },
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_UNEMPLOYMENT_EXCLUSIONS",
                "description": "Chưa rõ hình thức chấm dứt có phải NLĐ đơn phương trái pháp luật không và bạn đã đủ điều kiện hưởng lương hưu hay chưa (Điều 38.1.a Luật 74/2025)",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "74-2025-QH15:v2026:Art38:Cl1:Pta",
            }
        ],
        "gold_answer_summary": "Chưa thể khẳng định chắc chắn. Theo Điều 38 Luật Việc làm 74/2025/QH15, cần kiểm tra thêm 4 dữ kiện đang thiếu: (1) Lý do chấm dứt không phải NLĐ đơn phương trái luật và bạn chưa đủ điều kiện hưởng lương hưu; (2) Ít nhất 12/15 tháng đóng BHTN phải rơi vào vòng 24 tháng gần nhất (hoặc 36 tháng với HĐ 1–<12 tháng); (3) Nộp đủ hồ sơ trong hạn 03 tháng; (4) Chưa có việc làm và không thuộc diện loại trừ sau 10 ngày làm việc kể từ ngày nộp hồ sơ.",
        "verification_notes": "Thiếu khung 24/36 tháng, lý do chấm dứt, điều kiện lương hưu và hạn nộp hồ sơ.",
    },
    {
        "id": "BENCH_137",
        "category": "Q4_multihop",
        "actor_role": "employer",
        "query": "Một nhân viên của tôi bị ốm phải nghỉ điều trị liên tục đã 07 tháng chưa khỏi. Tháng 05/2026 công ty tôi có quyền đơn phương chấm dứt hợp đồng lao động với nhân viên này không?",
        "event_date": "2026-05-12",
        "comparison_date": None,
        "is_underspecified": True,
        "gold_verdict": "CONDITIONAL_NEED_INFO",
        "gold_citations": [
            "45-2019-QH14:v2021:Art36:Cl1:Ptb",
            "45-2019-QH14:v2021:Art36:Cl2:Ptc",
            "45-2019-QH14:v2021:Art37:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ER_LEGAL_GROUND",
                "description": "Chưa rõ loại hợp đồng lao động của nhân viên: nếu HĐ xác định thời hạn 12-36 tháng (ngưỡng 06 tháng) hoặc <12 tháng (quá nửa thời hạn) thì 07 tháng là đủ căn cứ; nếu HĐ không xác định thời hạn (ngưỡng 12 tháng) thì 07 tháng là CHƯA đủ và bị cấm theo Điều 37.1",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art36:Cl1:Ptb",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_ILLNESS_ACCIDENT_TREATMENT",
                "description": "Tùy loại HĐ mà ngoại lệ cấm tại Điều 37.1 có bị kích hoạt hay không; đồng thời cần kiểm tra thêm nhân viên có đang mang thai/nuôi con <12 tháng tuổi (Điều 37.3) hay là cán bộ công đoàn (Điều 177.3) không",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art37:Cl1",
            }
        ],
        "gold_answer_summary": "Chưa đủ thông tin vì thiếu loại hợp đồng lao động. Theo Điều 36.1.b và Điều 37.1 BLLĐ 2019: nếu là HĐ xác định thời hạn 12–36 tháng (ngưỡng 06 tháng) thì điều trị 07 tháng chưa hồi phục đã đủ căn cứ đơn phương (báo trước 03 ngày làm việc); nhưng nếu là HĐ không xác định thời hạn (ngưỡng 12 tháng) thì 07 tháng chưa đủ căn cứ và bị cấm chấm dứt. Ngoài ra cần kiểm tra các trường hợp bảo vệ khác tại Điều 37.3 và Điều 177.3.",
        "verification_notes": "Con số 7 tháng nằm đúng giữa 6 tháng và 12 tháng -> thiếu loại HĐ sẽ đổi ngược kết luận LEGAL vs ILLEGAL!",
    },
    {
        "id": "BENCH_138",
        "category": "Q4_multihop",
        "actor_role": "employer",
        "query": "Công ty phát hiện một nhân viên tiết lộ bí mật kinh doanh cho đối thủ cạnh tranh. Công ty đã tổ chức họp kỷ luật báo trước 05 ngày làm việc có mặt công đoàn cơ sở và ra quyết định sa thải. Quyết định sa thải này có chắc chắn hợp pháp không?",
        "event_date": "2026-06-04",
        "comparison_date": None,
        "is_underspecified": True,
        "gold_verdict": "CONDITIONAL_NEED_INFO",
        "gold_citations": [
            "45-2019-QH14:v2021:Art125:Cl2",
            "45-2019-QH14:v2021:Art123:Cl1",
            "45-2019-QH14:v2021:Art122:Cl4",
            "45-2019-QH14:v2021:Art177:Cl3",
        ],
        "required_conditions": [
            {
                "condition_id": "C_DISMISSAL_GROUND",
                "description": "Chưa rõ hành vi/danh mục bí mật kinh doanh có được quy định trong Nội quy lao động (hoặc HĐLĐ nếu <10 lao động) và có chứng cứ chứng minh lỗi của NLĐ hay chưa",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art125:Cl2",
            },
            {
                "condition_id": "C_DISCIPLINARY_STATUTE_LIMITATION",
                "description": "Chưa rõ thời điểm xảy ra hành vi vi phạm còn trong thời hiệu 12 tháng hay không (Điều 123.1)",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art123:Cl1",
            },
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_DISCIPLINARY_PROHIBITED_PERIODS",
                "description": "Chưa rõ nhân viên có đang rơi vào 4 trường hợp tạm cấm xử lý kỷ luật tại Điều 122.4 (ốm đau, tạm giam, chờ điều tra, mang thai/nuôi con <12 tháng) hoặc là cán bộ công đoàn (Điều 177.3) không",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art122:Cl4",
            }
        ],
        "gold_answer_summary": "Chưa đủ dữ kiện để khẳng định chắc chắn hợp pháp. Cần kiểm chứng thêm 4 yếu tố: (1) Danh mục bí mật kinh doanh và chế tài sa thải có được quy định trong Nội quy lao động (Điều 125.2, 127.3) kèm chứng cứ chứng minh lỗi; (2) Còn trong thời hiệu 12 tháng kể từ ngày xảy ra hành vi (Điều 123.1); (3) Không rơi vào thời gian tạm cấm xử lý kỷ luật (Điều 122.4); (4) Không phải thành viên ban lãnh đạo tổ chức đại diện NLĐ (Điều 177.3) và người ký quyết định đúng thẩm quyền.",
        "verification_notes": "Thiếu Nội quy lao động, thời hiệu 12 tháng và điều cấm Điều 122.4.",
    },
    {
        "id": "BENCH_139",
        "category": "Q4_multihop",
        "actor_role": "employer",
        "query": "Doanh nghiệp tôi vừa phải cho 20 công nhân nghỉ việc do suy giảm đơn hàng kinh tế vào tháng 05/2026 và đã trả trợ cấp mất việc làm cho từng người. Doanh nghiệp đã tuân thủ đầy đủ quy định pháp luật chưa?",
        "event_date": "2026-05-20",
        "comparison_date": None,
        "is_underspecified": True,
        "gold_verdict": "CONDITIONAL_NEED_INFO",
        "gold_citations": [
            "45-2019-QH14:v2021:Art42:Cl2",
            "45-2019-QH14:v2021:Art42:Cl6",
            "45-2019-QH14:v2021:Art44:Cl1",
            "45-2019-QH14:v2021:Art47:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_RESTRUCTURING_GROUND",
                "description": "Chưa rõ tình trạng suy giảm đơn hàng có thuộc 'lý do kinh tế' (khủng hoảng/suy thoái kinh tế hoặc thực hiện chính sách Nhà nước) theo khoản 2 Điều 42 hay không",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art42:Cl2",
            },
            {
                "condition_id": "C_LABOR_UTILIZATION_PLAN",
                "description": "Chưa rõ doanh nghiệp đã xây dựng Phương án sử dụng lao động đầy đủ nội dung theo Điều 44 chưa",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art44:Cl1",
            },
            {
                "condition_id": "C_RESTRUCTURING_CONSULTATION_AND_NOTICE",
                "description": "Chưa rõ đã trao đổi ý kiến với tổ chức đại diện NLĐ tại cơ sở và thông báo trước 30 ngày cho UBND cấp tỉnh và NLĐ theo Điều 42.6 chưa",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art42:Cl6",
            },
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Chưa đủ thông tin để xác nhận đã tuân thủ đầy đủ. Ngoài việc chi trả trợ cấp mất việc làm (tối thiểu 2 tháng lương cho người làm >= 12 tháng), cần xác minh: (1) Suy giảm đơn hàng có đáp ứng căn cứ lý do kinh tế theo Điều 42.2 không; (2) Đã xây dựng và thông báo công khai Phương án sử dụng lao động theo Điều 44 chưa; (3) Đã trao đổi ý kiến với tổ chức đại diện NLĐ tại cơ sở và thông báo trước 30 ngày cho UBND cấp tỉnh và NLĐ theo Điều 42.6 chưa.",
        "verification_notes": "Thiếu căn cứ Điều 42.2 + Phương án Điều 44 + Báo trước 30 ngày UBND cấp tỉnh.",
    },
    {
        "id": "BENCH_140",
        "category": "Q4_multihop",
        "actor_role": "employee",
        "query": "Tôi đang mang thai và muốn xin nghỉ việc ngay lập tức vào tháng 04/2026 mà không cần chờ hết thời hạn báo trước 45 ngày. Tôi làm vậy có bị coi là nghỉ việc trái luật không?",
        "event_date": "2026-04-16",
        "comparison_date": None,
        "is_underspecified": True,
        "gold_verdict": "CONDITIONAL_NEED_INFO",
        "gold_citations": [
            "45-2019-QH14:v2021:Art35:Cl2:Ptdd",
            "45-2019-QH14:v2021:Art138:Cl1",
            "45-2019-QH14:v2021:Art35:Cl1:Pta",
        ],
        "required_conditions": [
            {
                "condition_id": "C_EE_UNILATERAL_GROUND_AND_NOTICE",
                "description": "Chưa rõ bạn đã có giấy xác nhận của cơ sở khám bệnh, chữa bệnh có thẩm quyền về việc tiếp tục làm việc sẽ ảnh hưởng xấu tới thai nhi và gửi thông báo kèm xác nhận đó cho công ty hay chưa (Điều 138.1)",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art138:Cl1",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_PREGNANT_DOCTOR_ADVICE",
                "description": "Chỉ được miễn báo trước 45 ngày nếu có xác nhận y tế có thẩm quyền theo Điều 138.1 (hoặc thuộc trường hợp khác tại Điều 35.2); nếu chỉ mang thai bình thường mà không có chỉ định bác sĩ thì vẫn phải báo trước 45 ngày",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art35:Cl2:Ptdd",
            }
        ],
        "gold_answer_summary": "Chưa đủ thông tin. Mang thai không tự động được miễn thời hạn báo trước. Bạn chỉ được quyền nghỉ ngay không cần báo trước 45 ngày nếu có xác nhận của cơ sở khám bệnh, chữa bệnh có thẩm quyền về việc tiếp tục làm việc sẽ ảnh hưởng xấu tới thai nhi và thông báo kèm giấy xác nhận đó cho NSDLĐ (Điều 35.2.đ, Điều 138.1) hoặc thuộc các trường hợp khác tại Điều 35.2. Nếu không có xác nhận y tế, nghỉ ngay sẽ bị coi là đơn phương trái luật.",
        "verification_notes": "Thiếu điều kiện giấy xác nhận y tế có thẩm quyền theo Điều 138.1.",
    },
    {
        "id": "BENCH_141",
        "category": "Q4_multihop",
        "actor_role": "both",
        "query": "Công ty và người lao động đã ký chấm dứt hợp đồng lao động thông qua thông điệp dữ liệu vào tháng 08/2026. Văn bản chấm dứt điện tử này có giá trị pháp lý theo Nghị định 337/2025/NĐ-CP không?",
        "event_date": "2026-08-25",
        "comparison_date": None,
        "is_underspecified": True,
        "gold_verdict": "CONDITIONAL_NEED_INFO",
        "gold_citations": [
            "337-2025-ND-CP:v2026:Art09:Cl1",
            "337-2025-ND-CP:v2026:Art09:Cl2",
            "337-2025-ND-CP:v2026:Art09:Cl3",
            "337-2025-ND-CP:v2026:Art06:Cl4",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ECONTRACT_TERMINATION_PROCEDURE",
                "description": "Chưa rõ hợp đồng gốc là HĐLĐ điện tử hay văn bản giấy (nếu bản giấy phải chuyển đổi theo Điều 8.1 trước), và chưa rõ thông điệp chấm dứt đã được xác thực định danh, ký số, gắn dấu thời gian và chứng thực bởi Nhà cung cấp eContract đủ điều kiện hay chưa",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "337-2025-ND-CP:v2026:Art09:Cl1",
            },
            {
                "condition_id": "C_ECONTRACT_ID_BINDING",
                "description": "Chưa rõ thông báo chấm dứt điện tử đã được gắn cùng mã định danh ID của hợp đồng gốc hay chưa (Điều 9.3)",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "337-2025-ND-CP:v2026:Art09:Cl3",
            },
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_ELECTRONIC_FROM_PAPER_CONVERSION",
                "description": "Chưa rõ hợp đồng ban đầu có phải văn bản giấy cần chuyển đổi sang HĐLĐ điện tử theo Điều 8.1 trước khi chấm dứt không",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "337-2025-ND-CP:v2026:Art09:Cl2",
            }
        ],
        "gold_answer_summary": "Chưa đủ thông tin để xác định tính hợp lệ. Cần làm rõ 3 yếu tố theo Điều 6, 8, 9 Nghị định 337/2025/NĐ-CP: (1) Hợp đồng gốc là điện tử hay bản giấy (nếu bản giấy phải chuyển đổi sang HĐ điện tử ký số và gắn ID theo Điều 8.1 trước); (2) Việc ký chấm dứt có thực hiện qua Nhà cung cấp eContract đủ điều kiện kèm xác thực định danh, ký số, dấu thời gian và chứng thực thông điệp dữ liệu không (hoặc hai bên có thỏa thuận khác); (3) Thông báo chấm dứt đã gắn cùng ID của hợp đồng gốc chưa.",
        "verification_notes": "Thiếu dữ kiện loại HĐ gốc (giấy vs điện tử), chữ ký số/chứng thực eContract và gắn ID.",
    },
    {
        "id": "BENCH_142",
        "category": "Q4_multihop",
        "actor_role": "employee",
        "query": "Tôi là lao động nữ sinh con vào tháng 07/2026 và nghỉ thai sản đến tháng thứ 7. Công ty yêu cầu tôi quay lại đi làm sau 06 tháng, nếu không sẽ cắt hợp đồng. Công ty yêu cầu vậy là đúng hay sai luật?",
        "event_date": "2026-07-20",
        "comparison_date": None,
        "is_underspecified": True,
        "gold_verdict": "CONDITIONAL_NEED_INFO",
        "gold_citations": [
            "45-2019-QH14:v2026-07:Art139:Cl1",
            "45-2019-QH14:v2021:Art37:Cl3",
            "45-2019-QH14:v2021:Art137:Cl3",
        ],
        "required_conditions": [
            {
                "condition_id": "C_MATERNITY_LEAVE_DURATION",
                "description": "Chưa rõ đây là sinh con thứ nhất (nghỉ 06 tháng), sinh con thứ hai (nghỉ 07 tháng theo khoản 1 Điều 139 sửa đổi hiệu lực 01/07/2026), hay sinh đôi trở lên (thêm 01 tháng mỗi con từ con thứ hai)",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2026-07:Art139:Cl1",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_MATERNITY_AND_CHILD_UNDER_12M",
                "description": "Dù thời gian nghỉ thai sản là 6 hay 7 tháng, khi con mới 6–7 tháng tuổi (<12 tháng tuổi) thì công ty VẪN bị cấm tuyệt đối đơn phương chấm dứt hợp đồng lao động theo Điều 37.3 và Điều 137.3",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art37:Cl3",
            }
        ],
        "gold_answer_summary": "Cần làm rõ thêm số lần sinh/số con để xác định thời gian nghỉ thai sản, đồng thời lưu ý quyền cấm chấm dứt hợp đồng: Từ 01/07/2026 theo Điều 139.1 sửa đổi (Luật Dân số 113/2025), nếu sinh con thứ hai thì bạn được nghỉ 07 tháng (hoặc sinh đôi trở lên cộng thêm 01 tháng/con), nên yêu cầu đi làm sau 06 tháng là sai; còn nếu sinh con thứ nhất thì nghỉ thai sản 06 tháng (muốn nghỉ thêm phải thỏa thuận nghỉ không lương theo Điều 139.3). Tuy nhiên, trong MỌI trường hợp khi đang nuôi con dưới 12 tháng tuổi, công ty bị cấm đơn phương chấm dứt HĐLĐ theo Điều 37.3.",
        "verification_notes": "Siêu tinh tế: thiếu dữ kiện con thứ nhất vs con thứ hai (Điều 139.1 v2026-07) kết hợp phân tích ngoại lệ Điều 37.3!",
    },
    {
        "id": "BENCH_143",
        "category": "Q4_multihop",
        "actor_role": "employer",
        "query": "Công ty tôi chậm thanh toán tiền lương và trợ cấp thôi việc cho một nhân viên đến ngày thứ 22 sau khi chấm dứt hợp đồng lao động. Công ty tôi có vi phạm thời hạn thanh toán không?",
        "event_date": "2026-05-05",
        "comparison_date": None,
        "is_underspecified": True,
        "gold_verdict": "CONDITIONAL_NEED_INFO",
        "gold_citations": [
            "45-2019-QH14:v2021:Art48:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_TERMINATION_SETTLEMENT",
                "description": "Chưa rõ công ty có thuộc 04 trường hợp đặc biệt được kéo dài tối đa 30 ngày tại khoản 1 Điều 48 (chấm dứt hoạt động; thay đổi cơ cấu/kinh tế; chia/tách/sáp nhập; thiên tai/dịch bệnh) hay không, và 'ngày thứ 22' là ngày dương lịch hay ngày làm việc",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art48:Cl1",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Chưa đủ thông tin để kết luận. Theo khoản 1 Điều 48 BLLĐ 2019, hạn chuẩn là 14 ngày làm việc (khoảng 18–20 ngày dương lịch), chỉ được kéo dài tối đa 30 ngày trong 4 trường hợp đặc biệt (chấm dứt hoạt động; thay đổi cơ cấu/công nghệ/kinh tế; chia/tách/hợp nhất/sáp nhập; thiên tai/hỏa hoạn/dịch bệnh nguy hiểm). Cần làm rõ công ty có thuộc 1 trong 4 trường hợp này không và mốc '22 ngày' tính theo ngày làm việc hay ngày dương lịch.",
        "verification_notes": "Thiếu điều kiện 4 trường hợp đặc biệt + đơn vị ngày làm việc vs ngày dương lịch tại Điều 48.1.",
    },
    {
        "id": "BENCH_144",
        "category": "Q4_multihop",
        "actor_role": "employee",
        "query": "Công ty không trả lương cho tôi đúng ngày hẹn trong hợp đồng nên tôi nghỉ việc ngay lập tức không báo trước vào tháng 04/2026. Tôi có chắc chắn không bị coi là đơn phương chấm dứt trái pháp luật không?",
        "event_date": "2026-04-18",
        "comparison_date": None,
        "is_underspecified": True,
        "gold_verdict": "CONDITIONAL_NEED_INFO",
        "gold_citations": [
            "45-2019-QH14:v2021:Art35:Cl2:Ptb",
            "45-2019-QH14:v2021:Art97:Cl4",
        ],
        "required_conditions": [
            {
                "condition_id": "C_EE_UNILATERAL_GROUND_AND_NOTICE",
                "description": "Chưa rõ việc công ty chậm trả lương có phải do 'lý do bất khả kháng' đã tìm mọi biện pháp khắc phục nhưng không trả đúng hạn và chưa quá 30 ngày theo khoản 4 Điều 97 hay không",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art97:Cl4",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_EMPLOYEE_NO_NOTICE_NEEDED",
                "description": "Điểm b khoản 2 Điều 35 ghi rõ 'trừ trường hợp quy định tại khoản 4 Điều 97 của Bộ luật này' — nếu chậm lương do bất khả kháng dưới 30 ngày thì chưa được miễn báo trước",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art35:Cl2:Ptb",
            }
        ],
        "gold_answer_summary": "Chưa thể khẳng định tuyệt đối. Điểm b khoản 2 Điều 35 cho phép NLĐ nghỉ ngay khi trả lương không đúng thời hạn, NHƯNG có ngoại lệ 'trừ trường hợp quy định tại khoản 4 Điều 97' (chậm trả do lý do bất khả kháng mà NSDLĐ đã tìm mọi biện pháp khắc phục nhưng không được chậm quá 30 ngày). Cần làm rõ nguyên nhân chậm lương có phải bất khả kháng và đã quá 30 ngày hay chưa.",
        "verification_notes": "Ngoại lệ của ngoại lệ: Điều 35.2.b loại trừ Điều 97.4 (bất khả kháng <= 30 ngày)!",
    },
    {
        "id": "BENCH_145",
        "category": "Q4_multihop",
        "actor_role": "employer",
        "query": "Hợp đồng lao động xác định thời hạn của một nhân viên vừa hết hạn vào ngày 30/05/2026 và công ty tôi không muốn ký tiếp nữa. Công ty chỉ cần gửi thông báo chấm dứt hợp đồng là xong đúng không?",
        "event_date": "2026-05-30",
        "comparison_date": None,
        "is_underspecified": True,
        "gold_verdict": "CONDITIONAL_NEED_INFO",
        "gold_citations": [
            "45-2019-QH14:v2021:Art34:Cl1",
            "45-2019-QH14:v2021:Art45:Cl1",
            "45-2019-QH14:v2021:Art177:Cl4",
            "45-2019-QH14:v2021:Art48:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_TERMINATION_SETTLEMENT",
                "description": "Ngoài thông báo bằng văn bản (Điều 45.1), còn phải thanh toán đầy đủ quyền lợi trong 14 ngày làm việc và chốt trả sổ BHXH (Điều 48)",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art48:Cl1",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_UNION_REPRESENTATIVE_PROTECTION",
                "description": "Chưa rõ nhân viên này có phải thành viên ban lãnh đạo tổ chức đại diện NLĐ tại cơ sở đang trong nhiệm kỳ hay không — nếu đúng thì BẮT BUỘC phải gia hạn HĐLĐ đến hết nhiệm kỳ theo Điều 177.4 (không được chấm dứt theo Điều 34.1!)",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art177:Cl4",
            }
        ],
        "gold_answer_summary": "Chưa đủ thông tin để khẳng định chỉ cần thông báo là chấm dứt được. Cần kiểm tra trước 2 điều: (1) Nhân viên có phải thành viên ban lãnh đạo tổ chức đại diện NLĐ tại cơ sở đang trong nhiệm kỳ không — nếu có thì theo khoản 4 Điều 177, công ty BẮT BUỘC gia hạn hợp đồng đến hết nhiệm kỳ, không được chấm dứt do hết hạn; (2) Nếu không thuộc diện Điều 177.4, công ty cần thông báo bằng văn bản (Điều 45.1), đồng thời thanh toán đầy đủ lương, trợ cấp thôi việc (nếu có) và chốt sổ BHXH trong 14 ngày làm việc (Điều 48).",
        "verification_notes": "Bẫy kiểm tra ngoại lệ ẩn Điều 177.4 trên câu hỏi hết hạn HĐ tưởng đơn giản!",
    },
    {
        "id": "BENCH_146",
        "category": "Q4_multihop",
        "actor_role": "employee",
        "query": "Tôi xin rút lại đơn xin nghỉ việc vào ngày thứ 20 kể từ ngày nộp đơn. Tôi có được tiếp tục làm việc lại ở công ty không?",
        "event_date": "2026-06-01",
        "comparison_date": None,
        "is_underspecified": True,
        "gold_verdict": "CONDITIONAL_NEED_INFO",
        "gold_citations": [
            "45-2019-QH14:v2021:Art38",
            "45-2019-QH14:v2021:Art35:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_CANCEL_TERMINATION_TIMING",
                "description": "Chưa rõ loại hợp đồng và thời hạn báo trước ban đầu để biết ngày thứ 20 đã hết thời hạn báo trước chưa, và việc rút đơn có được thông báo bằng văn bản không",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art38",
            },
            {
                "condition_id": "C_CANCEL_TERMINATION_CONSENT",
                "description": "Chưa rõ người sử dụng lao động có đồng ý với việc hủy bỏ đơn xin nghỉ việc hay không (Điều 38)",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art38",
            },
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Chưa đủ thông tin để khẳng định. Theo Điều 38 BLLĐ 2019, để rút lại đơn xin nghỉ việc có hiệu lực cần đáp ứng cả 3 điều kiện đang còn thiếu thông tin: (1) Ngày thứ 20 phải vẫn nằm trước thời điểm hết hạn báo trước (VD hợp đồng 12–36 tháng báo 30 ngày hoặc không xác định báo 45 ngày); (2) Bạn phải thông báo việc hủy bỏ bằng văn bản; (3) Phải được công ty đồng ý.",
        "verification_notes": "Thiếu cả 3 điều kiện của Điều 38.",
    },
    {
        "id": "BENCH_147",
        "category": "Q4_multihop",
        "actor_role": "employer",
        "query": "Nhân viên của tôi vừa tròn tuổi nghỉ hưu vào tháng 05/2026. Công ty báo trước 30 ngày để đơn phương chấm dứt hợp đồng lao động với nhân viên này thì có đúng pháp luật không?",
        "event_date": "2026-05-15",
        "comparison_date": None,
        "is_underspecified": True,
        "gold_verdict": "CONDITIONAL_NEED_INFO",
        "gold_citations": [
            "45-2019-QH14:v2021:Art36:Cl1:Ptdd",
            "45-2019-QH14:v2021:Art36:Cl2",
            "45-2019-QH14:v2021:Art37",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ER_LEGAL_GROUND",
                "description": "Chưa rõ hai bên có 'thỏa thuận khác' về việc tiếp tục làm việc sau tuổi nghỉ hưu không (Điều 36.1.đ)",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art36:Cl1:Ptdd",
            },
            {
                "condition_id": "C_ER_NOTICE_PERIOD",
                "description": "Chưa rõ loại hợp đồng lao động (nếu HĐ không xác định thời hạn phải báo trước 45 ngày — báo 30 ngày là thiếu; nếu là người quản lý doanh nghiệp cần 120 ngày; nếu HĐ 12-36 tháng thường thì 30 ngày là đủ)",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art36:Cl2",
            },
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_ANNUAL_OR_PERSONAL_LEAVE",
                "description": "Chưa rõ tại thời điểm thông báo nhân viên có đang thuộc diện cấm chấm dứt tại Điều 37 (nghỉ phép, ốm đau điều trị) hay không",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art37",
            }
        ],
        "gold_answer_summary": "Chưa đủ thông tin để kết luận. Cần làm rõ 3 yếu tố: (1) Loại hợp đồng và chức danh (nếu HĐ không xác định thời hạn phải báo trước ít nhất 45 ngày, quản lý doanh nghiệp phải báo 120 ngày — 30 ngày chỉ đủ với HĐ 12–36 tháng bình thường); (2) Hai bên có thỏa thuận khác về việc làm tiếp sau tuổi hưu không (Điều 36.1.đ); (3) Nhân viên có đang thuộc diện cấm đơn phương tại Điều 37 hoặc Điều 177.3 không.",
        "verification_notes": "Thiếu loại HĐ + thỏa thuận khác + Điều 37 cho Điều 36.1.đ.",
    },
    {
        "id": "BENCH_148",
        "category": "Q4_multihop",
        "actor_role": "employee",
        "query": "Tôi làm việc cho công ty ở vị trí mới tuyển vào và mới làm được 15 ngày thì công ty bất ngờ chấm dứt hợp đồng không báo trước với lý do tôi không phù hợp công việc. Công ty làm như vậy có hợp pháp không?",
        "event_date": "2026-04-25",
        "comparison_date": None,
        "is_underspecified": True,
        "gold_verdict": "CONDITIONAL_NEED_INFO",
        "gold_citations": [
            "45-2019-QH14:v2021:Art24:Cl1",
            "45-2019-QH14:v2021:Art25",
            "45-2019-QH14:v2021:Art27:Cl2",
            "45-2019-QH14:v2021:Art36:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_PROBATION_DURATION",
                "description": "Chưa rõ hai bên có thỏa thuận thử việc hay không, và vị trí công việc yêu cầu trình độ chuyên môn gì để xác định giới hạn thời gian thử việc hợp pháp (06 ngày làm việc / 30 ngày / 60 ngày / 180 ngày theo Điều 25)",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art25",
            },
            {
                "condition_id": "C_ER_LEGAL_GROUND",
                "description": "Nếu KHÔNG có thỏa thuận thử việc hoặc đã vượt trần thử việc (VD lao động phổ thông tối đa 06 ngày làm việc) thì công ty không được hủy ngang mà phải tuân thủ đầy đủ căn cứ và báo trước tại Điều 36",
                "expected_status": "MISSING_INFO",
                "supporting_citation": "45-2019-QH14:v2021:Art36:Cl1",
            },
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Chưa đủ dữ kiện để kết luận. Nếu hai bên có thỏa thuận thử việc hợp lệ và ngày thứ 15 vẫn nằm trong thời gian thử việc đúng giới hạn nghề nghiệp theo Điều 25 (30 ngày trung cấp, 60 ngày cao đẳng/đại học, 180 ngày quản lý) thì công ty được quyền hủy bỏ không báo trước theo Điều 27.2. Ngược lại, nếu không thỏa thuận thử việc, hợp đồng <1 tháng (không được thử việc theo Điều 24.3), hoặc công việc phổ thông (thử việc tối đa 06 ngày làm việc theo Điều 25.4) thì chấm dứt ngay ngày thứ 15 là trái pháp luật.",
        "verification_notes": "Thiếu thỏa thuận thử việc + yêu cầu trình độ vị trí việc làm (Điều 24, 25, 27.2 vs Điều 36).",
    },
]
