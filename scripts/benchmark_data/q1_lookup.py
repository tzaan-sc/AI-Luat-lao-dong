"""Nhóm Q1_lookup: 24 câu hỏi tra cứu trực tiếp quy định pháp luật về Chấm dứt HĐLĐ."""

from __future__ import annotations

from typing import Any

Q1_LOOKUP_ITEMS: list[dict[str, Any]] = [
    {
        "id": "BENCH_001",
        "category": "Q1_lookup",
        "actor_role": "employee",
        "query": "Tôi ký hợp đồng lao động không xác định thời hạn ở công ty tư nhân và muốn xin nghỉ việc theo ý muốn cá nhân vào tháng 04/2026. Tôi cần báo trước cho công ty bao nhiêu ngày và có cần nêu lý do chính đáng không?",
        "event_date": "2026-04-10",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art35:Cl1",
            "45-2019-QH14:v2021:Art35:Cl1:Pta",
        ],
        "required_conditions": [
            {
                "condition_id": "C_EE_UNILATERAL_GROUND_AND_NOTICE",
                "description": "Người lao động ký HĐLĐ không xác định thời hạn được quyền đơn phương chấm dứt không cần lý do nhưng phải báo trước ít nhất 45 ngày",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art35:Cl1:Pta",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Theo điểm a khoản 1 Điều 35 BLLĐ 2019, người lao động làm việc theo HĐLĐ không xác định thời hạn có quyền đơn phương chấm dứt hợp đồng không cần lý do, chỉ cần báo trước ít nhất 45 ngày (trừ ngành nghề đặc thù theo Điều 7 NĐ 145/2020 hoặc trường hợp được miễn báo trước tại khoản 2 Điều 35).",
        "verification_notes": "Đối chiếu 45-2019-QH14:v2021:Art35:Cl1:Pta (hiệu lực từ 2021-01-01).",
    },
    {
        "id": "BENCH_002",
        "category": "Q1_lookup",
        "actor_role": "employee",
        "query": "Tôi đang làm việc theo hợp đồng lao động xác định thời hạn 24 tháng. Nếu muốn chủ động xin nghỉ việc trước hạn trong năm 2026 thì thời hạn báo trước tối thiểu là bao nhiêu ngày?",
        "event_date": "2026-05-12",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art35:Cl1:Ptb",
        ],
        "required_conditions": [
            {
                "condition_id": "C_EE_UNILATERAL_GROUND_AND_NOTICE",
                "description": "Thời hạn báo trước ít nhất 30 ngày đối với hợp đồng lao động xác định thời hạn từ 12 tháng đến 36 tháng",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art35:Cl1:Ptb",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Theo điểm b khoản 1 Điều 35 BLLĐ 2019, người lao động ký HĐLĐ xác định thời hạn có thời hạn từ 12 tháng đến 36 tháng khi đơn phương chấm dứt phải báo trước ít nhất 30 ngày (không bắt buộc nêu lý do).",
        "verification_notes": "Đối chiếu 45-2019-QH14:v2021:Art35:Cl1:Ptb.",
    },
    {
        "id": "BENCH_003",
        "category": "Q1_lookup",
        "actor_role": "employee",
        "query": "Nhân viên bán hàng ký hợp đồng lao động thời hạn 6 tháng muốn xin nghỉ sớm thì pháp luật yêu cầu báo trước bao lâu?",
        "event_date": "2026-06-05",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art35:Cl1:Ptc",
        ],
        "required_conditions": [
            {
                "condition_id": "C_EE_UNILATERAL_GROUND_AND_NOTICE",
                "description": "Thời hạn báo trước ít nhất 03 ngày làm việc đối với HĐLĐ xác định thời hạn dưới 12 tháng",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art35:Cl1:Ptc",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Theo điểm c khoản 1 Điều 35 BLLĐ 2019, với HĐLĐ xác định thời hạn có thời hạn dưới 12 tháng, người lao động khi đơn phương chấm dứt phải báo trước ít nhất 03 ngày làm việc.",
        "verification_notes": "Lưu ý chính xác: 03 ngày làm việc (không phải 03 ngày dương lịch).",
    },
    {
        "id": "BENCH_004",
        "category": "Q1_lookup",
        "actor_role": "employer",
        "query": "Pháp luật lao động hiện hành quy định công ty được quyền đơn phương chấm dứt hợp đồng lao động với nhân viên trong những căn cứ nào?",
        "event_date": "2026-03-20",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art36:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ER_LEGAL_GROUND",
                "description": "Các căn cứ hợp pháp cho phép NSDLĐ đơn phương chấm dứt HĐLĐ (điểm a đến điểm g khoản 1 Điều 36)",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art36:Cl1",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Khoản 1 Điều 36 BLLĐ 2019 quy định 7 căn cứ để NSDLĐ đơn phương chấm dứt HĐLĐ: (a) thường xuyên không hoàn thành công việc theo tiêu chí đánh giá trong quy chế; (b) ốm đau, tai nạn điều trị quá 12/6 tháng hoặc quá nửa thời hạn HĐ <12 tháng mà chưa hồi phục; (c) thiên tai, hỏa hoạn, dịch bệnh nguy hiểm, di dời/thu hẹp sản xuất theo yêu cầu cơ quan nhà nước; (d) không có mặt sau thời hạn tạm hoãn Điều 31; (đ) đủ tuổi nghỉ hưu Điều 169; (e) tự ý bỏ việc từ 05 ngày làm việc liên tục không lý do chính đáng; (g) cung cấp thông tin không trung thực theo Điều 16.2 ảnh hưởng tuyển dụng.",
        "verification_notes": "Đối chiếu đủ 7 điểm a-g tại 45-2019-QH14:v2021:Art36:Cl1.",
    },
    {
        "id": "BENCH_005",
        "category": "Q1_lookup",
        "actor_role": "employer",
        "query": "Công ty phải thông báo bằng văn bản khi chấm dứt hợp đồng lao động trong những trường hợp nào và có ngoại lệ nào không cần thông báo bằng văn bản?",
        "event_date": "2026-04-18",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art45:Cl1",
            "45-2019-QH14:v2021:Art34",
        ],
        "required_conditions": [
            {
                "condition_id": "C_TERMINATION_SETTLEMENT",
                "description": "NSDLĐ phải thông báo bằng văn bản về việc chấm dứt HĐLĐ, trừ các khoản 4, 5, 6, 7 và 8 Điều 34",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art45:Cl1",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Theo khoản 1 Điều 45 BLLĐ 2019, NSDLĐ phải thông báo bằng văn bản cho NLĐ khi chấm dứt HĐLĐ, trừ các trường hợp tại khoản 4, 5, 6, 7 và 8 Điều 34 (NLĐ bị kết án phạt tù không hưởng án treo/tử hình/cấm làm công việc cũ; NLĐ nước ngoài bị trục xuất; NLĐ chết/mất năng lực hành vi dân sự/mất tích; NSDLĐ cá nhân chết/mất tích hoặc tổ chức chấm dứt hoạt động; NLĐ bị sa thải).",
        "verification_notes": "Đối chiếu 45-2019-QH14:v2021:Art45:Cl1 và Art34.",
    },
    {
        "id": "BENCH_006",
        "category": "Q1_lookup",
        "actor_role": "both",
        "query": "Sau khi nhân viên đã gửi đơn xin nghỉ việc nhưng chưa hết thời hạn báo trước thì có thể rút lại đơn xin nghỉ việc được không?",
        "event_date": "2026-05-02",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art38",
        ],
        "required_conditions": [
            {
                "condition_id": "C_CANCEL_TERMINATION",
                "description": "Hủy bỏ việc đơn phương chấm dứt phải thực hiện trước khi hết thời hạn báo trước, bằng văn bản và có sự đồng ý của bên kia",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art38",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Theo Điều 38 BLLĐ 2019, mỗi bên đều có quyền hủy bỏ việc đơn phương chấm dứt HĐLĐ trước khi hết thời hạn báo trước, nhưng bắt buộc phải thông báo bằng văn bản và phải được bên kia đồng ý.",
        "verification_notes": "Đối chiếu nguyên văn 45-2019-QH14:v2021:Art38.",
    },
    {
        "id": "BENCH_007",
        "category": "Q1_lookup",
        "actor_role": "both",
        "query": "Trong thời gian thử việc, công ty hoặc người lao động muốn dừng hợp đồng thử việc thì có cần báo trước hay bồi thường không?",
        "event_date": "2026-03-14",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art27:Cl2",
        ],
        "required_conditions": [
            {
                "condition_id": "C_PROBATION_TERMINATION",
                "description": "Trong thời gian thử việc, mỗi bên có quyền hủy bỏ hợp đồng thử việc hoặc HĐLĐ đã giao kết mà không cần báo trước và không phải bồi thường",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art27:Cl2",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Theo khoản 2 Điều 27 BLLĐ 2019, trong thời gian thử việc, mỗi bên có quyền hủy bỏ hợp đồng thử việc hoặc hợp đồng lao động đã giao kết mà không cần báo trước và không phải bồi thường.",
        "verification_notes": "Đối chiếu 45-2019-QH14:v2021:Art27:Cl2.",
    },
    {
        "id": "BENCH_008",
        "category": "Q1_lookup",
        "actor_role": "both",
        "query": "Khi chấm dứt hợp đồng lao động trong điều kiện bình thường, thời hạn tối đa để công ty thanh toán hết tiền lương và các quyền lợi liên quan cho người lao động là bao nhiêu ngày?",
        "event_date": "2026-04-25",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art48:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_TERMINATION_SETTLEMENT",
                "description": "Thanh toán đầy đủ quyền lợi trong 14 ngày làm việc kể từ ngày chấm dứt HĐLĐ (tối đa 30 ngày trong 4 trường hợp đặc biệt)",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art48:Cl1",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Theo khoản 1 Điều 48 BLLĐ 2019, trong thời hạn 14 ngày làm việc kể từ ngày chấm dứt HĐLĐ, hai bên phải thanh toán đầy đủ các khoản tiền liên quan đến quyền lợi của mỗi bên; chỉ được kéo dài nhưng không quá 30 ngày trong 4 trường hợp đặc biệt (NSDLĐ chấm dứt hoạt động; thay đổi cơ cấu/công nghệ/lý do kinh tế; chia/tách/sáp nhập/chuyển nhượng; thiên tai/hỏa hoạn/dịch bệnh nguy hiểm).",
        "verification_notes": "Đối chiếu 45-2019-QH14:v2021:Art48:Cl1.",
    },
    {
        "id": "BENCH_009",
        "category": "Q1_lookup",
        "actor_role": "employee",
        "query": "Ngoài việc thanh toán tiền lương và trợ cấp, công ty còn có trách nhiệm gì về sổ bảo hiểm xã hội và giấy tờ của nhân viên sau khi nghỉ việc?",
        "event_date": "2026-05-20",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art48:Cl3",
        ],
        "required_conditions": [
            {
                "condition_id": "C_TERMINATION_SETTLEMENT",
                "description": "NSDLĐ có trách nhiệm hoàn thành thủ tục xác nhận thời gian đóng BHXH, BHTN, trả lại giấy tờ gốc và cung cấp bản sao tài liệu liên quan nếu NLĐ yêu cầu",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art48:Cl3",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Theo khoản 3 Điều 48 BLLĐ 2019, NSDLĐ phải: (a) hoàn thành thủ tục xác nhận thời gian đóng BHXH, BHTN và trả lại cùng bản chính giấy tờ khác nếu đã giữ của NLĐ; (b) cung cấp bản sao các tài liệu liên quan đến quá trình làm việc nếu NLĐ có yêu cầu (chi phí sao, gửi do NSDLĐ trả).",
        "verification_notes": "Đối chiếu 45-2019-QH14:v2021:Art48:Cl3.",
    },
    {
        "id": "BENCH_010",
        "category": "Q1_lookup",
        "actor_role": "employee",
        "query": "Mức trợ cấp thôi việc theo quy định pháp luật hiện hành được tính như thế nào và tiền lương làm căn cứ tính là lương tháng nào?",
        "event_date": "2026-06-11",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art46:Cl1",
            "45-2019-QH14:v2021:Art46:Cl3",
        ],
        "required_conditions": [
            {
                "condition_id": "C_SEVERANCE_CALCULATION_TIME_AND_WAGE",
                "description": "Mỗi năm làm việc được trợ cấp nửa tháng tiền lương theo bình quân tiền lương theo HĐLĐ của 06 tháng liền kề trước khi thôi việc",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art46:Cl3",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Theo khoản 1 và khoản 3 Điều 46 BLLĐ 2019, NLĐ làm việc thường xuyên từ đủ 12 tháng trở lên đủ điều kiện sẽ được hưởng mỗi năm làm việc một nửa tháng tiền lương; tiền lương để tính trợ cấp thôi việc là tiền lương bình quân theo HĐLĐ của 06 tháng liền kề trước khi NLĐ thôi việc.",
        "verification_notes": "Đối chiếu 45-2019-QH14:v2021:Art46:Cl1 và Cl3.",
    },
    {
        "id": "BENCH_011",
        "category": "Q1_lookup",
        "actor_role": "employer",
        "query": "Mức trợ cấp mất việc làm doanh nghiệp phải trả khi cắt giảm nhân sự do thay đổi cơ cấu hoặc sáp nhập là bao nhiêu và có mức sàn tối thiểu không?",
        "event_date": "2026-04-08",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art47:Cl1",
            "45-2019-QH14:v2021:Art47:Cl3",
        ],
        "required_conditions": [
            {
                "condition_id": "C_JOB_LOSS_ALLOWANCE_PAYMENT",
                "description": "Mỗi năm làm việc trả 01 tháng tiền lương nhưng ít nhất bằng 02 tháng tiền lương bình quân 06 tháng liền kề",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art47:Cl1",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Theo khoản 1 và khoản 3 Điều 47 BLLĐ 2019, doanh nghiệp trả trợ cấp mất việc làm cho NLĐ làm việc thường xuyên từ đủ 12 tháng trở lên với mức mỗi năm làm việc trả 01 tháng tiền lương nhưng ít nhất phải bằng 02 tháng tiền lương (tính theo bình quân tiền lương theo HĐLĐ của 06 tháng liền kề trước khi mất việc làm).",
        "verification_notes": "Đối chiếu 45-2019-QH14:v2021:Art47:Cl1 và Cl3.",
    },
    {
        "id": "BENCH_012",
        "category": "Q1_lookup",
        "actor_role": "employer",
        "query": "Thời hiệu để doanh nghiệp tiến hành xử lý kỷ luật lao động đối với nhân viên vi phạm là bao lâu?",
        "event_date": "2026-03-28",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art123:Cl1",
            "45-2019-QH14:v2021:Art123:Cl2",
        ],
        "required_conditions": [
            {
                "condition_id": "C_DISCIPLINARY_STATUTE_LIMITATION",
                "description": "Thời hiệu xử lý KLLĐ là 06 tháng (tối đa 12 tháng với vi phạm tài chính, tài sản, tiết lộ bí mật công nghệ/kinh doanh)",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art123:Cl1",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Theo khoản 1 Điều 123 BLLĐ 2019, thời hiệu xử lý kỷ luật lao động là 06 tháng kể từ ngày xảy ra hành vi vi phạm; trường hợp liên quan trực tiếp đến tài chính, tài sản, tiết lộ bí mật công nghệ, bí mật kinh doanh thì thời hiệu là 12 tháng. Nếu hết thời gian tạm cấm xử lý kỷ luật (Điều 122.4) mà thời hiệu đã hết hoặc còn dưới 60 ngày thì được kéo dài thêm nhưng không quá 60 ngày (khoản 2 Điều 123).",
        "verification_notes": "Đối chiếu 45-2019-QH14:v2021:Art123:Cl1 và Cl2.",
    },
    {
        "id": "BENCH_013",
        "category": "Q1_lookup",
        "actor_role": "employer",
        "query": "Khi chuẩn bị mở cuộc họp xử lý kỷ luật sa thải nhân viên, bộ phận nhân sự phải gửi thông báo mời họp cho các thành phần tham dự trước ít nhất bao nhiêu ngày làm việc?",
        "event_date": "2026-05-19",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "145-2020-ND-CP:v2021:Art70:Cl2:Pta",
        ],
        "required_conditions": [
            {
                "condition_id": "C_DISCIPLINARY_PROCEDURE",
                "description": "Thông báo nội dung, thời gian, địa điểm họp xử lý KLLĐ trước ít nhất 05 ngày làm việc",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "145-2020-ND-CP:v2021:Art70:Cl2:Pta",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Theo điểm a khoản 2 Điều 70 Nghị định 145/2020/NĐ-CP, người sử dụng lao động phải thông báo nội dung, thời gian, địa điểm họp, họ tên người bị xử lý và hành vi vi phạm đến các thành phần bắt buộc tham dự trước ít nhất 05 ngày làm việc kể từ ngày tiến hành cuộc họp.",
        "verification_notes": "Đối chiếu 145-2020-ND-CP:v2021:Art70:Cl2:Pta.",
    },
    {
        "id": "BENCH_014",
        "category": "Q1_lookup",
        "actor_role": "employee",
        "query": "Nếu tôi đơn phương nghỉ việc trái pháp luật thì tôi phải chịu những nghĩa vụ tài chính nào với công ty?",
        "event_date": "2026-04-14",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art40",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ILLEGAL_EMPLOYEE_OBLIGATIONS",
                "description": "Không được trợ cấp thôi việc; bồi thường nửa tháng tiền lương + tiền lương những ngày không báo trước; hoàn trả chi phí đào tạo nếu có",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art40",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Theo Điều 40 BLLĐ 2019, NLĐ đơn phương chấm dứt HĐLĐ trái pháp luật phải: (1) không được trợ cấp thôi việc; (2) bồi thường cho NSDLĐ nửa tháng tiền lương theo HĐLĐ và một khoản tiền tương ứng với tiền lương trong những ngày không báo trước; (3) hoàn trả chi phí đào tạo theo Điều 62 (nếu có).",
        "verification_notes": "Đối chiếu nguyên văn 45-2019-QH14:v2021:Art40.",
    },
    {
        "id": "BENCH_015",
        "category": "Q1_lookup",
        "actor_role": "employer",
        "query": "Nghị định 145/2020/NĐ-CP liệt kê những ngành, nghề, công việc đặc thù nào phải áp dụng thời hạn báo trước riêng khi đơn phương chấm dứt hợp đồng lao động?",
        "event_date": "2026-06-02",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "145-2020-ND-CP:v2021:Art07:Cl1",
            "145-2020-ND-CP:v2021:Art07:Cl2",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ER_NOTICE_PERIOD",
                "description": "Danh mục ngành nghề đặc thù và thời hạn báo trước 120 ngày (HĐ không xác định/từ 12 tháng) hoặc 1/4 thời hạn HĐ (HĐ dưới 12 tháng)",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "145-2020-ND-CP:v2021:Art07:Cl1",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_SPECIAL_OCCUPATION_NOTICE",
                "description": "Áp dụng mức báo trước đặc thù 120 ngày hoặc 1/4 thời hạn HĐ cho ngành nghề đặc thù",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "145-2020-ND-CP:v2021:Art07:Cl2",
            }
        ],
        "gold_answer_summary": "Theo khoản 1 Điều 7 NĐ 145/2020/NĐ-CP, ngành nghề đặc thù gồm: (a) thành viên tổ lái tàu bay, nhân viên kỹ thuật bảo dưỡng/sửa chữa hàng không, điều độ khai thác bay; (b) người quản lý doanh nghiệp theo Luật Doanh nghiệp và Luật Quản lý vốn nhà nước; (c) thuyền viên thuộc thuyền bộ làm việc trên tàu VN hoạt động nước ngoài hoặc cho thuê lại trên tàu biển nước ngoài; (d) trường hợp khác do pháp luật quy định. Thời hạn báo trước là ít nhất 120 ngày (HĐ không xác định hoặc >=12 tháng) hoặc 1/4 thời hạn HĐ (HĐ <12 tháng).",
        "verification_notes": "Đối chiếu 145-2020-ND-CP:v2021:Art07:Cl1 và Cl2.",
    },
    {
        "id": "BENCH_016",
        "category": "Q1_lookup",
        "actor_role": "employee",
        "query": "Thời gian thử việc có được cộng vào thời gian làm việc thực tế để tính trợ cấp thôi việc cho người lao động không?",
        "event_date": "2026-04-30",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "145-2020-ND-CP:v2021:Art08:Cl3:Pta",
        ],
        "required_conditions": [
            {
                "condition_id": "C_SEVERANCE_CALCULATION_TIME_AND_WAGE",
                "description": "Tổng thời gian người lao động đã làm việc thực tế để tính trợ cấp thôi việc bao gồm cả thời gian thử việc",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "145-2020-ND-CP:v2021:Art08:Cl3:Pta",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Có. Theo điểm a khoản 3 Điều 8 Nghị định 145/2020/NĐ-CP, thời gian người lao động đã làm việc thực tế cho người sử dụng lao động để tính trợ cấp thôi việc, trợ cấp mất việc làm bao gồm cả thời gian thử việc (sau đó trừ đi thời gian đã tham gia bảo hiểm thất nghiệp và thời gian đã được chi trả trợ cấp).",
        "verification_notes": "Đối chiếu 145-2020-ND-CP:v2021:Art08:Cl3:Pta.",
    },
    {
        "id": "BENCH_017",
        "category": "Q1_lookup",
        "actor_role": "employee",
        "query": "Theo Luật Việc làm đang áp dụng vào tháng 05/2026, mức hưởng trợ cấp thất nghiệp hằng tháng được tính bằng bao nhiêu phần trăm tiền lương và thời gian hưởng tối đa bao nhiêu tháng?",
        "event_date": "2026-05-15",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "74-2025-QH15:v2026:Art39:Cl1",
            "74-2025-QH15:v2026:Art39:Cl2",
        ],
        "required_conditions": [
            {
                "condition_id": "C_UNEMPLOYMENT_WAITING_AND_BENEFIT",
                "description": "Mức hưởng 60% bình quân tiền lương đóng BHTN 6 tháng gần nhất (tối đa 5 lần mức lương tối thiểu vùng); thời gian hưởng tối đa 12 tháng",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "74-2025-QH15:v2026:Art39:Cl1",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Theo khoản 1 và khoản 2 Điều 39 Luật Việc làm 74/2025/QH15 (có hiệu lực từ 01/01/2026), mức hưởng trợ cấp thất nghiệp hằng tháng bằng 60% mức bình quân tiền lương tháng đóng BHTN của 06 tháng đóng gần nhất (tối đa không quá 05 lần mức lương tối thiểu tháng theo vùng); đóng đủ 12–36 tháng hưởng 03 tháng, thêm mỗi 12 tháng hưởng thêm 01 tháng nhưng tối đa 12 tháng.",
        "verification_notes": "Đối chiếu 74-2025-QH15:v2026:Art39:Cl1 và Cl2.",
    },
    {
        "id": "BENCH_018",
        "category": "Q1_lookup",
        "actor_role": "employee",
        "query": "Trong năm 2026, sau khi chấm dứt hợp đồng lao động, người lao động phải nộp hồ sơ hưởng trợ cấp thất nghiệp trong thời hạn bao lâu và bắt đầu hưởng từ ngày thứ mấy?",
        "event_date": "2026-04-22",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "74-2025-QH15:v2026:Art38:Cl1:Ptc",
            "74-2025-QH15:v2026:Art39:Cl3",
        ],
        "required_conditions": [
            {
                "condition_id": "C_UNEMPLOYMENT_CONTRIBUTION_AND_FILING",
                "description": "Nộp đủ hồ sơ trong thời hạn 03 tháng kể từ ngày chấm dứt HĐLĐ",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "74-2025-QH15:v2026:Art38:Cl1:Ptc",
            },
            {
                "condition_id": "C_UNEMPLOYMENT_WAITING_AND_BENEFIT",
                "description": "Thời điểm hưởng trợ cấp thất nghiệp là ngày làm việc thứ 11 kể từ ngày nộp đủ hồ sơ",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "74-2025-QH15:v2026:Art39:Cl3",
            },
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Theo điểm c khoản 1 Điều 38 và khoản 3 Điều 39 Luật Việc làm 74/2025/QH15, người lao động phải nộp đủ hồ sơ trong thời hạn 03 tháng kể từ ngày chấm dứt HĐLĐ, và thời điểm bắt đầu hưởng trợ cấp thất nghiệp là ngày làm việc thứ 11 kể từ ngày nộp đủ hồ sơ.",
        "verification_notes": "Đối chiếu 74-2025-QH15:v2026:Art38:Cl1:Ptc và Art39:Cl3.",
    },
    {
        "id": "BENCH_019",
        "category": "Q1_lookup",
        "actor_role": "both",
        "query": "Theo Nghị định về hợp đồng lao động điện tử năm 2025 (hiệu lực 2026), hợp đồng lao động điện tử bắt đầu có hiệu lực từ thời điểm nào?",
        "event_date": "2026-08-10",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "337-2025-ND-CP:v2026:Art07",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ECONTRACT_VALID_EXECUTION",
                "description": "HĐLĐ điện tử có hiệu lực kể từ thời điểm bên sau cùng ký số, gắn dấu thời gian và được Nhà cung cấp eContract chứng thực thông điệp dữ liệu (trừ khi có thỏa thuận khác)",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "337-2025-ND-CP:v2026:Art07",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Theo Điều 7 Nghị định 337/2025/NĐ-CP, hợp đồng lao động điện tử có hiệu lực kể từ thời điểm bên sau cùng ký số, gắn dấu thời gian kèm chữ ký số của các chủ thể giao kết và chứng thực thông điệp dữ liệu của Nhà cung cấp eContract vào hợp đồng, trừ trường hợp các bên có thỏa thuận khác.",
        "verification_notes": "Đối chiếu nguyên văn 337-2025-ND-CP:v2026:Art07.",
    },
    {
        "id": "BENCH_020",
        "category": "Q1_lookup",
        "actor_role": "employer",
        "query": "Khi các bên đã ký hợp đồng lao động điện tử theo Nghị định 337/2025/NĐ-CP, trong vòng bao lâu Nhà cung cấp eContract phải gửi hợp đồng về Nền tảng hợp đồng lao động điện tử để gắn mã định danh ID?",
        "event_date": "2026-09-05",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "337-2025-ND-CP:v2026:Art06:Cl4",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ECONTRACT_VALID_EXECUTION",
                "description": "Trong vòng 24 giờ kể từ thời điểm bên sau cùng ký, Nhà cung cấp eContract phải gửi HĐLĐ điện tử về Nền tảng để gắn ID",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "337-2025-ND-CP:v2026:Art06:Cl4",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Theo khoản 4 Điều 6 Nghị định 337/2025/NĐ-CP, trong vòng 24 giờ kể từ thời điểm bên sau cùng ký, Nhà cung cấp eContract phải gửi hợp đồng lao động điện tử về Nền tảng hợp đồng lao động điện tử để gắn mã định danh (ID) theo quy định của Bộ Nội vụ.",
        "verification_notes": "Đối chiếu 337-2025-ND-CP:v2026:Art06:Cl4.",
    },
    {
        "id": "BENCH_021",
        "category": "Q1_lookup",
        "actor_role": "employer",
        "query": "Khi doanh nghiệp phải cắt giảm nhiều nhân sự do lý do kinh tế, Phương án sử dụng lao động bắt buộc phải bao gồm những nội dung chủ yếu nào?",
        "event_date": "2026-03-18",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art44:Cl1",
            "45-2019-QH14:v2021:Art44:Cl2",
        ],
        "required_conditions": [
            {
                "condition_id": "C_LABOR_UTILIZATION_PLAN",
                "description": "Phương án sử dụng lao động gồm đủ 5 nội dung bắt buộc (điểm a đến đ khoản 1 Điều 44) và phải trao đổi ý kiến tổ chức đại diện NLĐ, thông báo công khai trong 15 ngày",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art44:Cl1",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Theo khoản 1 Điều 44 BLLĐ 2019, phương án sử dụng lao động phải có: (a) số lượng và danh sách NLĐ tiếp tục sử dụng, đào tạo lại, chuyển sang làm không trọn thời gian; (b) số lượng và danh sách NLĐ nghỉ hưu; (c) số lượng và danh sách NLĐ phải chấm dứt HĐLĐ; (d) quyền và nghĩa vụ của các bên; (đ) biện pháp và nguồn tài chính bảo đảm thực hiện phương án. Phải trao đổi ý kiến tổ chức đại diện NLĐ tại cơ sở và thông báo công khai trong 15 ngày kể từ ngày thông qua (khoản 2).",
        "verification_notes": "Đối chiếu 45-2019-QH14:v2021:Art44:Cl1 và Cl2.",
    },
    {
        "id": "BENCH_022",
        "category": "Q1_lookup",
        "actor_role": "employee",
        "query": "Lao động nữ sau khi nghỉ hết thời gian thai sản trở lại công ty làm việc thì pháp luật bảo đảm quyền lợi về vị trí công việc và tiền lương như thế nào?",
        "event_date": "2026-08-20",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art140",
        ],
        "required_conditions": [
            {
                "condition_id": "C_MATERNITY_JOB_GUARANTEE",
                "description": "Được bảo đảm việc làm cũ không cắt giảm tiền lương và quyền lợi; nếu không còn việc làm cũ thì bố trí việc làm khác có mức lương không thấp hơn",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art140",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Theo Điều 140 BLLĐ 2019, lao động nghỉ thai sản được bảo đảm việc làm cũ khi trở lại làm việc mà không bị cắt giảm tiền lương và quyền, lợi ích so với trước khi nghỉ thai sản; trường hợp việc làm cũ không còn thì NSDLĐ phải bố trí việc làm khác với mức lương không thấp hơn mức lương trước khi nghỉ thai sản.",
        "verification_notes": "Đối chiếu 45-2019-QH14:v2021:Art140.",
    },
    {
        "id": "BENCH_023",
        "category": "Q1_lookup",
        "actor_role": "both",
        "query": "Khi chấm dứt hợp đồng lao động điện tử hoặc lập thỏa thuận tạm hoãn hợp đồng lao động điện tử, các chứng từ điện tử này có yêu cầu kỹ thuật gì về mã định danh ID không?",
        "event_date": "2026-09-12",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "337-2025-ND-CP:v2026:Art09:Cl3",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ECONTRACT_ID_BINDING",
                "description": "Phụ lục, thỏa thuận tạm hoãn và thông báo chấm dứt phải gắn cùng mã định danh ID của HĐLĐ gốc",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "337-2025-ND-CP:v2026:Art09:Cl3",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Có. Theo khoản 3 Điều 9 Nghị định 337/2025/NĐ-CP, phụ lục hợp đồng lao động, thỏa thuận tạm hoãn và thông báo chấm dứt của HĐLĐ điện tử (hoặc HĐLĐ điện tử được chuyển đổi từ bản giấy) bắt buộc phải được gắn cùng mã định danh (ID) của hợp đồng lao động đó nhằm bảo đảm tính thống nhất, toàn vẹn và khả năng truy xuất lịch sử giao dịch.",
        "verification_notes": "Đối chiếu 337-2025-ND-CP:v2026:Art09:Cl3.",
    },
    {
        "id": "BENCH_024",
        "category": "Q1_lookup",
        "actor_role": "employer",
        "query": "Trong những trường hợp hành vi vi phạm nào thì doanh nghiệp mới được phép áp dụng hình thức xử lý kỷ luật cao nhất là sa thải người lao động?",
        "event_date": "2026-05-25",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "FACTUAL_EXPLANATION",
        "gold_citations": [
            "45-2019-QH14:v2021:Art125",
        ],
        "required_conditions": [
            {
                "condition_id": "C_DISMISSAL_GROUND",
                "description": "Chỉ áp dụng sa thải với 4 nhóm hành vi quy định tại Điều 125 BLLĐ 2019",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art125",
            }
        ],
        "applicable_exceptions": [],
        "gold_answer_summary": "Theo Điều 125 BLLĐ 2019, sa thải chỉ áp dụng trong 4 trường hợp: (1) trộm cắp, tham ô, đánh bạc, cố ý gây thương tích, sử dụng ma túy tại nơi làm việc; (2) tiết lộ bí mật kinh doanh/công nghệ, xâm phạm quyền SHTT, gây thiệt hại nghiêm trọng hoặc đe dọa gây thiệt hại đặc biệt nghiêm trọng về tài sản/lợi ích của NSDLĐ hoặc quấy rối tình dục tại nơi làm việc được quy định trong nội quy lao động; (3) bị kéo dài thời hạn nâng lương hoặc cách chức mà tái phạm khi chưa xóa kỷ luật; (4) tự ý bỏ việc 05 ngày cộng dồn trong 30 ngày hoặc 20 ngày cộng dồn trong 365 ngày mà không có lý do chính đáng.",
        "verification_notes": "Đối chiếu đủ 4 khoản tại 45-2019-QH14:v2021:Art125.",
    },
]
