# Quản lý Dữ liệu Pháp luật & Bộ Benchmark (`data/`)

## 1. Cấu trúc thư mục

```text
data/
├── raw/                         # File văn bản luật gốc tải từ VBPL / Công báo (không commit file lớn)
│   └── corpus_manifest.csv      # Bảng kê nguồn, số hiệu, ngày ban hành, ngày hiệu lực, trạng thái
├── processed/                   # Dữ liệu JSONL đã parse sạch theo cây Điều-Khoản-Điểm + quan hệ
├── schemas/
│   ├── legal_document_schema.json   # Chuẩn dữ liệu 1 đơn vị điều luật có Temporal Metadata
│   ├── knowledge_graph_schema.md    # Thiết kế Ontology Neo4j (Nodes, Edges, Temporal Constraints)
│   └── benchmark_item_schema.json   # Chuẩn dữ liệu 1 mẫu câu hỏi Benchmark
└── benchmark/
    ├── sample_benchmark.jsonl       # 3 ví dụ minh họa cấu trúc (chỉ để tham khảo schema)
    ├── dev.jsonl                    # (Tạo ở Phase 2) Tập phát triển (25%)
    └── test.jsonl                   # (Tạo ở Phase 2) Tập kiểm thử khóa kín (75%)
```

---

## 2. Quy tắc chuẩn hóa ID điều khoản (Canonical Legal Unit ID)

Để đảm bảo truy xuất chính xác theo **cả cấu trúc và phiên bản thời gian**, mọi đơn vị điều khoản phải dùng định dạng ID nhất quán:

```text
<DOC_CODE>:<VERSION_TAG>:Art<NN>[:Cl<MM>][:Pt<x>]
```

- Ví dụ:
  - Điều 36 Bộ luật Lao động 2019 (bản gốc 2021): `45-2019-QH14:v2021:Art36`
  - Khoản 2 Điều 36 BLLĐ 2019: `45-2019-QH14:v2021:Art36:Cl2`
  - Điểm a Khoản 2 Điều 36 BLLĐ 2019: `45-2019-QH14:v2021:Art36:Cl2:Pta`
  - Điều 7 Nghị định 145/2020/NĐ-CP: `145-2020-ND-CP:v2021:Art07`
  - Điều thuộc Luật Việc làm 2025: `74-2025-QH15:v2026:Art<NN>`
  - Điều sửa đổi trong BLLĐ có hiệu lực từ `01/07/2026` (theo Luật 113/2025/QH15): `45-2019-QH14:v2026-07:Art<NN>`

---

## 3. Quy tắc kiểm soát phiên bản & hiệu lực thời gian

1. **Không ghi đè điều khoản cũ bằng điều khoản mới:** Khi một điều bị sửa đổi vào ngày $t_1$, giữ nguyên bản ghi cũ với `effective_to = t_1 - 1 ngày` và `status = "amended"`, đồng thời tạo bản ghi mới với `effective_from = t_1`, `effective_to = null`, `status = "active"`, nối cạnh `AMENDS` từ bản mới sang bản cũ.
2. **Nguồn đối chiếu bắt buộc:** Mọi file trong `data/raw/` phải ghi rõ đường dẫn chính thức từ [vbpl.moj.gov.vn](https://vbpl.moj.gov.vn/) hoặc [congbao.chinhphu.vn](https://congbao.chinhphu.vn/) vào `data/raw/corpus_manifest.csv`.
3. **Chống rò rỉ dữ liệu:** Tuyệt đối không chỉnh sửa prompt hoặc luật heuristic sau khi đã xem nội dung `data/benchmark/test.jsonl`.

---

## 4. Báo cáo Thống kê Corpus, Đồ thị Tri thức & Bộ Benchmark (Chốt Gate 2)

### 4.1. Thống kê Corpus Điều khoản (`data/processed/legal_units.jsonl`)
- **Tổng số văn bản gốc đối chiếu chính thống:** `7` văn bản (từ `vanban.chinhphu.vn`).
- **Tổng số đơn vị điều khoản hợp lệ schema:** **3,976 `:LegalUnit`** (`0` lỗi `legal_document_schema.json`).

| Mã văn bản | Số Điều | Số Khoản | Số Điểm | Tổng đơn vị | Hiệu lực | Trạng thái |
|---|---:|---:|---:|---:|---|---|
| `45-2019-QH14` (BLLĐ 2019) | 220 | 638 | 267 | 1,125 | `2021-01-01` → hiện tại | `active` *(4 Điều bị sửa đóng mốc cũ)* |
| `18-VBHN-VPQH` (Phiên bản sửa đổi 2026) | +4 | +19 | +6 | +29 | `2026-01-01` / `2026-07-01` | `active` *(Điều 59, 61, 139, 154)* |
| `145-2020-ND-CP` | 115 | 351 | 371 | 837 | `2021-02-01` → hiện tại | `active` |
| `38-2013-QH13` (Luật Việc làm 2013) | 62 | 171 | 99 | 332 | `2015-01-01` → `2025-12-31` | `repealed` |
| `74-2025-QH15` (Luật Việc làm 2025) | 55 | 200 | 142 | 397 | `2026-01-01` → hiện tại | `active` |
| `337-2025-ND-CP` (HĐLĐ điện tử) | 30 | 96 | 60 | 186 | `2026-01-01` → hiện tại | `active` |
| `10-2012-QH13` (BLLĐ 2012) | 242 | 629 | 199 | 1,070 | `2013-05-01` → `2020-12-31` | `repealed` |
| **Tổng cộng** | **728** | **2,104** | **1,144** | **3,976** | — | — |

### 4.2. Thống kê Temporal Legal Knowledge Graph (Neo4j)
- **Tổng số nút (`4,026`, 5 nhãn):** `3,976 :LegalUnit`, `22 :LegalCondition`, `12 :LegalException`, `9 :LegalEvent`, `7 :LegalDocument`.
- **Tổng số cạnh (`4,914`, 9 loại quan hệ, `0` cạnh mồ côi):** `3,980 CONTAINS`, `763 REFERENCES` *(trong đó 163+ dẫn chiếu liên văn bản)*, `80 GOVERNED_BY`, `26 REQUIRES_CONDITION`, `16 HAS_EXCEPTION`, `17 EXCEPTION_OF`, `13 GUIDES`, `12 REPLACES`, `7 AMENDS`.
- **Kiểm chứng Cypher:** `5/5 PASS` (`test1_structure`, `test2_exceptions_2026_08_15`, `test3_temporal_bhtn_2025_vs_2026`, `test4_temporal_art139_june_vs_july_2026`, `test5_bonus_blld2012_and_econtract2026`).

### 4.3. Thống kê Bộ Benchmark (`VN-LaborTermination-CTBench-2026`)
- **Chia phân tầng cố định (`RANDOM_SEED = 42`):** `dev.jsonl` (**50 câu — 25%**) và `test.jsonl` (**150 câu — 75%**, khóa kín cho Phase 5).
- **Xác minh trích dẫn:** `100%` (181 đơn vị điều khoản duy nhất được trích dẫn) tồn tại trong `legal_units.jsonl` và thỏa mãn $\text{Valid}(u, \text{event\_date})$ (và cả 2 mốc với `Q6_compare`).

| Nhóm (`category`) | Tổng | `dev.jsonl` | `test.jsonl` | Ghi chú phân tầng |
|---|---:|---:|---:|---|
| `Q1_lookup` | 24 | 6 | 18 | Tra cứu chuẩn 1–2 điều khoản |
| `Q2_condition` | 40 | 10 | 30 | Kiểm tra đồng thời 2–4 điều kiện bắt buộc |
| `Q3_exception` | 40 | 10 | 30 | Bẫy ngoại lệ cấm, miễn báo trước, ngành đặc thù, loại trừ trợ cấp |
| `Q4_multihop` | 44 | 11 | 33 | Gồm **18 câu thiếu dữ kiện** (`5` dev / `13` test, `CONDITIONAL_NEED_INFO`) |
| `Q5_temporal` | 30 | 7 | 23 | 4 mốc chuyển giao (`01/01/2026` BHTN, `01/01/2026` eContract, `01/07/2026` Điều 139, `01/01/2021` BLLĐ) |
| `Q6_compare` | 22 | 6 | 16 | So sánh trực tiếp 2 mốc `[event_date, comparison_date]` |
| **Tổng cộng** | **200** | **50** | **150** | `actor_role`: 80 `employee`, 102 `employer`, 18 `both` \| `verdict`: 78 `FACTUAL_EXPLANATION`, 65 `ILLEGAL`, 39 `LEGAL`, 18 `CONDITIONAL_NEED_INFO` |
