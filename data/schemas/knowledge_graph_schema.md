# Thiết kế Ontology cho Temporal Legal Knowledge Graph (Neo4j)

Đồ thị được thiết kế để hỗ trợ trực tiếp 3 năng lực của **CT-LegalRAG**:
1. Truy xuất đúng cấu trúc phân cấp văn bản luật Việt Nam.
2. Lọc chính xác phiên bản còn hiệu lực tại thời điểm xảy ra sự việc (`event_date`).
3. Truy vết tự động các **điều kiện bắt buộc**, **nghị định hướng dẫn**, và **ngoại lệ cấm/miễn trừ**.

---

## 1. Các loại Nút (Node Labels)

| Node Label | Thuộc tính cốt lõi | Ý nghĩa |
|---|---|---|
| `:LegalDocument` | `doc_code`, `title`, `doc_type`, `issued_date`, `effective_from`, `effective_to`, `status` | Một văn bản quy phạm pháp luật (BLLĐ 2019, NĐ 145/2020, Luật Việc làm 2025...) |
| `:LegalUnit` | `unit_id`, `doc_code`, `version_tag`, `level` (`Article`/`Clause`/`Point`), `article_number`, `clause_number`, `point_label`, `title`, `text`, `effective_from`, `effective_to`, `status` | Một phiên bản cụ thể của Điều / Khoản / Điểm tại một khoảng thời gian hiệu lực |
| `:LegalEvent` | `event_id`, `name_vi`, `actor_role` (`employee`/`employer`/`both`), `description` | Nhóm sự kiện pháp lý chuẩn hóa (VD: `employer_unilateral_termination`, `employee_unilateral_termination`, `severance_allowance`) |
| `:LegalCondition` | `condition_id`, `name_vi`, `category` (`ground`/`notice_period`/`procedure`/`compensation`/`format`), `is_mandatory`, `description` | Một điều kiện pháp lý bắt buộc cần xác minh cho sự kiện |
| `:LegalException` | `exception_id`, `name_vi`, `effect` (`prohibits_termination`/`waives_notice`/`modifies_rule`), `protected_group`, `description` | Một ngoại lệ hoặc quy định bảo vệ đặc biệt (VD: lao động nữ mang thai, nuôi con dưới 12 tháng tuổi) |

---

## 2. Các loại Cạnh (Relationship Types)

| Relationship | Hướng | Thuộc tính bắt buộc trên cạnh | Ý nghĩa |
|---|---|---|---|
| `CONTAINS` | `(:LegalDocument)-[:CONTAINS]->(:LegalUnit)` hoặc `(:LegalUnit)-[:CONTAINS]->(:LegalUnit)` | `order` | Quan hệ phân cấp Văn bản → Điều → Khoản → Điểm |
| `AMENDS` | `(:LegalUnit {new})-[:AMENDS]->(:LegalUnit {old})` | `effective_date`, `amending_doc_code`, `summary` | Điều khoản mới sửa đổi/bổ sung điều khoản cũ từ ngày `effective_date` |
| `REPLACES` | `(:LegalUnit {new})-[:REPLACES]->(:LegalUnit {old})` hoặc giữa `:LegalDocument` | `effective_date`, `summary` | Văn bản/điều khoản mới thay thế hoàn toàn bản cũ (VD: Luật 74/2025 thay thế 38/2013 từ `2026-01-01`) |
| `GUIDES` | `(:LegalUnit {decree})-[:GUIDES]->(:LegalUnit {law})` | `effective_from`, `effective_to` | Nghị định/Thông tư hướng dẫn chi tiết thi hành điều luật |
| `REFERENCES` | `(:LegalUnit)-[:REFERENCES]->(:LegalUnit)` | `effective_from`, `effective_to`, `context` | Điều luật này dẫn chiếu sang điều luật khác |
| `EXCEPTION_OF` | `(:LegalUnit {exception_clause})-[:EXCEPTION_OF]->(:LegalUnit {main_rule})` | `effective_from`, `effective_to`, `effect` | Điều khoản ngoại lệ / trường hợp cấm của quy định chính (VD: Điều 37 là `EXCEPTION_OF` Điều 36) |
| `REQUIRES_CONDITION` | `(:LegalEvent)-[:REQUIRES_CONDITION]->(:LegalCondition)` | `is_mandatory`, `priority` | Sự kiện pháp lý đòi hỏi kiểm tra những điều kiện bắt buộc nào |
| `HAS_EXCEPTION` | `(:LegalEvent)-[:HAS_EXCEPTION]->(:LegalException)` | `priority` | Sự kiện pháp lý cần rà soát những ngoại lệ nào |
| `GOVERNED_BY` | `(:LegalCondition \| :LegalException)-[:GOVERNED_BY]->(:LegalUnit)` | `effective_from`, `effective_to` | Điều kiện hoặc ngoại lệ đó được quy định tại điều khoản cụ thể nào theo thời gian |

---

## 3. Ràng buộc & Chỉ mục Neo4j (Chạy ở Phase 2)

```cypher
CREATE CONSTRAINT legal_doc_code IF NOT EXISTS
FOR (d:LegalDocument) REQUIRE d.doc_code IS UNIQUE;

CREATE CONSTRAINT legal_unit_id IF NOT EXISTS
FOR (u:LegalUnit) REQUIRE u.unit_id IS UNIQUE;

CREATE CONSTRAINT legal_event_id IF NOT EXISTS
FOR (e:LegalEvent) REQUIRE e.event_id IS UNIQUE;

CREATE INDEX legal_unit_temporal IF NOT EXISTS
FOR (u:LegalUnit) ON (u.effective_from, u.effective_to, u.status);
```

---

## 4. Mẫu truy vấn Cypher theo thời gian (`event_date = $t`)

```cypher
// Lấy toàn bộ điều kiện bắt buộc, ngoại lệ và điều khoản CÓ HIỆU LỰC tại ngày $event_date
MATCH (ev:LegalEvent {event_id: $event_id})
OPTIONAL MATCH (ev)-[:REQUIRES_CONDITION]->(c:LegalCondition)-[g1:GOVERNED_BY]->(u1:LegalUnit)
WHERE u1.effective_from <= $event_date
  AND (u1.effective_to IS NULL OR u1.effective_to >= $event_date)
OPTIONAL MATCH (ev)-[:HAS_EXCEPTION]->(ex:LegalException)-[g2:GOVERNED_BY]->(u2:LegalUnit)
WHERE u2.effective_from <= $event_date
  AND (u2.effective_to IS NULL OR u2.effective_to >= $event_date)
RETURN ev,
       collect(DISTINCT {condition: c, unit: u1}) AS conditions,
       collect(DISTINCT {exception: ex, unit: u2}) AS exceptions;
```
