# HƯỚNG DẪN CHI TIẾT PHASE 2: XÂY DỰNG CORPUS PHÁP LUẬT, LEGAL GRAPH & BENCHMARK

> **Thời lượng dự kiến:** 2–3 tuần *(hoặc nén gọn 7–10 ngày khi làm theo từng chặng)*  
> **Đối chiếu lộ trình:** `ROADMAP.md` (mục `PHASE 2`: `P2.1` → `P2.7` + **Gate 2**)  
> **Yêu cầu hạ tầng:** Chỉ cần máy local + Docker **Neo4j** (từ P2.4). **Chưa cần bật Kaggle GPU!**

---

## 1. Hiểu bức tranh tổng thể: Phase 2 tạo ra 3 tài sản cốt lõi nào?

Chất lượng của toàn bộ nghiên cứu ở Phase 3–5 quyết định đến **70% bởi chất lượng dữ liệu ở Phase 2** (*Garbage In → Garbage Out*). Kết thúc Phase 2, chúng ta sẽ có 3 tài sản sạch, có thể kiểm chứng 100%:

| Tài sản đầu ra | File / Lưu trữ | Vai trò trong CT-LegalRAG |
|---|---|---|
| **1. Corpus điều khoản có thời gian** | `data/processed/legal_units.jsonl` | Nguồn nguyên văn từng Điều/Khoản/Điểm đã chuẩn hóa, gắn `[effective_from, effective_to]`, nạp vào Qdrant + BM25 + Neo4j. |
| **2. Temporal Legal Knowledge Graph** | `data/processed/legal_relations.jsonl` → **Neo4j** | Biểu diễn cấu trúc phân cấp văn bản + các cạnh `AMENDS`, `REPLACES`, `GUIDES`, `REFERENCES`, `EXCEPTION_OF`, `REQUIRES_CONDITION`, `HAS_EXCEPTION`. |
| **3. Bộ Benchmark Chấm dứt HĐLĐ 2026** | `data/benchmark/dev.jsonl` (25%) & `test.jsonl` (75%) | 180–240 câu hỏi thực tế (cân bằng NLĐ & NSDLĐ, đủ 6 nhóm + câu thiếu dữ kiện) có ground truth cấu trúc để đo 9 chỉ số. |

---

## 2. Lộ trình chia thành 4 Chặng nhỏ (`P2.1` → `P2.7`)

---

### Chặng 1 (`P2.1`): Thu thập 7 văn bản luật gốc chính thống *(Ngày 1–2)*

#### Nguyên tắc sống còn
- **KHÔNG** dùng văn bản chép từ blog hay do LLM nhớ lại → **100% tải từ nguồn chính thống:** [vbpl.moj.gov.vn](https://vbpl.moj.gov.vn/) hoặc [congbao.chinhphu.vn](https://congbao.chinhphu.vn/) (định dạng ưu tiên: `.docx` hoặc `.html`/`.txt` sạch vì giữ nguyên cấu trúc Điều–Khoản–Điểm tốt nhất; `.pdf` chỉ dùng khi không có bản Word/HTML).
- Lưu vào `data/raw/` theo quy ước đặt tên chuẩn dưới đây (thư mục `data/raw/*` đã gitignore, chỉ theo dõi `data/raw/corpus_manifest.csv`):

| Tên file lưu trong `data/raw/` | Văn bản | Phần trọng tâm bắt buộc phải sạch 100% |
|---|---|---|
| `45-2019-QH14.docx` *(hoặc `.html`/`.txt`)* | Bộ luật Lao động 2019 (bản gốc, hiệu lực `01/01/2021`) | Toàn văn (trọng tâm Chương III Mục 1–3: Điều 13–48; Chương VIII Kỷ luật sa thải: Điều 125–126; Chương X Lao động nữ & thai sản: Điều 137–142; Cán bộ công đoàn: Điều 177). |
| `18-VBHN-VPQH.docx` | Văn bản hợp nhất BLLĐ ngày `12/02/2026` | Đối chiếu các điều bị sửa bởi Luật `71/2025`, `124/2025` (`01/01/2026`) và **Điều 139** sửa bởi Luật Dân số `113/2025` (hiệu lực `01/07/2026`: nghỉ thai sản con thứ hai = **07 tháng**). |
| `145-2020-ND-CP.docx` | Nghị định 145/2020/NĐ-CP (hiệu lực `01/02/2021`) | Chương III về HĐLĐ: đặc biệt **Điều 7** (thời hạn báo trước ngành đặc thù) và **Điều 8** (trợ cấp thôi việc, mất việc làm, thời gian thử việc). |
| `38-2013-QH13.docx` | Luật Việc làm 2013 (`01/01/2015` – `31/12/2025`) | Chương VI Bảo hiểm thất nghiệp (Điều 42–55: điều kiện hưởng, thời điểm hưởng ngày làm việc thứ 16, trường hợp chấm dứt hưởng). |
| `74-2025-QH15.docx` | Luật Việc làm 2025 (hiệu lực `01/01/2026`) | Chương Bảo hiểm thất nghiệp: đặc biệt **Điều 38** (loại trừ khi *đủ điều kiện hưởng lương hưu*) và **Điều 39** (giảm chờ còn 10 ngày làm việc — hưởng từ ngày làm việc thứ 11). |
| `337-2025-ND-CP.docx` | Nghị định 337/2025/NĐ-CP (hiệu lực `01/01/2026`) | Toàn văn HĐLĐ điện tử: đặc biệt **Điều 9** (sửa đổi, bổ sung, tạm hoãn và **chấm dứt HĐLĐ điện tử**). |
| `10-2012-QH13.docx` *(Tùy chọn)* | Bộ luật Lao động 2012 (`01/05/2013` – `31/12/2020`) | Chương III Mục 3 (Điều 36–49 BLLĐ 2012 — phục vụ test mốc chuyển giao `01/01/2021`). |

- **Đầu ra bắt buộc (`P2.1`):** Các file gốc nằm trong `data/raw/` và cột `local_filename` + `source_url` chính xác được cập nhật vào `data/raw/corpus_manifest.csv`.

---

### Chặng 2 (`P2.2` & `P2.3`): Parse cấu trúc Điều–Khoản–Điểm + Temporal Metadata & Quan hệ *(Ngày 3–6)*

#### P2.2 — Viết Parser văn bản luật Việt Nam (`src/ct_legalrag/ingestion/`)
1. Viết module `src/ct_legalrag/ingestion/parser.py`:
   - Đọc `.docx` / `.html` / `.txt` (chuẩn hóa Unicode về `NFC` để tránh lỗi dấu tiếng Việt rời).
   - Nhận diện cây phân cấp chính xác bằng regex chuẩn kỹ thuật lập pháp VN:
     - `Chương <La Mã>` → `Mục <số>` → `Điều <số>. <Tiêu đề>` → `<số>. ` (Khoản) → `<a|b|c|...|đ>) ` (Điểm).
   - Sinh `unit_id` chuẩn hóa theo `data/README.md`:
     - VD: `45-2019-QH14:v2021:Art36:Cl2:Pta`
     - Bản sửa đổi Điều 139 có hiệu lực từ `01/07/2026`: `45-2019-QH14:v2026-07:Art139` (giữ nguyên bản cũ `45-2019-QH14:v2021:Art139` với `effective_to = "2026-06-30"`, `status = "amended"`!).
   - Ghép `context_header` giàu ngữ cảnh vào mỗi bản ghi (VD: `"Bộ luật Lao động 45/2019/QH14 (hiệu lực từ 2021-01-01) > Chương III > Mục 3: Chấm dứt hợp đồng lao động > Điều 36: Quyền đơn phương chấm dứt HĐLĐ của NSDLĐ > Khoản 2"`) để bước embedding `BGE-M3` đạt recall cao.
2. Chạy kiểm định tự động:
   ```powershell
   uv run python scripts/validate_data.py --kind legal --file data/processed/legal_units.jsonl
   ```

#### P2.3 — Trích xuất Quan hệ Pháp lý & Tầng Sự kiện – Điều kiện – Ngoại lệ (`legal_relations.jsonl`)
Kết hợp **2 tầng trích xuất**:
1. **Tầng tự động (Regex Citation Extractor):** Quét mọi dẫn chiếu nội bộ và liên văn bản (`theo quy định tại Điều X`, `khoản Y Điều Z`, `Bộ luật này`, `Nghị định...`) → sinh cạnh `REFERENCES` và `CONTAINS`.
2. **Tầng biên soạn & kiểm duyệt 100% cho lõi Chấm dứt HĐLĐ (`data/processed/legal_ontology_seed.yaml`):**
   - Khai báo chính xác các sự kiện `:LegalEvent` (8–10 sự kiện trọng tâm: `employer_unilateral_termination`, `employee_unilateral_termination`, `disciplinary_dismissal`, `restructuring_termination`, `severance_allowance`, `job_loss_allowance`, `unemployment_benefit`, `electronic_contract_termination`, `illegal_termination_consequences`).
   - Nối chính xác các cạnh:
     - `AMENDS` / `REPLACES` (kèm `effective_date`: `2026-01-01`, `2026-07-01`, `2021-01-01`).
     - `GUIDES` (VD: Điều 7 NĐ 145/2020 → Điều 35, 36 BLLĐ; Điều 8 NĐ 145/2020 → Điều 46, 47 BLLĐ).
     - `EXCEPTION_OF` (VD: Điều 37 & Điều 137 → Điều 36; Khoản 2 Điều 35 → Khoản 1 Điều 35; Khoản 1 Điều 46 loại trừ trợ cấp thôi việc; Điều 38.1.a Luật 74/2025 loại trừ BHTN).
     - `REQUIRES_CONDITION` & `HAS_EXCEPTION` & `GOVERNED_BY` (phục vụ trực tiếp đóng góp **C1** và **C3**!).

---

### Chặng 3 (`P2.4`): Dựng Temporal Legal Knowledge Graph trên Neo4j *(Ngày 7–8)*

1. Đảm bảo Docker Neo4j đang chạy (`docker compose ps`).
2. Viết script `src/ct_legalrag/indexing/build_graph.py`:
   - Tạo Constraints & Temporal Index đúng theo `data/schemas/knowledge_graph_schema.md`.
   - Nạp toàn bộ `:LegalDocument`, `:LegalUnit`, `:LegalEvent`, `:LegalCondition`, `:LegalException` và các cạnh tương ứng.
3. Chạy **4 câu truy vấn Cypher kiểm chứng bắt buộc** trên Neo4j Browser (`http://localhost:7474`):
   - *Test 1 (Cấu trúc):* Đếm số lượng nút/cạnh từng loại, kiểm tra không có cạnh mồ côi (`dangling edges`).
   - *Test 2 (Ngoại lệ):* Từ `employer_unilateral_termination` tại `2026-08-15`, Neo4j phải trả về đầy đủ cả Điều 36 (điều kiện) lẫn Điều 37 + Điều 137 + Điều 139 bản `v2026-07` (ngoại lệ thai sản 7 tháng!).
   - *Test 3 (Thời gian 2025 vs 2026 — BHTN):* Truy vấn `unemployment_benefit` tại `2025-10-01` chỉ trả về **Luật 38/2013**; đổi sang `2026-03-01` chỉ trả về **Luật 74/2025**!
   - *Test 4 (Thời gian 06/2026 vs 08/2026 — Thai sản):* Truy vấn Điều 139 tại `2026-06-15` trả bản `v2021` (6 tháng); đổi sang `2026-07-15` trả bản `v2026-07` (7 tháng)!

---

### Chặng 4 (`P2.5`, `P2.6`, `P2.7`): Xây dựng & Kiểm định Bộ Benchmark Chấm dứt HĐLĐ *(Ngày 9–14)*

#### Phân bổ mục tiêu: **200 câu hỏi** (cân bằng góc nhìn NLĐ & NSDLĐ)

| Nhóm | Số câu mục tiêu | Dev (25%) | Test (75%) | Lưu ý thiết kế câu hỏi chất lượng cao |
|---|---:|---:|---:|---|
| `Q1_lookup` | 24 | 6 | 18 | Hỏi rõ 1–2 điều khoản cơ bản (không quá lắt léo) |
| `Q2_condition` | 40 | 10 | 30 | Đòi hỏi kiểm đủ 2–4 điều kiện (lý do + báo trước + loại HĐ + thủ tục/trợ cấp) |
| `Q3_exception` | 40 | 10 | 30 | Có bẫy ngoại lệ ẩn (Điều 37, thai sản/nuôi con <12 tháng, ốm đau, miễn báo trước Điều 35.2, loại trừ trợ cấp) |
| `Q4_multihop` | 44 *(gồm 16–20 câu thiếu dữ kiện)* | 11 | 33 | Kết hợp nhiều điều BLLĐ + NĐ 145/2020; cố ý ẩn 1–2 dữ kiện then chốt ở các câu `is_underspecified = true` |
| `Q5_temporal` | 30 | 7 | 23 | Chia đều 4 mốc chuyển giao (`01/01/2026` BHTN, `01/01/2026` HĐLĐ điện tử, `01/07/2026` Điều 139, `01/01/2021` BLLĐ) |
| `Q6_compare` | 22 | 6 | 16 | So sánh trực tiếp quy định giữa 2 mốc ngày `[event_date, comparison_date]` |
| **Tổng** | **200** | **50** | **150** | Cân bằng ~50% NLĐ và ~50% NSDLĐ/Cả hai |

#### Quy tắc kiểm soát chất lượng Benchmark (Chống lỗi học thuật)
1. **100% đối chiếu nguyên văn:** Mọi `gold_citations` phải tồn tại chính xác trong `data/processed/legal_units.jsonl` và thỏa mãn $\text{Valid}(u, \text{event\_date})$ (viết script kiểm tra tự động!).
2. **Viết câu hỏi tự nhiên như người thật:** Tránh chép nguyên câu chữ luật vào câu hỏi (để test thực sự năng lực hiểu ngữ nghĩa, giống bài học từ `ViLegalExpert 2026`).
3. **Tài liệu hóa hướng dẫn gắn nhãn:** Ghi rõ quy tắc gán `gold_verdict`, `required_conditions`, `applicable_exceptions` vào `data/benchmark/annotation_guidelines.md`.
4. **Chia Stratified & Khóa kín `test.jsonl`:** Dùng script chia cố định với `RANDOM_SEED = 42` ra `dev.jsonl` (50 câu) và `test.jsonl` (150 câu). Từ thời điểm chia xong, **KHÔNG mở `test.jsonl` để sửa prompt hay luật trong Phase 3–4**.

---

## 3. Cổng kiểm soát GATE 2 (Kiểm tra trước khi sang Phase 3)

- [ ] `data/raw/` có đủ file gốc chính thống và `corpus_manifest.csv` ghi rõ nguồn, ngày hiệu lực.
- [ ] `scripts/validate_data.py --kind legal --file data/processed/legal_units.jsonl` báo `[OK]`.
- [ ] Neo4j nạp đủ nút/cạnh và pass **4/4 truy vấn Cypher kiểm chứng thời gian & ngoại lệ**.
- [ ] `scripts/validate_data.py --kind benchmark --file data/benchmark/dev.jsonl` và `test.jsonl` đều báo `[OK]`, đồng thời 100% `gold_citations` tồn tại & đúng hiệu lực trong `legal_units.jsonl`.
- [ ] Có báo cáo thống kê phân bố Corpus + Benchmark (lưu trong `data/README.md` hoặc notebook khám phá).
