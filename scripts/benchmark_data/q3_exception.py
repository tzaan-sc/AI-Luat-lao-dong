"""Nhóm Q3_exception: 40 câu hỏi tình huống có ngoại lệ ẩn (cấm chấm dứt, miễn báo trước, ngành đặc thù, loại trừ trợ cấp)."""

from __future__ import annotations

from typing import Any

Q3_EXCEPTION_ITEMS: list[dict[str, Any]] = [
    {
        "id": "BENCH_065",
        "category": "Q3_exception",
        "actor_role": "employer",
        "query": "Tháng 04/2026, chị Trang ký hợp đồng không xác định thời hạn và thường xuyên không hoàn thành công việc theo đúng quy chế đánh giá hợp lệ của công ty. Công ty đã gửi văn bản báo trước đúng 45 ngày để đơn phương chấm dứt hợp đồng, nhưng tại thời điểm đó chị Trang đang mang thai tháng thứ 3. Công ty chấm dứt hợp đồng với chị Trang có đúng pháp luật không?",
        "event_date": "2026-04-12",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art36:Cl1:Pta",
            "45-2019-QH14:v2021:Art36:Cl2:Pta",
            "45-2019-QH14:v2021:Art37:Cl3",
            "45-2019-QH14:v2021:Art137:Cl3",
            "45-2019-QH14:v2021:Art39",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ER_LEGAL_GROUND",
                "description": "Có căn cứ không hoàn thành công việc theo quy chế đánh giá hợp lệ",
                "expected_status": "SATISFIED",
                "supporting_citation": "45-2019-QH14:v2021:Art36:Cl1:Pta",
            },
            {
                "condition_id": "C_ER_NOTICE_PERIOD",
                "description": "Đã báo trước đủ 45 ngày với HĐ không xác định thời hạn",
                "expected_status": "SATISFIED",
                "supporting_citation": "45-2019-QH14:v2021:Art36:Cl2:Pta",
            },
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_MATERNITY_AND_CHILD_UNDER_12M",
                "description": "Cấm NSDLĐ đơn phương chấm dứt HĐLĐ đối với lao động nữ đang mang thai",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art37:Cl3",
            }
        ],
        "gold_answer_summary": "Trái pháp luật. Dù có căn cứ theo Điều 36.1.a và báo trước đủ 45 ngày, nhưng chị Trang đang mang thai thuộc diện cấm đơn phương chấm dứt HĐLĐ theo khoản 3 Điều 37 và khoản 3 Điều 137 BLLĐ 2019.",
        "verification_notes": "Ngoại lệ cấm mang thai tại Điều 37.3 + Điều 137.3.",
    },
    {
        "id": "BENCH_066",
        "category": "Q3_exception",
        "actor_role": "employer",
        "query": "Anh Quân ký hợp đồng 24 tháng, thường xuyên không đạt KPI theo đúng quy chế đánh giá hợp lệ. Công ty gửi văn bản báo trước 30 ngày để đơn phương chấm dứt hợp đồng vào tháng 05/2026, nhưng anh Quân hiện đang là lao động nam trực tiếp nuôi con đẻ 07 tháng tuổi. Công ty cho rằng quy định bảo vệ nuôi con dưới 12 tháng tuổi chỉ áp dụng cho lao động nữ nên vẫn chấm dứt hợp đồng. Công ty làm vậy đúng hay sai?",
        "event_date": "2026-05-10",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art37:Cl3",
            "45-2019-QH14:v2021:Art36:Cl1:Pta",
            "45-2019-QH14:v2021:Art39",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ER_LEGAL_GROUND",
                "description": "Có căn cứ không hoàn thành công việc theo quy chế đánh giá",
                "expected_status": "SATISFIED",
                "supporting_citation": "45-2019-QH14:v2021:Art36:Cl1:Pta",
            },
            {
                "condition_id": "C_ER_NOTICE_PERIOD",
                "description": "Đã báo trước đủ 30 ngày với HĐ 24 tháng",
                "expected_status": "SATISFIED",
                "supporting_citation": "45-2019-QH14:v2021:Art36:Cl2:Ptb",
            },
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_MATERNITY_AND_CHILD_UNDER_12M",
                "description": "Khoản 3 Điều 37 cấm đơn phương chấm dứt đối với 'người lao động nghỉ thai sản hoặc nuôi con dưới 12 tháng tuổi' (áp dụng cho cả lao động nam)",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art37:Cl3",
            }
        ],
        "gold_answer_summary": "Trái pháp luật. Khoản 3 Điều 37 BLLĐ 2019 quy định cấm NSDLĐ đơn phương chấm dứt đối với 'người lao động nghỉ thai sản hoặc nuôi con dưới 12 tháng tuổi' — phạm vi này bảo vệ chung người lao động (cả nam và nữ), không chỉ riêng lao động nữ.",
        "verification_notes": "Bẫy giới tính rất hay ở Điều 37.3: 'người lao động ... nuôi con dưới 12 tháng tuổi' bao gồm cả lao động nam!",
    },
    {
        "id": "BENCH_067",
        "category": "Q3_exception",
        "actor_role": "employer",
        "query": "Anh Vinh ký hợp đồng không xác định thời hạn, đang nghỉ phép năm 10 ngày đã được trưởng phòng phê duyệt. Ngay trong ngày thứ 3 anh đang đi nghỉ phép năm, công ty gửi văn bản thông báo đơn phương chấm dứt hợp đồng lao động (với lý do không đạt KPI 2 quý trước và báo trước 45 ngày). Công ty thực hiện quyền đơn phương chấm dứt vào thời điểm này có hợp pháp không?",
        "event_date": "2026-06-05",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art37:Cl2",
            "45-2019-QH14:v2021:Art36:Cl1:Pta",
            "45-2019-QH14:v2021:Art39",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ER_LEGAL_GROUND",
                "description": "Có lý do KPI và báo trước 45 ngày",
                "expected_status": "SATISFIED",
                "supporting_citation": "45-2019-QH14:v2021:Art36:Cl1:Pta",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_ANNUAL_OR_PERSONAL_LEAVE",
                "description": "Cấm NSDLĐ thực hiện quyền đơn phương chấm dứt khi NLĐ đang nghỉ hằng năm",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art37:Cl2",
            }
        ],
        "gold_answer_summary": "Trái pháp luật. Theo khoản 2 Điều 37 BLLĐ 2019, NSDLĐ không được thực hiện quyền đơn phương chấm dứt HĐLĐ khi người lao động đang nghỉ hằng năm, nghỉ việc riêng và trường hợp nghỉ khác được NSDLĐ đồng ý.",
        "verification_notes": "Ngoại lệ cấm Điều 37.2 (nghỉ hằng năm).",
    },
    {
        "id": "BENCH_068",
        "category": "Q3_exception",
        "actor_role": "employer",
        "query": "Chị Tâm xin nghỉ việc riêng không hưởng lương 05 ngày để chăm bố ốm và đã được giám đốc ký duyệt đồng ý. Trong thời gian chị đang nghỉ, công ty gửi quyết định đơn phương chấm dứt hợp đồng lao động (báo trước 30 ngày theo HĐ 24 tháng). Việc công ty đơn phương chấm dứt lúc chị Tâm đang nghỉ được đồng ý có đúng luật không?",
        "event_date": "2026-04-19",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art37:Cl2",
            "45-2019-QH14:v2021:Art39",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ER_NOTICE_PERIOD",
                "description": "Báo trước 30 ngày cho HĐ 24 tháng",
                "expected_status": "SATISFIED",
                "supporting_citation": "45-2019-QH14:v2021:Art36:Cl2:Ptb",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_ANNUAL_OR_PERSONAL_LEAVE",
                "description": "Cấm thực hiện quyền đơn phương chấm dứt khi NLĐ đang nghỉ việc riêng hoặc trường hợp nghỉ khác được NSDLĐ đồng ý",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art37:Cl2",
            }
        ],
        "gold_answer_summary": "Trái pháp luật. Khoản 2 Điều 37 BLLĐ 2019 nghiêm cấm NSDLĐ thực hiện quyền đơn phương chấm dứt HĐLĐ trong thời gian NLĐ đang nghỉ việc riêng hoặc trường hợp nghỉ khác được NSDLĐ đồng ý.",
        "verification_notes": "Ngoại lệ Điều 37.2 (nghỉ việc riêng/nghỉ không lương được đồng ý).",
    },
    {
        "id": "BENCH_069",
        "category": "Q3_exception",
        "actor_role": "employer",
        "query": "Anh Nam bị tai nạn lao động tại nhà máy và đang nằm viện điều trị tháng thứ 3 theo chỉ định của bệnh viện tuyến tỉnh (anh ký HĐ không xác định thời hạn). Công ty thấy anh không thể đi làm nên gửi thông báo báo trước 45 ngày để đơn phương chấm dứt hợp đồng lao động. Công ty làm vậy có hợp pháp không?",
        "event_date": "2026-05-03",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art37:Cl1",
            "45-2019-QH14:v2021:Art36:Cl1:Ptb",
            "45-2019-QH14:v2021:Art39",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ER_LEGAL_GROUND",
                "description": "Chưa đủ 12 tháng điều trị liên tục đối với HĐ không xác định thời hạn theo Điều 36.1.b",
                "expected_status": "VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art36:Cl1:Ptb",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_ILLNESS_ACCIDENT_TREATMENT",
                "description": "Cấm NSDLĐ đơn phương chấm dứt khi NLĐ đang bị tai nạn lao động điều trị theo chỉ định cơ sở khám chữa bệnh có thẩm quyền",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art37:Cl1",
            }
        ],
        "gold_answer_summary": "Trái pháp luật. Anh Nam bị tai nạn lao động mới điều trị tháng thứ 3 (chưa đủ mốc 12 tháng liên tục của HĐ không xác định thời hạn tại Điều 36.1.b), nên rơi thẳng vào điều cấm đơn phương chấm dứt tại khoản 1 Điều 37 BLLĐ 2019.",
        "verification_notes": "Ngoại lệ Điều 37.1 (tai nạn lao động đang điều trị).",
    },
    {
        "id": "BENCH_070",
        "category": "Q3_exception",
        "actor_role": "employer",
        "query": "Chị Hoa là Phó Chủ tịch công đoàn cơ sở của công ty (thành viên ban lãnh đạo tổ chức đại diện NLĐ tại cơ sở). Chị thường xuyên không hoàn thành công việc theo đúng quy chế đánh giá hợp lệ. Công ty gửi văn bản báo trước 45 ngày (HĐ không xác định thời hạn) rồi tự ra quyết định đơn phương chấm dứt hợp đồng mà không hề thỏa thuận bằng văn bản với ban lãnh đạo công đoàn cơ sở và cũng không báo cáo cơ quan quản lý lao động cấp tỉnh. Quyết định này có hợp pháp không?",
        "event_date": "2026-04-21",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art177:Cl3",
            "45-2019-QH14:v2021:Art36:Cl1:Pta",
            "45-2019-QH14:v2021:Art39",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ER_LEGAL_GROUND",
                "description": "Có căn cứ KPI và báo trước 45 ngày",
                "expected_status": "SATISFIED",
                "supporting_citation": "45-2019-QH14:v2021:Art36:Cl1:Pta",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_UNION_REPRESENTATIVE_PROTECTION",
                "description": "Đơn phương chấm dứt với thành viên ban lãnh đạo tổ chức đại diện NLĐ tại cơ sở bắt buộc thỏa thuận bằng văn bản với ban lãnh đạo tổ chức đó; nếu không thỏa thuận được phải báo cáo cơ quan chuyên môn về lao động thuộc UBND cấp tỉnh và chờ sau 30 ngày",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art177:Cl3",
            }
        ],
        "gold_answer_summary": "Trái pháp luật. Chị Hoa là thành viên ban lãnh đạo tổ chức đại diện NLĐ tại cơ sở nên được bảo vệ đặc biệt theo khoản 3 Điều 177 BLLĐ 2019: công ty bắt buộc phải thỏa thuận bằng văn bản với ban lãnh đạo tổ chức đại diện NLĐ; nếu không thỏa thuận được phải báo cáo cơ quan chuyên môn về lao động thuộc UBND cấp tỉnh và chỉ được quyết định sau 30 ngày.",
        "verification_notes": "Ngoại lệ bảo vệ cán bộ công đoàn tại Điều 177.3.",
    },
    {
        "id": "BENCH_071",
        "category": "Q3_exception",
        "actor_role": "employer",
        "query": "Công ty muốn kỷ luật sa thải anh Bảo (Ủy viên Ban chấp hành công đoàn cơ sở) do anh trộm cắp tài sản công ty. Công ty đã họp xử lý kỷ luật đúng trình tự và đã gửi văn bản đề nghị thỏa thuận với Ban chấp hành công đoàn cơ sở nhưng Ban chấp hành không đồng ý. Công ty bèn báo cáo sự việc cho Sở quản lý lao động thuộc UBND cấp tỉnh và chờ đúng 35 ngày sau ngày báo cáo mới ban hành quyết định sa thải. Quy trình đối với cán bộ công đoàn này có hợp pháp không?",
        "event_date": "2026-05-29",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "LEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art177:Cl3",
            "45-2019-QH14:v2021:Art125:Cl1",
            "45-2019-QH14:v2021:Art122:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_DISMISSAL_GROUND",
                "description": "Trộm cắp tại nơi làm việc thuộc Điều 125.1 và đã họp kỷ luật đúng thủ tục",
                "expected_status": "SATISFIED",
                "supporting_citation": "45-2019-QH14:v2021:Art125:Cl1",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_UNION_REPRESENTATIVE_PROTECTION",
                "description": "Đã thỏa thuận nhưng không thành, đã báo cáo cơ quan chuyên môn về lao động thuộc UBND cấp tỉnh và chờ quá 30 ngày (35 ngày) mới ra quyết định",
                "expected_status": "TRIGGERED_WAIVED",
                "supporting_citation": "45-2019-QH14:v2021:Art177:Cl3",
            }
        ],
        "gold_answer_summary": "Đúng pháp luật. Khoản 3 Điều 177 BLLĐ 2019 không cấm tuyệt đối mà đặt cơ chế bảo vệ theo trình tự: khi không thỏa thuận được bằng văn bản với ban lãnh đạo tổ chức đại diện NLĐ tại cơ sở, công ty đã báo cáo cơ quan chuyên môn về lao động thuộc UBND cấp tỉnh và chờ đủ sau 30 ngày (35 ngày) mới ban hành quyết định là đúng luật.",
        "verification_notes": "Cặp đối chiếu tinh tế với BENCH_070: Điều 177.3 cho phép ra quyết định sau 30 ngày kể từ ngày báo cáo cơ quan lao động cấp tỉnh!",
    },
    {
        "id": "BENCH_072",
        "category": "Q3_exception",
        "actor_role": "employer",
        "query": "Anh Hải ký hợp đồng lao động không xác định thời hạn, tự ý nghỉ làm liên tục 06 ngày làm việc từ thứ Hai đến hết thứ Bảy tuần đó mà không xin phép và không có bất kỳ lý do chính đáng nào. Ngay ngày làm việc kế tiếp, công ty ban hành văn bản đơn phương chấm dứt hợp đồng lao động có hiệu lực ngay mà không báo trước 45 ngày. Công ty làm vậy có đúng luật không?",
        "event_date": "2026-04-06",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "LEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art36:Cl1:Pte",
            "45-2019-QH14:v2021:Art36:Cl3",
            "45-2019-QH14:v2021:Art45:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ER_LEGAL_GROUND",
                "description": "NLĐ tự ý bỏ việc không lý do chính đáng từ 05 ngày làm việc liên tục trở lên (6 ngày)",
                "expected_status": "SATISFIED",
                "supporting_citation": "45-2019-QH14:v2021:Art36:Cl1:Pte",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_EMPLOYER_NO_NOTICE_NEEDED",
                "description": "Khoản 3 Điều 36 miễn nghĩa vụ báo trước cho NSDLĐ khi chấm dứt theo điểm e khoản 1 Điều 36",
                "expected_status": "TRIGGERED_WAIVED",
                "supporting_citation": "45-2019-QH14:v2021:Art36:Cl3",
            }
        ],
        "gold_answer_summary": "Đúng pháp luật. Anh Hải tự ý bỏ việc 06 ngày làm việc liên tục (>= 5 ngày làm việc liên tục) không có lý do chính đáng thuộc điểm e khoản 1 Điều 36; theo khoản 3 Điều 36, công ty được quyền đơn phương chấm dứt ngay mà không cần báo trước 45 ngày.",
        "verification_notes": "Ngoại lệ miễn báo trước của NSDLĐ tại Điều 36.3 (điểm e).",
    },
    {
        "id": "BENCH_073",
        "category": "Q3_exception",
        "actor_role": "employer",
        "query": "Chị Linh nghỉ làm liên tục 05 ngày làm việc nhưng trong 05 ngày đó chị bị sốt xuất huyết phải nằm viện điều trị và có giấy xác nhận hợp lệ của bệnh viện tuyến huyện. Công ty vẫn lấy lý do chị nghỉ 05 ngày liên tục để đơn phương chấm dứt hợp đồng không báo trước. Quyết định của công ty có hợp pháp không?",
        "event_date": "2026-06-15",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art36:Cl1:Pte",
            "45-2019-QH14:v2021:Art125:Cl4",
            "45-2019-QH14:v2021:Art37:Cl1",
            "45-2019-QH14:v2021:Art39",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ER_LEGAL_GROUND",
                "description": "Bản thân bị ốm có xác nhận của cơ sở khám bệnh, chữa bệnh có thẩm quyền là lý do chính đáng (Điều 125.4), nên không thuộc điểm e khoản 1 Điều 36",
                "expected_status": "VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art125:Cl4",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_ILLNESS_ACCIDENT_TREATMENT",
                "description": "NLĐ đang ốm đau có xác nhận y tế hợp lệ vừa có lý do chính đáng vừa thuộc diện cấm đơn phương chấm dứt theo Điều 37.1",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art37:Cl1",
            }
        ],
        "gold_answer_summary": "Trái pháp luật. Nghỉ do bản thân bị ốm có xác nhận của cơ sở khám chữa bệnh có thẩm quyền được pháp luật công nhận là lý do chính đáng (khoản 4 Điều 125 BLLĐ và điểm b khoản 1 Điều 8 NĐ 145/2020), nên không thể áp dụng điểm e khoản 1 Điều 36 và còn vi phạm điều cấm tại Điều 37.1.",
        "verification_notes": "Bẫy lý do chính đáng: ốm có giấy xác nhận bệnh viện loại trừ điểm e Điều 36.1!",
    },
    {
        "id": "BENCH_074",
        "category": "Q3_exception",
        "actor_role": "employer",
        "query": "Anh Kiên hết thời hạn tạm hoãn hợp đồng lao động (sau khi hoàn thành nghĩa vụ quân sự) nhưng quá 18 ngày kể từ ngày hết thời hạn tạm hoãn anh vẫn không có mặt tại nơi làm việc và hai bên cũng không có thỏa thuận gia hạn thời gian quay lại. Công ty ra văn bản đơn phương chấm dứt hợp đồng lao động ngay mà không cần báo trước 45 ngày. Công ty làm vậy có đúng pháp luật không?",
        "event_date": "2026-03-19",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "LEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art31",
            "45-2019-QH14:v2021:Art36:Cl1:Ptd",
            "45-2019-QH14:v2021:Art36:Cl3",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ER_LEGAL_GROUND",
                "description": "NLĐ không có mặt tại nơi làm việc trong thời hạn 15 ngày kể từ ngày hết thời hạn tạm hoãn (Điều 31 và Điều 36.1.d)",
                "expected_status": "SATISFIED",
                "supporting_citation": "45-2019-QH14:v2021:Art36:Cl1:Ptd",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_EMPLOYER_NO_NOTICE_NEEDED",
                "description": "Khoản 3 Điều 36 miễn nghĩa vụ báo trước khi NSDLĐ đơn phương chấm dứt theo điểm d khoản 1 Điều 36",
                "expected_status": "TRIGGERED_WAIVED",
                "supporting_citation": "45-2019-QH14:v2021:Art36:Cl3",
            }
        ],
        "gold_answer_summary": "Đúng pháp luật. Theo Điều 31 BLLĐ 2019, NLĐ phải có mặt tại nơi làm việc trong 15 ngày kể từ ngày hết thời hạn tạm hoãn (trừ khi có thỏa thuận khác). Quá 18 ngày không có mặt nên công ty có quyền đơn phương chấm dứt theo điểm d khoản 1 Điều 36 và được miễn báo trước theo khoản 3 Điều 36.",
        "verification_notes": "Ngoại lệ miễn báo trước điểm d Điều 36.1 + Điều 36.3 + Điều 31.",
    },
    {
        "id": "BENCH_075",
        "category": "Q3_exception",
        "actor_role": "employee",
        "query": "Chị Lan ký hợp đồng không xác định thời hạn làm nhân viên kế toán. Công ty nợ lương của chị suốt 02 tháng liên tiếp mà không phải do bất khả kháng. Chị Lan nộp thông báo nghỉ việc ngay lập tức mà không báo trước 45 ngày. Việc chị Lan nghỉ ngay không báo trước có hợp pháp không?",
        "event_date": "2026-04-04",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "LEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art35:Cl2:Ptb",
        ],
        "required_conditions": [
            {
                "condition_id": "C_EE_UNILATERAL_GROUND_AND_NOTICE",
                "description": "Thông thường HĐ không xác định thời hạn phải báo trước 45 ngày, trừ các trường hợp khoản 2 Điều 35",
                "expected_status": "SATISFIED",
                "supporting_citation": "45-2019-QH14:v2021:Art35:Cl2:Ptb",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_EMPLOYEE_NO_NOTICE_NEEDED",
                "description": "Không được trả đủ lương hoặc trả lương không đúng thời hạn (trừ trường hợp bất khả kháng Điều 97.4) -> NLĐ được đơn phương chấm dứt không cần báo trước",
                "expected_status": "TRIGGERED_WAIVED",
                "supporting_citation": "45-2019-QH14:v2021:Art35:Cl2:Ptb",
            }
        ],
        "gold_answer_summary": "Đúng pháp luật. Theo điểm b khoản 2 Điều 35 BLLĐ 2019, khi không được trả đủ lương hoặc trả lương không đúng thời hạn (không thuộc bất khả kháng tại Điều 97.4), NLĐ có quyền đơn phương chấm dứt HĐLĐ ngay mà không cần báo trước 45 ngày.",
        "verification_notes": "Ngoại lệ miễn báo trước NLĐ tại Điều 35.2.b.",
    },
    {
        "id": "BENCH_076",
        "category": "Q3_exception",
        "actor_role": "employee",
        "query": "Anh Minh ký hợp đồng 24 tháng làm kỹ sư thiết kế tại chi nhánh Quận 1 TP.HCM. Đột nhiên công ty tự ý điều chuyển anh vĩnh viễn xuống làm công nhân bốc xếp tại kho Bình Dương mà không thỏa thuận sửa hợp đồng và không thuộc trường hợp tạm chuyển công việc theo Điều 29. Anh Minh lập tức nghỉ việc ngay không báo trước 30 ngày. Anh Minh nghỉ vậy có hợp pháp không?",
        "event_date": "2026-05-07",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "LEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art35:Cl2:Pta",
        ],
        "required_conditions": [
            {
                "condition_id": "C_EE_UNILATERAL_GROUND_AND_NOTICE",
                "description": "Công ty không bố trí đúng công việc, địa điểm làm việc đã thỏa thuận (và không thuộc ngoại lệ tạm chuyển Điều 29)",
                "expected_status": "SATISFIED",
                "supporting_citation": "45-2019-QH14:v2021:Art35:Cl2:Pta",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_EMPLOYEE_NO_NOTICE_NEEDED",
                "description": "Điểm a khoản 2 Điều 35 cho phép NLĐ nghỉ ngay không cần báo trước khi không được bố trí đúng công việc, địa điểm làm việc đã thỏa thuận",
                "expected_status": "TRIGGERED_WAIVED",
                "supporting_citation": "45-2019-QH14:v2021:Art35:Cl2:Pta",
            }
        ],
        "gold_answer_summary": "Đúng pháp luật. Theo điểm a khoản 2 Điều 35 BLLĐ 2019, NLĐ không được bố trí đúng công việc, địa điểm làm việc đã thỏa thuận trong HĐLĐ (trừ trường hợp Điều 29) có quyền đơn phương chấm dứt hợp đồng ngay lập tức không cần báo trước.",
        "verification_notes": "Ngoại lệ Điều 35.2.a.",
    },
    {
        "id": "BENCH_077",
        "category": "Q3_exception",
        "actor_role": "employee",
        "query": "Chị Nga bị trưởng bộ phận có hành vi quấy rối tình dục tại nơi làm việc (có tin nhắn và nhân chứng xác thực). Chị ký hợp đồng không xác định thời hạn nhưng quyết định nghỉ việc ngay hôm sau mà không báo trước 45 ngày. Việc nghỉ ngay của chị Nga có bị coi là đơn phương trái pháp luật không?",
        "event_date": "2026-04-26",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "LEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art35:Cl2:Ptd",
        ],
        "required_conditions": [
            {
                "condition_id": "C_EE_UNILATERAL_GROUND_AND_NOTICE",
                "description": "NLĐ bị quấy rối tình dục tại nơi làm việc được miễn toàn bộ thời hạn báo trước",
                "expected_status": "SATISFIED",
                "supporting_citation": "45-2019-QH14:v2021:Art35:Cl2:Ptd",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_EMPLOYEE_NO_NOTICE_NEEDED",
                "description": "Điểm d khoản 2 Điều 35 miễn báo trước khi NLĐ bị quấy rối tình dục tại nơi làm việc",
                "expected_status": "TRIGGERED_WAIVED",
                "supporting_citation": "45-2019-QH14:v2021:Art35:Cl2:Ptd",
            }
        ],
        "gold_answer_summary": "Không trái pháp luật (hoàn toàn hợp pháp). Theo điểm d khoản 2 Điều 35 BLLĐ 2019, người lao động bị quấy rối tình dục tại nơi làm việc có quyền đơn phương chấm dứt HĐLĐ ngay mà không cần báo trước.",
        "verification_notes": "Ngoại lệ Điều 35.2.d.",
    },
    {
        "id": "BENCH_078",
        "category": "Q3_exception",
        "actor_role": "employee",
        "query": "Anh Hùng bị quản đốc xưởng thường xuyên chửi bới xúc phạm danh dự nặng nề và đánh đập khi có sai sót trong dây chuyền. Anh Hùng ký hợp đồng 36 tháng nhưng bỏ nghỉ ngay không báo trước 30 ngày. Anh Hùng có bị công ty đòi bồi thường vì không báo trước không?",
        "event_date": "2026-03-27",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "LEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art35:Cl2:Ptc",
        ],
        "required_conditions": [
            {
                "condition_id": "C_EE_UNILATERAL_GROUND_AND_NOTICE",
                "description": "Bị NSDLĐ ngược đãi, đánh đập hoặc có lời nói, hành vi nhục mạ làm ảnh hưởng sức khỏe, nhân phẩm, danh dự",
                "expected_status": "SATISFIED",
                "supporting_citation": "45-2019-QH14:v2021:Art35:Cl2:Ptc",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_EMPLOYEE_NO_NOTICE_NEEDED",
                "description": "Điểm c khoản 2 Điều 35 miễn báo trước khi bị ngược đãi, đánh đập, nhục mạ",
                "expected_status": "TRIGGERED_WAIVED",
                "supporting_citation": "45-2019-QH14:v2021:Art35:Cl2:Ptc",
            }
        ],
        "gold_answer_summary": "Không phải bồi thường (nghỉ việc hoàn toàn hợp pháp). Theo điểm c khoản 2 Điều 35 BLLĐ 2019, người lao động bị ngược đãi, đánh đập hoặc có lời nói, hành vi nhục mạ, hành vi làm ảnh hưởng đến sức khỏe, nhân phẩm, danh dự có quyền đơn phương chấm dứt HĐLĐ ngay mà không cần báo trước.",
        "verification_notes": "Ngoại lệ Điều 35.2.c.",
    },
    {
        "id": "BENCH_079",
        "category": "Q3_exception",
        "actor_role": "employee",
        "query": "Chị Mai đang mang thai tháng thứ 5 (ký hợp đồng không xác định thời hạn) và có giấy xác nhận của bệnh viện phụ sản có thẩm quyền khuyến cáo tiếp tục làm việc sẽ ảnh hưởng xấu đến thai nhi. Chị gửi thông báo kèm giấy xác nhận của bệnh viện cho công ty để chấm dứt hợp đồng ngay sau 02 ngày mà không chờ đủ 45 ngày. Chị Mai làm vậy có đúng luật không?",
        "event_date": "2026-05-18",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "LEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art35:Cl2:Ptdd",
            "45-2019-QH14:v2021:Art138:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_EE_UNILATERAL_GROUND_AND_NOTICE",
                "description": "Có xác nhận của cơ sở khám bệnh, chữa bệnh có thẩm quyền về việc tiếp tục làm việc ảnh hưởng xấu tới thai nhi và đã thông báo kèm xác nhận cho NSDLĐ",
                "expected_status": "SATISFIED",
                "supporting_citation": "45-2019-QH14:v2021:Art138:Cl1",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_PREGNANT_DOCTOR_ADVICE",
                "description": "Điểm đ khoản 2 Điều 35 và khoản 1 Điều 138 cho phép lao động nữ mang thai nghỉ theo chỉ định y tế không cần báo trước theo thời hạn thông thường",
                "expected_status": "TRIGGERED_WAIVED",
                "supporting_citation": "45-2019-QH14:v2021:Art35:Cl2:Ptdd",
            }
        ],
        "gold_answer_summary": "Đúng pháp luật. Theo điểm đ khoản 2 Điều 35 và khoản 1 Điều 138 BLLĐ 2019, lao động nữ mang thai có xác nhận của cơ sở khám chữa bệnh có thẩm quyền về việc tiếp tục làm việc ảnh hưởng xấu tới thai nhi có quyền đơn phương chấm dứt HĐLĐ mà không cần báo trước 45 ngày, chỉ cần thông báo kèm giấy xác nhận cho NSDLĐ.",
        "verification_notes": "Ngoại lệ Điều 35.2.đ + Điều 138.1.",
    },
    {
        "id": "BENCH_080",
        "category": "Q3_exception",
        "actor_role": "employee",
        "query": "Cô Hạnh ký hợp đồng không xác định thời hạn, đến tháng 04/2026 đã đủ tuổi nghỉ hưu theo Điều 169 Bộ luật Lao động (và hai bên không có thỏa thuận làm tiếp). Cô Hạnh muốn nghỉ ngay mà không cần báo trước 45 ngày. Cô Hạnh có quyền đơn phương chấm dứt không cần báo trước không?",
        "event_date": "2026-04-15",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "LEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art35:Cl2:Pte",
        ],
        "required_conditions": [
            {
                "condition_id": "C_EE_UNILATERAL_GROUND_AND_NOTICE",
                "description": "NLĐ đủ tuổi nghỉ hưu theo Điều 169 (trừ khi có thỏa thuận khác)",
                "expected_status": "SATISFIED",
                "supporting_citation": "45-2019-QH14:v2021:Art35:Cl2:Pte",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_EMPLOYEE_NO_NOTICE_NEEDED",
                "description": "Điểm e khoản 2 Điều 35 cho phép NLĐ đủ tuổi nghỉ hưu đơn phương chấm dứt không cần báo trước (khác với NSDLĐ vẫn phải báo trước tại Điều 36.1.đ!)",
                "expected_status": "TRIGGERED_WAIVED",
                "supporting_citation": "45-2019-QH14:v2021:Art35:Cl2:Pte",
            }
        ],
        "gold_answer_summary": "Có quyền (đúng pháp luật). Theo điểm e khoản 2 Điều 35 BLLĐ 2019, người lao động đủ tuổi nghỉ hưu theo Điều 169 (trừ trường hợp có thỏa thuận khác) có quyền đơn phương chấm dứt HĐLĐ mà không cần báo trước. Lưu ý sự bất đối xứng: NLĐ được miễn báo trước (Điều 35.2.e) nhưng nếu NSDLĐ chủ động chấm dứt vì NLĐ đủ tuổi hưu (Điều 36.1.đ) thì NSDLĐ vẫn phải báo trước!",
        "verification_notes": "Bất đối xứng kinh điển giữa Điều 35.2.e (NLĐ miễn báo trước) vs Điều 36.1.đ + 36.3 (NSDLĐ không được miễn báo trước)!",
    },
    {
        "id": "BENCH_081",
        "category": "Q3_exception",
        "actor_role": "employee",
        "query": "Khi phỏng vấn tuyển dụng, công ty cam kết sai sự thật về điều kiện làm việc an toàn và chế độ bảo hiểm bắt buộc (vi phạm nghĩa vụ cung cấp thông tin trung thực tại khoản 1 Điều 16), ảnh hưởng trực tiếp đến việc thực hiện hợp đồng 24 tháng của anh Lâm. Phát hiện sự việc sau 2 tháng làm việc, anh Lâm nghỉ ngay mà không báo trước 30 ngày. Việc anh Lâm nghỉ ngay có hợp pháp không?",
        "event_date": "2026-06-09",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "LEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art35:Cl2:Ptg",
            "45-2019-QH14:v2021:Art16:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_EE_UNILATERAL_GROUND_AND_NOTICE",
                "description": "NSDLĐ cung cấp thông tin không trung thực theo Điều 16.1 làm ảnh hưởng đến việc thực hiện HĐLĐ",
                "expected_status": "SATISFIED",
                "supporting_citation": "45-2019-QH14:v2021:Art35:Cl2:Ptg",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_EMPLOYEE_NO_NOTICE_NEEDED",
                "description": "Điểm g khoản 2 Điều 35 miễn báo trước khi NSDLĐ cung cấp thông tin không trung thực ảnh hưởng việc thực hiện HĐLĐ",
                "expected_status": "TRIGGERED_WAIVED",
                "supporting_citation": "45-2019-QH14:v2021:Art35:Cl2:Ptg",
            }
        ],
        "gold_answer_summary": "Đúng pháp luật. Theo điểm g khoản 2 Điều 35 BLLĐ 2019, khi NSDLĐ cung cấp thông tin không trung thực theo khoản 1 Điều 16 làm ảnh hưởng đến việc thực hiện HĐLĐ thì NLĐ có quyền đơn phương chấm dứt hợp đồng ngay mà không cần báo trước.",
        "verification_notes": "Ngoại lệ Điều 35.2.g (bất đối xứng với Điều 36.1.g nơi NSDLĐ vẫn phải báo trước).",
    },
    {
        "id": "BENCH_082",
        "category": "Q3_exception",
        "actor_role": "employee",
        "query": "Anh Hoàng là cơ trưởng (thành viên tổ lái tàu bay) của một hãng hàng không Việt Nam, ký hợp đồng lao động không xác định thời hạn. Tháng 04/2026, anh gửi đơn xin nghỉ việc và báo trước đúng 45 ngày rồi nghỉ (không thuộc trường hợp miễn báo trước). Việc anh Hoàng báo trước 45 ngày có đúng luật không?",
        "event_date": "2026-04-08",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art35:Cl1:Ptd",
            "145-2020-ND-CP:v2021:Art07:Cl1:Pta",
            "145-2020-ND-CP:v2021:Art07:Cl2:Pta",
            "45-2019-QH14:v2021:Art39",
        ],
        "required_conditions": [
            {
                "condition_id": "C_EE_UNILATERAL_GROUND_AND_NOTICE",
                "description": "Thành viên tổ lái tàu bay ký HĐ không xác định thời hạn phải báo trước ít nhất 120 ngày (báo 45 ngày là thiếu 75 ngày)",
                "expected_status": "VIOLATED",
                "supporting_citation": "145-2020-ND-CP:v2021:Art07:Cl2:Pta",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_SPECIAL_OCCUPATION_NOTICE",
                "description": "Tổ lái tàu bay thuộc ngành nghề đặc thù theo điểm a khoản 1 Điều 7 NĐ 145/2020 -> bắt buộc báo trước ít nhất 120 ngày",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "145-2020-ND-CP:v2021:Art07:Cl1:Pta",
            }
        ],
        "gold_answer_summary": "Trái pháp luật. Thành viên tổ lái tàu bay thuộc danh mục ngành, nghề đặc thù tại điểm a khoản 1 Điều 7 NĐ 145/2020/NĐ-CP (hướng dẫn điểm d khoản 1 Điều 35 BLLĐ). Với HĐ không xác định thời hạn, anh Hoàng bắt buộc phải báo trước ít nhất 120 ngày chứ không phải 45 ngày.",
        "verification_notes": "Bẫy ngành đặc thù NĐ 145 Điều 7 (phi công — 120 ngày).",
    },
    {
        "id": "BENCH_083",
        "category": "Q3_exception",
        "actor_role": "employer",
        "query": "Ông Khánh là Giám đốc điều hành (người quản lý doanh nghiệp theo Luật Doanh nghiệp) của một công ty cổ phần theo hợp đồng lao động 24 tháng. Công ty có căn cứ hợp lệ theo Điều 36.1 để đơn phương chấm dứt hợp đồng với ông Khánh và gửi văn bản báo trước 30 ngày. Việc công ty báo trước 30 ngày cho Giám đốc điều hành có đúng luật không?",
        "event_date": "2026-05-14",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art36:Cl2:Ptd",
            "145-2020-ND-CP:v2021:Art07:Cl1:Ptb",
            "145-2020-ND-CP:v2021:Art07:Cl2:Pta",
            "45-2019-QH14:v2021:Art39",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ER_NOTICE_PERIOD",
                "description": "Người quản lý doanh nghiệp ký HĐ từ 12 tháng trở lên phải báo trước ít nhất 120 ngày (báo 30 ngày là vi phạm)",
                "expected_status": "VIOLATED",
                "supporting_citation": "145-2020-ND-CP:v2021:Art07:Cl2:Pta",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_SPECIAL_OCCUPATION_NOTICE",
                "description": "Người quản lý doanh nghiệp theo Luật Doanh nghiệp thuộc điểm b khoản 1 Điều 7 NĐ 145/2020 -> báo trước tối thiểu 120 ngày cho HĐ >= 12 tháng",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "145-2020-ND-CP:v2021:Art07:Cl1:Ptb",
            }
        ],
        "gold_answer_summary": "Trái pháp luật. Giám đốc là người quản lý doanh nghiệp theo Luật Doanh nghiệp nên thuộc công việc đặc thù tại điểm b khoản 1 Điều 7 NĐ 145/2020/NĐ-CP. Với HĐLĐ xác định thời hạn 24 tháng (>= 12 tháng), công ty phải báo trước ít nhất 120 ngày chứ không phải 30 ngày.",
        "verification_notes": "Bẫy ngành đặc thù từ phía NSDLĐ (người quản lý doanh nghiệp — 120 ngày).",
    },
    {
        "id": "BENCH_084",
        "category": "Q3_exception",
        "actor_role": "employee",
        "query": "Anh Hải là thuyền viên thuộc thuyền bộ làm việc trên tàu biển Việt Nam chạy tuyến quốc tế, ký hợp đồng lao động thời hạn 08 tháng. Anh muốn đơn phương chấm dứt hợp đồng lao động trước hạn (không có lý do miễn báo trước) nên đã báo trước 10 ngày làm việc rồi nghỉ. Anh Hải báo trước như vậy có đủ thời hạn theo luật không?",
        "event_date": "2026-06-01",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art35:Cl1:Ptd",
            "145-2020-ND-CP:v2021:Art07:Cl1:Ptc",
            "145-2020-ND-CP:v2021:Art07:Cl2:Ptb",
            "45-2019-QH14:v2021:Art39",
        ],
        "required_conditions": [
            {
                "condition_id": "C_EE_UNILATERAL_GROUND_AND_NOTICE",
                "description": "Thuyền viên tàu chạy tuyến quốc tế ký HĐ dưới 12 tháng (8 tháng) phải báo trước ít nhất 1/4 thời hạn HĐ = 2 tháng (~60 ngày), không phải 3 ngày làm việc hay 10 ngày",
                "expected_status": "VIOLATED",
                "supporting_citation": "145-2020-ND-CP:v2021:Art07:Cl2:Ptb",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_SPECIAL_OCCUPATION_NOTICE",
                "description": "Thuyền viên tàu hoạt động nước ngoài thuộc điểm c khoản 1 Điều 7 NĐ 145/2020 -> HĐ < 12 tháng phải báo trước ít nhất 1/4 thời hạn hợp đồng",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "145-2020-ND-CP:v2021:Art07:Cl2:Ptb",
            }
        ],
        "gold_answer_summary": "Trái pháp luật. Thuyền viên tàu Việt Nam hoạt động ở nước ngoài thuộc ngành nghề đặc thù (điểm c khoản 1 Điều 7 NĐ 145/2020). Với HĐ thời hạn 08 tháng (<12 tháng), thời hạn báo trước tối thiểu là 1/4 thời hạn hợp đồng (tức 02 tháng), không áp dụng mức 03 ngày làm việc thông thường; báo trước 10 ngày là vi phạm.",
        "verification_notes": "Kiểm tra trực tiếp điểm b khoản 2 Điều 7 NĐ 145/2020 (1/4 thời hạn HĐ cho HĐ < 12 tháng).",
    },
    {
        "id": "BENCH_085",
        "category": "Q3_exception",
        "actor_role": "employee",
        "query": "Anh Tín là kỹ sư bảo dưỡng tàu bay (ngành nghề đặc thù) ký hợp đồng không xác định thời hạn. Tháng 05/2026 anh bị hãng hàng không nợ lương suốt 2 tháng liền (không do bất khả kháng). Anh Tín quyết định đơn phương chấm dứt hợp đồng ngay lập tức không báo trước 120 ngày. Anh Tín có được quyền nghỉ ngay không cần báo trước 120 ngày không?",
        "event_date": "2026-05-24",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "LEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art35:Cl2:Ptb",
            "145-2020-ND-CP:v2021:Art07:Cl1:Pta",
        ],
        "required_conditions": [
            {
                "condition_id": "C_EE_UNILATERAL_GROUND_AND_NOTICE",
                "description": "Dù là ngành đặc thù (Điều 7 NĐ 145), nhưng khi NSDLĐ không trả đủ lương đúng hạn thì vẫn được hưởng quyền miễn báo trước tại Điều 35.2.b",
                "expected_status": "SATISFIED",
                "supporting_citation": "45-2019-QH14:v2021:Art35:Cl2:Ptb",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_SPECIAL_OCCUPATION_NOTICE",
                "description": "Kỹ thuật bảo dưỡng tàu bay là ngành đặc thù báo trước 120 ngày khi nghỉ theo khoản 1 Điều 35",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "145-2020-ND-CP:v2021:Art07:Cl1:Pta",
            },
            {
                "exception_id": "E_EMPLOYEE_NO_NOTICE_NEEDED",
                "description": "Quyền đơn phương không cần báo trước do không trả đủ lương đúng hạn tại khoản 2 Điều 35 loại trừ nghĩa vụ báo trước của cả khoản 1 (kể cả ngành đặc thù)",
                "expected_status": "TRIGGERED_WAIVED",
                "supporting_citation": "45-2019-QH14:v2021:Art35:Cl2:Ptb",
            },
        ],
        "gold_answer_summary": "Có quyền (đúng pháp luật). Thời hạn báo trước đặc thù 120 ngày tại Điều 7 NĐ 145/2020 chỉ hướng dẫn cho điểm d khoản 1 Điều 35 (nghỉ bình thường). Khi bị nợ lương không đúng hạn, anh Tín thuộc khoản 2 Điều 35 BLLĐ 2019 nên được quyền đơn phương chấm dứt ngay không cần báo trước.",
        "verification_notes": "Tương tác ngoại lệ chồng ngoại lệ cực sâu: Điều 35.2.b thắng Điều 7 NĐ 145!",
    },
    {
        "id": "BENCH_086",
        "category": "Q3_exception",
        "actor_role": "employer",
        "query": "Chị Duyên có hành vi biển thủ tiền quỹ của công ty (đủ chứng cứ rõ ràng thuộc Điều 125.1). Tuy nhiên, thời điểm công ty dự định họp xử lý kỷ luật sa thải vào tháng 04/2026 thì chị Duyên đang nuôi con 09 tháng tuổi. Công ty vẫn tổ chức họp đúng thủ tục và ra quyết định sa thải chị Duyên. Quyết định sa thải này có hợp pháp không?",
        "event_date": "2026-04-22",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art122:Cl4:Ptd",
            "45-2019-QH14:v2021:Art137:Cl3",
            "45-2019-QH14:v2021:Art125:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_DISMISSAL_GROUND",
                "description": "Hành vi tham ô/biển thủ thuộc căn cứ sa thải Điều 125.1",
                "expected_status": "SATISFIED",
                "supporting_citation": "45-2019-QH14:v2021:Art125:Cl1",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_DISCIPLINARY_PROHIBITED_PERIODS",
                "description": "Điểm d khoản 4 Điều 122 cấm xử lý kỷ luật lao động trong thời gian NLĐ đang nuôi con dưới 12 tháng tuổi",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art122:Cl4:Ptd",
            },
            {
                "exception_id": "E_MATERNITY_AND_CHILD_UNDER_12M",
                "description": "Khoản 3 Điều 137 nghiêm cấm sa thải NLĐ vì lý do nuôi con dưới 12 tháng tuổi và trong thời gian bảo vệ",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art137:Cl3",
            },
        ],
        "gold_answer_summary": "Trái pháp luật. Dù có đủ căn cứ sa thải theo Điều 125.1, nhưng theo điểm d khoản 4 Điều 122 BLLĐ 2019, NSDLĐ không được xử lý kỷ luật lao động đối với NLĐ đang nuôi con dưới 12 tháng tuổi (công ty chỉ được xử lý sau khi hết thời gian này theo quy định kéo dài thời hiệu tại Điều 123.2).",
        "verification_notes": "Ngoại lệ cấm xử lý kỷ luật Điều 122.4.d.",
    },
    {
        "id": "BENCH_087",
        "category": "Q3_exception",
        "actor_role": "employer",
        "query": "Anh Cường bị phát hiện cố ý gây thương tích cho đồng nghiệp tại công ty và đang bị cơ quan công an tạm giữ để điều tra xác minh hành vi vi phạm. Ngay trong thời gian anh Cường đang bị tạm giữ và chưa có kết luận điều tra, công ty mở cuộc họp kỷ luật vắng mặt và ban hành quyết định sa thải anh Cường. Quyết định sa thải vào thời điểm này có đúng luật không?",
        "event_date": "2026-05-12",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art122:Cl4:Ptb",
            "45-2019-QH14:v2021:Art122:Cl4:Ptc",
            "45-2019-QH14:v2021:Art125:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_DISMISSAL_GROUND",
                "description": "Cố ý gây thương tích tại nơi làm việc thuộc nhóm hành vi Điều 125.1",
                "expected_status": "SATISFIED",
                "supporting_citation": "45-2019-QH14:v2021:Art125:Cl1",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_DISCIPLINARY_PROHIBITED_PERIODS",
                "description": "Điểm b và điểm c khoản 4 Điều 122 cấm xử lý KLLĐ khi NLĐ đang bị tạm giữ, tạm giam hoặc đang chờ kết quả cơ quan có thẩm quyền điều tra xác minh hành vi khoản 1, 2 Điều 125",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art122:Cl4:Ptb",
            }
        ],
        "gold_answer_summary": "Trái pháp luật. Theo điểm b và điểm c khoản 4 Điều 122 BLLĐ 2019, doanh nghiệp bị cấm xử lý kỷ luật lao động trong thời gian NLĐ đang bị tạm giữ, tạm giam hoặc đang chờ kết quả điều tra xác minh, kết luận của cơ quan có thẩm quyền đối với hành vi vi phạm tại khoản 1 và khoản 2 Điều 125.",
        "verification_notes": "Ngoại lệ Điều 122.4.b và c.",
    },
    {
        "id": "BENCH_088",
        "category": "Q3_exception",
        "actor_role": "employer",
        "query": "Anh Toàn vi phạm tiết lộ bí mật công nghệ (đã quy định trong nội quy lao động). Đúng lúc công ty chuẩn bị xử lý kỷ luật thì anh Toàn bị đau ruột thừa phải nghỉ ốm điều trị tại bệnh viện theo giấy chỉ định bác sĩ. Công ty vẫn mở cuộc họp và ra quyết định sa thải ngay trong thời gian anh Toàn đang nghỉ ốm. Việc xử lý kỷ luật lúc này có hợp pháp không?",
        "event_date": "2026-06-07",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art122:Cl4:Pta",
            "45-2019-QH14:v2021:Art125:Cl2",
        ],
        "required_conditions": [
            {
                "condition_id": "C_DISMISSAL_GROUND",
                "description": "Tiết lộ bí mật công nghệ thuộc căn cứ sa thải Điều 125.2",
                "expected_status": "SATISFIED",
                "supporting_citation": "45-2019-QH14:v2021:Art125:Cl2",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_DISCIPLINARY_PROHIBITED_PERIODS",
                "description": "Điểm a khoản 4 Điều 122 cấm xử lý KLLĐ khi NLĐ đang nghỉ ốm đau, điều dưỡng hoặc nghỉ việc được NSDLĐ đồng ý",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art122:Cl4:Pta",
            }
        ],
        "gold_answer_summary": "Trái pháp luật. Theo điểm a khoản 4 Điều 122 BLLĐ 2019, không được xử lý kỷ luật lao động đối với NLĐ đang trong thời gian nghỉ ốm đau, điều dưỡng (công ty phải chờ anh Toàn hết thời gian nghỉ ốm mới tiến hành xử lý kỷ luật).",
        "verification_notes": "Ngoại lệ Điều 122.4.a.",
    },
    {
        "id": "BENCH_089",
        "category": "Q3_exception",
        "actor_role": "employer",
        "query": "Một nhân viên có hành vi trộm cắp tại xưởng nhưng sau đó bị cơ quan y tế xác định mắc bệnh tâm thần làm mất khả năng nhận thức và khả năng điều khiển hành vi vào thời điểm thực hiện hành vi vi phạm. Công ty có được phép ra quyết định sa thải người lao động này không?",
        "event_date": "2026-04-11",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art122:Cl5",
        ],
        "required_conditions": [
            {
                "condition_id": "C_DISMISSAL_GROUND",
                "description": "Mặc dù hành vi có dấu hiệu trộm cắp nhưng NLĐ mắc bệnh tâm thần mất khả năng nhận thức/điều khiển hành vi",
                "expected_status": "VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art122:Cl5",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_DISCIPLINARY_PROHIBITED_PERIODS",
                "description": "Khoản 5 Điều 122 cấm xử lý kỷ luật lao động đối với NLĐ vi phạm trong khi mắc bệnh tâm thần hoặc bệnh khác làm mất khả năng nhận thức hoặc điều khiển hành vi",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art122:Cl5",
            }
        ],
        "gold_answer_summary": "Không được phép (trái pháp luật). Theo khoản 5 Điều 122 BLLĐ 2019, cấm xử lý kỷ luật lao động đối với người lao động có hành vi vi phạm kỷ luật lao động trong khi mắc bệnh tâm thần hoặc một bệnh khác làm mất khả năng nhận thức hoặc khả năng điều khiển hành vi của mình.",
        "verification_notes": "Ngoại lệ loại trừ trách nhiệm kỷ luật tại Điều 122.5.",
    },
    {
        "id": "BENCH_090",
        "category": "Q3_exception",
        "actor_role": "employee",
        "query": "Ông Hòa đã làm việc thường xuyên tại doanh nghiệp được 18 năm (có 6 năm trước 2009 chưa tham gia BHTN). Đến tháng 03/2026, ông Hòa đủ điều kiện hưởng lương hưu theo Điều 169 và Luật Bảo hiểm xã hội nên chấm dứt hợp đồng lao động để nghỉ hưu. Ông Hòa có được công ty chi trả trợ cấp thôi việc cho 6 năm chưa đóng BHTN không?",
        "event_date": "2026-03-31",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art46:Cl1",
            "145-2020-ND-CP:v2021:Art08:Cl1:Pta",
        ],
        "required_conditions": [
            {
                "condition_id": "C_SEVERANCE_ELIGIBILITY",
                "description": "Làm việc thường xuyên từ đủ 12 tháng trở lên và chấm dứt hợp đồng lao động",
                "expected_status": "SATISFIED",
                "supporting_citation": "45-2019-QH14:v2021:Art46:Cl1",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_SEVERANCE_EXCLUSIONS",
                "description": "Khoản 1 Điều 46 BLLĐ và điểm a khoản 1 Điều 8 NĐ 145/2020 loại trừ trợ cấp thôi việc đối với NLĐ đủ điều kiện hưởng lương hưu theo Điều 169",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "145-2020-ND-CP:v2021:Art08:Cl1:Pta",
            }
        ],
        "gold_answer_summary": "Không được hưởng trợ cấp thôi việc. Khoản 1 Điều 46 BLLĐ 2019 và điểm a khoản 1 Điều 8 NĐ 145/2020/NĐ-CP quy định rõ ngoại lệ loại trừ trợ cấp thôi việc đối với trường hợp người lao động đủ điều kiện hưởng lương hưu theo Điều 169 BLLĐ và pháp luật BHXH.",
        "verification_notes": "Ngoại lệ loại trừ trợ cấp thôi việc khi đủ điều kiện lương hưu (Art46.1 + ND145 Art8.1.a).",
    },
    {
        "id": "BENCH_091",
        "category": "Q3_exception",
        "actor_role": "employee",
        "query": "Anh Dũng làm việc cho công ty được 5 năm (trong đó có 2 tháng thử việc chưa đóng BHTN), nhưng tháng 04/2026 anh tự ý bỏ việc 06 ngày làm việc liên tục không có lý do chính đáng nên bị công ty đơn phương chấm dứt hợp đồng theo điểm e khoản 1 Điều 36. Anh Dũng có được hưởng trợ cấp thôi việc cho 2 tháng thử việc không?",
        "event_date": "2026-04-20",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art46:Cl1",
            "145-2020-ND-CP:v2021:Art08:Cl1:Ptb",
            "45-2019-QH14:v2021:Art36:Cl1:Pte",
        ],
        "required_conditions": [
            {
                "condition_id": "C_SEVERANCE_ELIGIBILITY",
                "description": "Dù có thời gian làm việc >= 12 tháng và có 2 tháng thử việc, nhưng lý do chấm dứt thuộc diện loại trừ trợ cấp thôi việc",
                "expected_status": "VIOLATED",
                "supporting_citation": "145-2020-ND-CP:v2021:Art08:Cl1:Ptb",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_SEVERANCE_EXCLUSIONS",
                "description": "Điểm b khoản 1 Điều 8 NĐ 145/2020 và khoản 1 Điều 46 BLLĐ loại trừ trợ cấp thôi việc đối với NLĐ tự ý bỏ việc >= 05 ngày làm việc liên tục không có lý do chính đáng (Điều 36.1.e)",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "145-2020-ND-CP:v2021:Art08:Cl1:Ptb",
            }
        ],
        "gold_answer_summary": "Không được hưởng trợ cấp thôi việc. Theo khoản 1 Điều 46 BLLĐ 2019 và điểm b khoản 1 Điều 8 NĐ 145/2020/NĐ-CP, NLĐ tự ý bỏ việc không có lý do chính đáng từ 05 ngày làm việc liên tục trở lên theo điểm e khoản 1 Điều 36 thuộc trường hợp bị loại trừ khỏi trợ cấp thôi việc.",
        "verification_notes": "Ngoại lệ loại trừ trợ cấp thôi việc tại ND145 Art8.1.b + BLLĐ Art46.1.",
    },
    {
        "id": "BENCH_092",
        "category": "Q3_exception",
        "actor_role": "employee",
        "query": "Anh Phong làm việc tại công ty được 4 năm, bị công ty xử lý kỷ luật sa thải hợp pháp vào tháng 05/2026 do hành vi trộm cắp tài sản. Anh Phong yêu cầu công ty trả trợ cấp thôi việc cho thời gian thử việc 2 tháng trước đây chưa đóng BHTN. Yêu cầu này có được pháp luật chấp nhận không?",
        "event_date": "2026-05-15",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art46:Cl1",
            "45-2019-QH14:v2021:Art34:Cl8",
            "145-2020-ND-CP:v2021:Art08:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_SEVERANCE_ELIGIBILITY",
                "description": "Trợ cấp thôi việc chỉ áp dụng cho các khoản 1, 2, 3, 4, 6, 7, 9, 10 Điều 34 — KHÔNG bao gồm khoản 8 Điều 34 (bị xử lý kỷ luật sa thải)",
                "expected_status": "VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art46:Cl1",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_SEVERANCE_EXCLUSIONS",
                "description": "Chấm dứt HĐLĐ do bị sa thải (Điều 34.8) không thuộc các trường hợp được hưởng trợ cấp thôi việc tại Điều 46.1",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art46:Cl1",
            }
        ],
        "gold_answer_summary": "Không được hưởng. Khoản 1 Điều 46 BLLĐ 2019 và khoản 1 Điều 8 NĐ 145/2020 chỉ quy định chi trả trợ cấp thôi việc cho các trường hợp tại khoản 1, 2, 3, 4, 6, 7, 9 và 10 Điều 34 — loại trừ khoản 8 Điều 34 (bị xử lý kỷ luật sa thải).",
        "verification_notes": "Bẫy danh mục khoản Điều 34 trong Điều 46.1 (loại khoản 5, 8, 11, 12, 13).",
    },
    {
        "id": "BENCH_093",
        "category": "Q3_exception",
        "actor_role": "employee",
        "query": "Bác Dũng đóng bảo hiểm thất nghiệp liên tục 15 năm. Đến tháng 04/2026, bác đã đủ tuổi nghỉ hưu và đủ số năm đóng BHXH để hưởng lương hưu nhưng bác chưa làm thủ tục nộp hồ sơ nhận lương hưu ngay mà nghỉ việc để xin hưởng trợ cấp thất nghiệp trước. Theo Luật Việc làm đang có hiệu lực năm 2026, bác Dũng có được hưởng trợ cấp thất nghiệp không?",
        "event_date": "2026-04-10",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "74-2025-QH15:v2026:Art38:Cl1:Pta",
        ],
        "required_conditions": [
            {
                "condition_id": "C_UNEMPLOYMENT_ELIGIBILITY",
                "description": "Đóng đủ BHTN và chấm dứt HĐLĐ đúng luật nhưng rơi vào diện loại trừ hưởng BHTN theo Luật Việc làm 2025",
                "expected_status": "VIOLATED",
                "supporting_citation": "74-2025-QH15:v2026:Art38:Cl1:Pta",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_UNEMPLOYMENT_EXCLUSIONS",
                "description": "Điểm a khoản 1 Điều 38 Luật Việc làm 74/2025/QH15 loại trừ ngay khi 'người lao động nghỉ việc khi đủ điều kiện hưởng lương hưu' (dù chưa nhận lương hưu)",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "74-2025-QH15:v2026:Art38:Cl1:Pta",
            }
        ],
        "gold_answer_summary": "Không được hưởng. Từ 01/01/2026, điểm a khoản 1 Điều 38 Luật Việc làm 74/2025/QH15 quy định loại trừ trợ cấp thất nghiệp đối với trường hợp 'người lao động nghỉ việc khi đủ điều kiện hưởng lương hưu' (không còn giới hạn ở 'đang hưởng lương hưu' như Luật 38/2013).",
        "verification_notes": "Bẫy ngoại lệ loại trừ mới của Luật Việc làm 74/2025 Điều 38.1.a.",
    },
    {
        "id": "BENCH_094",
        "category": "Q3_exception",
        "actor_role": "employee",
        "query": "Anh Thành đã đóng bảo hiểm thất nghiệp liên tục 36 tháng. Tháng 03/2026 anh tự ý nghỉ việc ngang không báo trước 30 ngày cho hợp đồng 24 tháng (bị xác định đơn phương chấm dứt HĐLĐ trái pháp luật). Anh nộp hồ sơ đề nghị hưởng trợ cấp thất nghiệp trong vòng 1 tháng sau khi nghỉ. Anh Thành có được hưởng trợ cấp thất nghiệp không?",
        "event_date": "2026-03-15",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "74-2025-QH15:v2026:Art38:Cl1:Pta",
            "45-2019-QH14:v2021:Art39",
        ],
        "required_conditions": [
            {
                "condition_id": "C_UNEMPLOYMENT_CONTRIBUTION_AND_FILING",
                "description": "Đã đóng đủ 36 tháng BHTN và nộp hồ sơ trong hạn 03 tháng",
                "expected_status": "SATISFIED",
                "supporting_citation": "74-2025-QH15:v2026:Art38:Cl1:Ptb",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_UNEMPLOYMENT_EXCLUSIONS",
                "description": "NLĐ đơn phương chấm dứt HĐLĐ trái pháp luật theo BLLĐ bị loại trừ khỏi trợ cấp thất nghiệp theo điểm a khoản 1 Điều 38 Luật 74/2025",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "74-2025-QH15:v2026:Art38:Cl1:Pta",
            }
        ],
        "gold_answer_summary": "Không được hưởng. Dù đã đóng đủ 36 tháng BHTN và nộp hồ sơ đúng hạn, nhưng anh Thành đơn phương chấm dứt HĐLĐ trái pháp luật nên thuộc diện loại trừ trực tiếp theo điểm a khoản 1 Điều 38 Luật Việc làm 74/2025/QH15.",
        "verification_notes": "Ngoại lệ loại trừ BHTN do đơn phương trái luật.",
    },
    {
        "id": "BENCH_095",
        "category": "Q3_exception",
        "actor_role": "employee",
        "query": "Anh Tùng bị công ty xử lý kỷ luật sa thải hợp pháp vào tháng 05/2026 (đã đóng BHTN liên tục 24 tháng, chưa đủ điều kiện lương hưu, nộp hồ sơ đúng hạn 03 tháng và chưa tìm được việc sau 10 ngày làm việc). Công ty nói rằng bị sa thải thì mất luôn quyền hưởng trợ cấp thất nghiệp. Cách hiểu của công ty đúng hay sai?",
        "event_date": "2026-05-20",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "LEGAL",
        "gold_citations": [
            "74-2025-QH15:v2026:Art38:Cl1:Pta",
            "74-2025-QH15:v2026:Art38:Cl1:Ptb",
            "74-2025-QH15:v2026:Art38:Cl1:Ptc",
            "74-2025-QH15:v2026:Art38:Cl1:Ptd",
        ],
        "required_conditions": [
            {
                "condition_id": "C_UNEMPLOYMENT_ELIGIBILITY",
                "description": "Bị kỷ luật sa thải không nằm trong 2 trường hợp loại trừ (đơn phương trái luật của NLĐ hoặc đủ điều kiện lương hưu) tại điểm a khoản 1 Điều 38 Luật 74/2025",
                "expected_status": "SATISFIED",
                "supporting_citation": "74-2025-QH15:v2026:Art38:Cl1:Pta",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_UNEMPLOYMENT_EXCLUSIONS",
                "description": "Loại trừ BHTN chỉ áp dụng cho NLĐ đơn phương trái luật hoặc đủ điều kiện lương hưu — KHÔNG loại trừ NLĐ bị sa thải (khác với trợ cấp thôi việc!)",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "74-2025-QH15:v2026:Art38:Cl1:Pta",
            }
        ],
        "gold_answer_summary": "Cách hiểu của công ty là sai (anh Tùng VẪN ĐƯỢC hưởng trợ cấp thất nghiệp). Điểm a khoản 1 Điều 38 Luật Việc làm 74/2025/QH15 chỉ loại trừ trường hợp NLĐ đơn phương chấm dứt trái pháp luật hoặc nghỉ việc khi đủ điều kiện hưởng lương hưu — không loại trừ trường hợp bị kỷ luật sa thải (bị sa thải chỉ mất trợ cấp thôi việc theo Điều 46 BLLĐ, không mất trợ cấp thất nghiệp).",
        "verification_notes": "Bẫy kinh điển phân biệt loại trừ Trợ cấp thôi việc (mất khi sa thải) vs BHTN (VẪN hưởng khi sa thải)!",
    },
    {
        "id": "BENCH_096",
        "category": "Q3_exception",
        "actor_role": "employer",
        "query": "Công ty và anh Hoàng trước đây đã ký hợp đồng lao động bằng văn bản giấy. Đến tháng 08/2026, công ty muốn lập thông báo chấm dứt hợp đồng lao động với anh Hoàng hoàn toàn bằng thông điệp dữ liệu điện tử qua hệ thống eContract nhưng KHÔNG thực hiện bước chuyển đổi hợp đồng bản giấy sang hợp đồng lao động điện tử có ký số và gắn ID trước. Cách làm này có hợp lệ theo Nghị định 337/2025/NĐ-CP không?",
        "event_date": "2026-08-22",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "337-2025-ND-CP:v2026:Art09:Cl2",
            "337-2025-ND-CP:v2026:Art09:Cl2:Pta",
            "337-2025-ND-CP:v2026:Art08:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ECONTRACT_TERMINATION_PROCEDURE",
                "description": "Chấm dứt HĐLĐ bản giấy bằng thông điệp dữ liệu phải qua 2 bước bắt buộc tại khoản 2 Điều 9 NĐ 337/2025",
                "expected_status": "VIOLATED",
                "supporting_citation": "337-2025-ND-CP:v2026:Art09:Cl2",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_ELECTRONIC_FROM_PAPER_CONVERSION",
                "description": "Khoản 2 Điều 9 NĐ 337/2025 bắt buộc phải chuyển đổi HĐLĐ giấy sang HĐLĐ điện tử (xác thực định danh, ký số xác nhận của NSDLĐ, gắn ID theo Điều 8.1) trước khi chấm dứt qua thông điệp dữ liệu",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "337-2025-ND-CP:v2026:Art09:Cl2:Pta",
            }
        ],
        "gold_answer_summary": "Không hợp lệ (trái quy định). Theo khoản 2 Điều 9 Nghị định 337/2025/NĐ-CP, đối với HĐLĐ đã giao kết bằng văn bản giấy, muốn sửa đổi, tạm hoãn hay chấm dứt qua hình thức thông điệp dữ liệu thì bắt buộc phải: (a) chuyển đổi sang HĐLĐ điện tử theo khoản 1 Điều 8 (xác thực định danh, người có thẩm quyền của NSDLĐ ký số xác nhận và gắn ID), sau đó (b) mới thực hiện chấm dứt HĐLĐ điện tử theo khoản 1 Điều 9.",
        "verification_notes": "Ngoại lệ chuyển đổi HĐ giấy -> điện tử tại 337-2025-ND-CP Art09:Cl2 + Art08:Cl1.",
    },
    {
        "id": "BENCH_097",
        "category": "Q3_exception",
        "actor_role": "both",
        "query": "Cô Lan làm công việc giúp việc gia đình toàn thời gian cho gia đình anh Tuấn theo hợp đồng lao động bằng văn bản thời hạn 24 tháng. Tháng 05/2026, gia đình anh Tuấn muốn đơn phương chấm dứt hợp đồng lao động với cô Lan mà không cần thuộc các lý do tại Điều 36 và báo trước đúng 15 ngày. Gia đình anh Tuấn làm vậy có đúng pháp luật không?",
        "event_date": "2026-05-09",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "LEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art162:Cl2",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ER_NOTICE_PERIOD",
                "description": "Đối với lao động giúp việc gia đình, một bên có quyền đơn phương chấm dứt bất kỳ khi nào nhưng phải báo trước ít nhất 15 ngày",
                "expected_status": "SATISFIED",
                "supporting_citation": "45-2019-QH14:v2021:Art162:Cl2",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_DOMESTIC_WORKER_SPECIAL_RULE",
                "description": "Khoản 2 Điều 162 quy định quy tắc ngoại lệ riêng cho lao động giúp việc gia đình: mỗi bên có quyền đơn phương chấm dứt bất kỳ khi nào chỉ cần báo trước ít nhất 15 ngày",
                "expected_status": "TRIGGERED_WAIVED",
                "supporting_citation": "45-2019-QH14:v2021:Art162:Cl2",
            }
        ],
        "gold_answer_summary": "Đúng pháp luật. Khoản 2 Điều 162 BLLĐ 2019 đặt quy tắc đặc thù riêng cho lao động là người giúp việc gia đình: một bên có quyền đơn phương chấm dứt hợp đồng lao động bất kỳ khi nào nhưng phải báo trước ít nhất 15 ngày (không áp dụng hạn mức 30/45 ngày hay căn cứ Điều 36 thông thường).",
        "verification_notes": "Ngoại lệ cực hay tại Điều 162.2 (giúp việc gia đình: báo trước 15 ngày bất kỳ khi nào!).",
    },
    {
        "id": "BENCH_098",
        "category": "Q3_exception",
        "actor_role": "employee",
        "query": "Chị Hà làm giúp việc gia đình theo hợp đồng 12 tháng, đã làm được 06 tháng thì tự ý báo trước 15 ngày để xin chấm dứt hợp đồng trước thời hạn về quê. Chị Hà yêu cầu gia đình chủ nhà phải trả tiền tàu xe đi đường về nơi cư trú. Yêu cầu này có đúng luật không?",
        "event_date": "2026-06-16",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art163:Cl6",
            "45-2019-QH14:v2021:Art162:Cl2",
        ],
        "required_conditions": [
            {
                "condition_id": "C_DOMESTIC_TRAVEL_ALLOWANCE",
                "description": "NSDLĐ trả tiền tàu xe khi người giúp việc thôi việc về nơi cư trú, TRỪ trường hợp người giúp việc chấm dứt HĐLĐ trước thời hạn",
                "expected_status": "VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art163:Cl6",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_DOMESTIC_EARLY_QUIT_NO_TRAVEL",
                "description": "Khoản 6 Điều 163 loại trừ nghĩa vụ trả tiền tàu xe khi người giúp việc gia đình tự chấm dứt hợp đồng trước thời hạn",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art163:Cl6",
            }
        ],
        "gold_answer_summary": "Không có quyền yêu cầu tiền tàu xe. Dù chị Hà có quyền đơn phương nghỉ báo trước 15 ngày theo Điều 162.2, nhưng theo khoản 6 Điều 163 BLLĐ 2019, chủ nhà chỉ phải trả tiền tàu xe đi đường khi người giúp việc thôi việc về nơi cư trú, trừ trường hợp người giúp việc chấm dứt HĐLĐ trước thời hạn.",
        "verification_notes": "Ngoại lệ loại trừ tiền tàu xe tại Điều 163.6.",
    },
    {
        "id": "BENCH_099",
        "category": "Q3_exception",
        "actor_role": "employer",
        "query": "Chị Mai đang mang thai tháng thứ 6 và hợp đồng lao động xác định thời hạn 12 tháng của chị hết hạn đúng vào ngày 30/06/2026. Công ty thông báo bằng văn bản không gia hạn hợp đồng nữa nên hợp đồng đương nhiên chấm dứt khi hết hạn. Chị Mai cho rằng mình đang mang thai nên công ty bị cấm chấm dứt hợp đồng. Quan điểm của chị Mai đúng hay sai?",
        "event_date": "2026-06-30",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "LEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art34:Cl1",
            "45-2019-QH14:v2021:Art37:Cl3",
            "45-2019-QH14:v2021:Art137:Cl3",
            "45-2019-QH14:v2021:Art45:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_CONTRACT_EXPIRATION",
                "description": "HĐLĐ đương nhiên chấm dứt khi hết hạn hợp đồng theo khoản 1 Điều 34 (không phải đơn phương chấm dứt theo Điều 36)",
                "expected_status": "SATISFIED",
                "supporting_citation": "45-2019-QH14:v2021:Art34:Cl1",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_MATERNITY_AND_CHILD_UNDER_12M",
                "description": "Điều 37.3 chỉ cấm NSDLĐ ĐƠN PHƯƠNG chấm dứt (Điều 36) và Điều 137.3 cấm sa thải/đơn phương vì lý do mang thai — KHÔNG cấm chấm dứt đương nhiên do hết hạn HĐLĐ theo Điều 34.1 (NSDLĐ chỉ được khuyến khích ưu tiên giao kết mới theo Điều 137.3)",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art137:Cl3",
            }
        ],
        "gold_answer_summary": "Quan điểm của chị Mai là chưa chính xác (công ty chấm dứt do hết hạn là hợp pháp). Lệnh cấm tại khoản 3 Điều 37 chỉ áp dụng với hành vi NSDLĐ ĐƠN PHƯƠNG chấm dứt HĐLĐ trước hạn, không cấm trường hợp HĐLĐ hết hạn đương nhiên theo khoản 1 Điều 34. Khoản 3 Điều 137 chỉ quy định nếu hết hạn HĐLĐ trong thời gian mang thai/nuôi con <12 tháng thì NLĐ được ưu tiên giao kết HĐLĐ mới chứ không bắt buộc công ty phải gia hạn.",
        "verification_notes": "Bẫy thực tế hàng đầu trong pháp luật lao động VN: Hết hạn HĐLĐ (Điều 34.1) vs Đơn phương chấm dứt (Điều 36/37.3) với lao động nữ mang thai!",
    },
    {
        "id": "BENCH_100",
        "category": "Q3_exception",
        "actor_role": "employer",
        "query": "Anh Đạt là Chủ tịch công đoàn cơ sở, hợp đồng lao động xác định thời hạn 24 tháng của anh hết hạn vào ngày 30/05/2026 nhưng nhiệm kỳ ban chấp hành công đoàn cơ sở của anh vẫn còn đến tháng 12/2026. Công ty thông báo chấm dứt hợp đồng lao động do hết hạn vào ngày 30/05/2026. Công ty làm vậy có đúng luật không?",
        "event_date": "2026-05-30",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art177:Cl4",
            "45-2019-QH14:v2021:Art34:Cl1",
        ],
        "required_conditions": [
            {
                "condition_id": "C_CONTRACT_EXPIRATION",
                "description": "Dù HĐLĐ hết hạn ngày 30/05/2026 nhưng NLĐ là thành viên ban lãnh đạo tổ chức đại diện NLĐ đang trong nhiệm kỳ",
                "expected_status": "VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art177:Cl4",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_UNION_REPRESENTATIVE_PROTECTION",
                "description": "Khoản 4 Điều 177 bắt buộc phải gia hạn HĐLĐ đã giao kết đến hết nhiệm kỳ cho thành viên ban lãnh đạo tổ chức đại diện NLĐ tại cơ sở (trừ trường hợp khác)",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art177:Cl4",
            }
        ],
        "gold_answer_summary": "Trái pháp luật. Khác với lao động thường, theo khoản 4 Điều 177 BLLĐ 2019, NSDLĐ bắt buộc phải gia hạn hợp đồng lao động đã giao kết đến hết nhiệm kỳ cho người lao động là thành viên ban lãnh đạo của tổ chức đại diện NLĐ tại cơ sở đang trong nhiệm kỳ mà hết hạn hợp đồng lao động.",
        "verification_notes": "Cặp đối chiếu ĐỈNH CAO với BENCH_099: Hết hạn HĐ với mang thai (không bắt buộc gia hạn) vs Hết hạn HĐ với cán bộ công đoàn (BẮT BUỘC gia hạn đến hết nhiệm kỳ theo Điều 177.4)!",
    },
    {
        "id": "BENCH_101",
        "category": "Q3_exception",
        "actor_role": "employee",
        "query": "Anh Việt là người lao động ký hợp đồng xác định thời hạn 12 tháng, đóng BHTN đầy đủ. Ngày 01/04/2026 anh chấm dứt hợp đồng đúng luật và đang hưởng trợ cấp thất nghiệp tháng thứ 2 thì tìm được công việc mới và ký hợp đồng lao động 12 tháng với công ty khác vào ngày 20/05/2026. Anh Việt có được tiếp tục nhận trợ cấp thất nghiệp song song với đi làm mới không?",
        "event_date": "2026-05-20",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "74-2025-QH15:v2026:Art41:Cl3",
        ],
        "required_conditions": [
            {
                "condition_id": "C_UNEMPLOYMENT_CONTINUATION",
                "description": "Người đang hưởng TCTN mà có việc làm và thuộc đối tượng tham gia BHXH bắt buộc sẽ bị chấm dứt hưởng TCTN (thời gian chưa hưởng được bảo lưu)",
                "expected_status": "VIOLATED",
                "supporting_citation": "74-2025-QH15:v2026:Art41:Cl3",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_UNEMPLOYMENT_TERMINATION_OF_BENEFIT",
                "description": "Khoản 3 Điều 41 Luật Việc làm 74/2025 quy định chấm dứt hưởng trợ cấp thất nghiệp khi có việc làm và thuộc đối tượng tham gia BHXH bắt buộc",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "74-2025-QH15:v2026:Art41:Cl3",
            }
        ],
        "gold_answer_summary": "Không được tiếp tục nhận. Theo khoản 3 Điều 41 Luật Việc làm 74/2025/QH15, người đang hưởng trợ cấp thất nghiệp khi có việc làm và thuộc đối tượng tham gia BHXH bắt buộc (như ký HĐLĐ 12 tháng) sẽ bị chấm dứt hưởng trợ cấp thất nghiệp; thời gian đóng BHTN tương ứng với phần chưa hưởng sẽ được bảo lưu cho lần sau.",
        "verification_notes": "Đối chiếu 74-2025-QH15:v2026:Art41:Cl3.",
    },
    {
        "id": "BENCH_102",
        "category": "Q3_exception",
        "actor_role": "employer",
        "query": "Chị Lan làm việc tại công ty được 5 năm, bị mất việc làm do công ty tái cơ cấu theo Điều 42. Trong cả 5 năm đó, chị Lan đã tham gia đóng đầy đủ bảo hiểm thất nghiệp (không có tháng nào không đóng BHTN), nên công ty tính thời gian để trả trợ cấp mất việc làm là 0 năm và từ chối trả trợ cấp mất việc làm cho chị Lan. Công ty làm vậy có đúng luật không?",
        "event_date": "2026-04-28",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art47:Cl1",
            "145-2020-ND-CP:v2021:Art08:Cl2",
        ],
        "required_conditions": [
            {
                "condition_id": "C_JOB_LOSS_ALLOWANCE_PAYMENT",
                "description": "Dù thời gian tính trợ cấp mất việc làm sau khi trừ BHTN bằng 0, nhưng NLĐ làm việc thường xuyên >= 12 tháng mất việc theo Điều 42/43 VẪN bắt buộc được trả ít nhất bằng 02 tháng tiền lương",
                "expected_status": "VIOLATED",
                "supporting_citation": "145-2020-ND-CP:v2021:Art08:Cl2",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_JOB_LOSS_MINIMUM_TWO_MONTHS",
                "description": "Khoản 2 Điều 8 NĐ 145/2020 quy định rõ ngoại lệ bảo vệ mức sàn: dù thời gian tính trợ cấp mất việc làm bằng 0 hoặc ít hơn 24 tháng, NSDLĐ vẫn phải trả ít nhất bằng 02 tháng tiền lương",
                "expected_status": "TRIGGERED_VIOLATED",
                "supporting_citation": "145-2020-ND-CP:v2021:Art08:Cl2",
            }
        ],
        "gold_answer_summary": "Trái pháp luật. Theo khoản 1 Điều 47 BLLĐ 2019 và đoạn 2 khoản 2 Điều 8 Nghị định 145/2020/NĐ-CP, trường hợp NLĐ đã làm việc thường xuyên từ đủ 12 tháng trở lên bị mất việc làm theo Điều 42, 43 nhưng thời gian tính trợ cấp sau khi trừ BHTN bằng 0 (hoặc dưới 2 năm) thì NSDLĐ VẪN bắt buộc phải trả trợ cấp mất việc làm ít nhất bằng 02 tháng tiền lương.",
        "verification_notes": "Bẫy số 1 của NĐ 145 Điều 8.2: mất việc làm luôn có sàn tối thiểu 02 tháng lương kể cả đã đóng BHTN 100% thời gian!",
    },
    {
        "id": "BENCH_103",
        "category": "Q3_exception",
        "actor_role": "employer",
        "query": "Anh Trung ký hợp đồng không xác định thời hạn, đang nghỉ phép năm. Ngày đầu tiên anh đi làm trở lại sau kỳ nghỉ phép năm, công ty mới trao văn bản thông báo đơn phương chấm dứt hợp đồng lao động (có căn cứ hợp lệ theo Điều 36.1.a và báo trước đủ 45 ngày; anh Trung không ốm đau và không nuôi con dưới 12 tháng tuổi). Anh Trung cho rằng công ty lên kế hoạch trong lúc anh nghỉ phép nên bị cấm theo Điều 37.2. Quyết định của công ty có hợp pháp không?",
        "event_date": "2026-06-11",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "LEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art37:Cl2",
            "45-2019-QH14:v2021:Art36:Cl1:Pta",
            "45-2019-QH14:v2021:Art36:Cl2:Pta",
        ],
        "required_conditions": [
            {
                "condition_id": "C_ER_LEGAL_GROUND",
                "description": "Có căn cứ hợp lệ theo Điều 36.1.a và báo trước đủ 45 ngày bằng văn bản",
                "expected_status": "SATISFIED",
                "supporting_citation": "45-2019-QH14:v2021:Art36:Cl1:Pta",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_ANNUAL_OR_PERSONAL_LEAVE",
                "description": "Tại thời điểm thực hiện quyền đơn phương chấm dứt, NLĐ đã kết thúc nghỉ phép năm và quay lại làm việc nên không còn thuộc diện cấm Điều 37.2",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art37:Cl2",
            }
        ],
        "gold_answer_summary": "Đúng pháp luật. Khoản 2 Điều 37 BLLĐ 2019 chỉ cấm NSDLĐ thực hiện quyền đơn phương chấm dứt TRONG thời gian NLĐ đang nghỉ hằng năm. Khi anh Trung đã đi làm trở lại, lệnh cấm không còn áp dụng; công ty có căn cứ hợp lệ và báo trước đủ 45 ngày là đúng luật.",
        "verification_notes": "Kiểm tra ranh giới không kích hoạt (negative exception case) của Điều 37.2.",
    },
    {
        "id": "BENCH_104",
        "category": "Q3_exception",
        "actor_role": "employee",
        "query": "Anh Tiến ký hợp đồng không xác định thời hạn, bị công ty tạm thời chuyển sang làm công việc khác so với hợp đồng lao động trong 25 ngày làm việc (lần đầu trong năm) do gặp khó khăn đột xuất về sản xuất kinh doanh (đã báo trước 03 ngày làm việc và bảo đảm đủ tiền lương theo đúng Điều 29). Anh Tiến viện lý do 'không được bố trí đúng công việc' để nghỉ ngay không báo trước 45 ngày. Anh Tiến làm vậy có hợp pháp không?",
        "event_date": "2026-04-17",
        "comparison_date": None,
        "is_underspecified": False,
        "gold_verdict": "ILLEGAL",
        "gold_citations": [
            "45-2019-QH14:v2021:Art35:Cl2:Pta",
            "45-2019-QH14:v2021:Art29:Cl1",
            "45-2019-QH14:v2021:Art29:Cl2",
            "45-2019-QH14:v2021:Art39",
        ],
        "required_conditions": [
            {
                "condition_id": "C_EE_UNILATERAL_GROUND_AND_NOTICE",
                "description": "Chuyển công việc tạm thời đúng quy định Điều 29 (không quá 60 ngày cộng dồn/năm, báo trước 3 ngày làm việc) bị loại trừ khỏi quyền nghỉ ngay tại Điều 35.2.a",
                "expected_status": "VIOLATED",
                "supporting_citation": "45-2019-QH14:v2021:Art35:Cl2:Pta",
            }
        ],
        "applicable_exceptions": [
            {
                "exception_id": "E_EMPLOYEE_NO_NOTICE_NEEDED",
                "description": "Điểm a khoản 2 Điều 35 ghi rõ 'trừ trường hợp quy định tại Điều 29 của Bộ luật này' — nên ngoại lệ miễn báo trước KHÔNG được kích hoạt",
                "expected_status": "NOT_APPLICABLE",
                "supporting_citation": "45-2019-QH14:v2021:Art35:Cl2:Pta",
            }
        ],
        "gold_answer_summary": "Trái pháp luật. Điểm a khoản 2 Điều 35 BLLĐ 2019 có cụm loại trừ rất rõ: NLĐ chỉ được nghỉ ngay khi không bố trí đúng công việc 'trừ trường hợp quy định tại Điều 29'. Công ty tạm chuyển anh Tiến 25 ngày (<= 60 ngày làm việc cộng dồn/năm) và báo trước 03 ngày làm việc là đúng Điều 29, nên anh Tiến không được miễn báo trước 45 ngày.",
        "verification_notes": "Ngoại lệ của ngoại lệ (Điều 35.2.a loại trừ Điều 29) — test sâu năng lực suy luận điều kiện!",
    },
]
