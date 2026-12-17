# HƯỚNG DẪN CHI TIẾT PHASE 7: LÀM SẠCH DỮ LIỆU GỐC, ĐỒNG BỘ NEO4J & MỞ RỘNG CORPUS V2

> **Thời lượng dự kiến:** 5–7 ngày *(hoặc chia gọn thành 4 chặng nhỏ, mỗi chặng 1–2 buổi)*  
> **Đối chiếu lộ trình:** `ROADMAP.md` (mục `PHASE 7`: `P7.1` → `P7.4`) & `huongdan-lotrinh/roadmap_nang_cap_v2.md`  
> **Yêu cầu hạ tầng:** Máy local Windows + Docker **Neo4j** (`docker compose up -d neo4j`). **Chưa cần bật Kaggle GPU!**

---

## 1. Bức tranh hiện trạng & Nguyên tắc sống còn của Phase 7

Qua quét thực tế trên kho dữ liệu hiện tại (`3.976` đơn vị trong `data/processed/legal_units.jsonl`), Phase 7 giải quyết **3 nút thắt gốc rễ** đang ảnh hưởng trực tiếp đến độ chính xác của **LaoĐộngAI**:

| Vấn đề hiện tại (đã đo đạc thực tế) | Tác động tiêu cực | Cách Phase 7 xử lý |
|---|---|---|
| **255 đơn vị dính lỗi dấu OCR** (`217` đơn vị ở `145-2020-ND-CP` và `38` đơn vị ở `337-2025-ND-CP`, VD: `Điêu`, `sô`, `tô chức`, `đông ý`, `Í.`, ký tự rác `ˆ`) | Làm giảm điểm khớp từ khóa BM25 và hiển thị đoạn trích luật thiếu chuyên nghiệp trên giao diện người dùng | **P7.1:** Làm sạch 100% văn bản nguồn (giữ nguyên `unit_id`) & build lại BM25 |
| **Lệch phiên bản giữa YAML (13 sự kiện) và Neo4j local (9 sự kiện)** | Đồ thị Neo4j chưa có 4 chủ đề mới (`overtime_work`, `probation_contract`, `wage_and_salary_payment`, `annual_leave`) và bản vá tách `Art37` vs `Art122:Cl4/Art137:Cl3` & `Art70:Cl2 NĐ 145` | **P7.2:** Tái sinh node/edge từ `legal_ontology_seed.yaml`, nạp lại Neo4j & kiểm chứng Cypher |
| **Kho văn bản còn thiếu 4 văn bản thực tiễn hay phát sinh tranh chấp** | Câu hỏi về xử phạt hành chính DN (NĐ 12/2022), BHXH/thai sản mới (Luật BHXH 41/2024), lương tối thiểu vùng hay hòa giải tranh chấp chưa có nguyên văn luật đối chiếu | **P7.3 & P7.4:** Nạp thêm 4 văn bản chuẩn hóa phân cấp (`C4_hierarchical_ct`) & mở rộng Ontology lên `17+` sự kiện |

> [!CAUTION]
> **2 Nguyên tắc BẤT BIẾN suốt Phase 7 (không được vi phạm):**
> 1. **Giữ nguyên 100% mọi `unit_id` cũ** của 7 văn bản Phase 2 (`45-2019-QH14`, `18-VBHN-VPQH`, `145-2020-ND-CP`, `38-2013-QH13`, `74-2025-QH15`, `337-2025-ND-CP`, `10-2012-QH13`). Chỉ sửa **nội dung `text`** hoặc **thêm văn bản mới** — tuyệt đối không đổi format ID làm gãy ground truth của `dev.jsonl` / `test.jsonl`.
> 2. **Không sửa `data/benchmark/test.jsonl`** và không ghi đè bảng kết quả Phase 5 (`experiments/results/main_results.csv`, `ablation_results.csv`).

---

## 2. Hướng dẫn chi tiết theo 4 Chặng (`P7.1` → `P7.4`)

---

### Chặng 1 (`P7.1`): Kiểm định & Làm sạch 255 đơn vị lỗi OCR *(Ngày 1)*

#### Bước 1.1 — Chạy lệnh kiểm kê toàn bộ lỗi OCR hiện có
Mở PowerShell tại `d:\AI\AI-Phapluat\AI-Luat-lao-dong` và kiểm tra danh sách chính xác các lỗi:
```powershell
uv run python -c "import json, re; from collections import Counter; units=[json.loads(l) for l in open('data/processed/legal_units.jsonl', encoding='utf-8') if l.strip()]; pat=re.compile(r'ˆ|~\s|\b(?:tô chức|đông ý|bộ luật lao đông|người lao đông|sô |điêu |khoân |quy đinh)\b|(?:\s|^)Í\.\s', re.I); hits=[(u['doc_code'], u['unit_id']) for u in units if pat.search(u['text'])]; print('Tổng lỗi:', len(hits), Counter(h[0] for h in hits))"
```
*(Kết quả hiện tại: `255` đơn vị, tập trung duy nhất ở `145-2020-ND-CP` = 217 và `337-2025-ND-CP` = 38; 5 văn bản còn lại đã sạch).*

#### Bước 1.2 — Chọn 1 trong 2 cách làm sạch (ưu tiên Cách A nếu có file HTML/DOCX sạch)

- **Cách A — Sạch tuyệt đối 100% (Khuyên dùng):**
  1. Tải bản văn bản gốc dạng **`.docx` hoặc `.html`/`.txt` không scan** của **Nghị định 145/2020/NĐ-CP** và **Nghị định 337/2025/NĐ-CP** từ `vbpl.moj.gov.vn` hoặc `congbao.chinhphu.vn`.
  2. Thay file nguồn sạch trong `data/raw/` (đúng tên trong `data/raw/corpus_manifest.csv`).
  3. Chạy lại parser:
     ```powershell
     uv run python scripts/build_corpus.py --units-only
     ```
  4. **Kiểm tra chống gãy `unit_id` (BẮT BUỘC):** So sánh tập `unit_id` trước và sau khi parse lại để chắc chắn 100% `unit_id` được tham chiếu trong `legal_ontology_seed.yaml`, `dev.jsonl` và `test.jsonl` vẫn tồn tại đầy đủ!

- **Cách B — Làm sạch nhanh, không rủi ro gãy cấu trúc (chạy trực tiếp trên máy):**
  1. Viết script `scripts/clean_ocr_units.py`:
     - Chỉ áp dụng cho `doc_code in {"145-2020-ND-CP", "337-2025-ND-CP"}`.
     - Chuẩn hóa Unicode `NFC`, xóa ký tự rác OCR (`ˆ`, `ˆ-.`, `~` lạc chỗ), sửa các từ điển lỗi dấu tiếng Việt đã xác minh (`Điêu ` → `Điều `, `điêu ` → `điều `, `sô ` → `số `, `tô chức` → `tổ chức`, `đông ý` → `đồng ý`, `khoân ` → `khoản `, `Í. Tổng số giờ` → `1. Tổng số giờ`, `Mẫu sô` → `Mẫu số`, ...).
     - Xuất file log đối chiếu `docs/data_ocr_cleanup_log.md` liệt kê từng cặp *(trước → sau)* để duyệt thủ công tránh sửa nhầm từ hợp lệ.
  2. Chạy script làm sạch và lưu đè `data/processed/legal_units.jsonl`.

#### Bước 1.3 — Kiểm định dữ liệu & dựng lại chỉ mục BM25
```powershell
uv run python scripts/validate_data.py --kind legal --file data/processed/legal_units.jsonl
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
uv run python scripts/build_indexes.py --bm25-only
```
- **Kiểm tra đạt Chặng 1:**
  - Chạy lại lệnh quét Bước 1.1 → `Tổng lỗi: 0` (hoặc giảm >98%, 0 lỗi ở toàn bộ điều luật lõi Điều 7, 8, 59, 60, 70 NĐ 145 và Điều 6–9 NĐ 337).
  - Chạy `uv run pytest -q tests/test_ingestion.py tests/test_indexing.py tests/test_api.py` → Pass 100%.

---

### Chặng 2 (`P7.2`): Đồng bộ Đồ thị Neo4j lên đầy đủ 13 sự kiện Ontology *(Ngày 2)*

Hiện tại `data/processed/legal_ontology_seed.yaml` đã được nâng cấp lên **13 sự kiện** (và sửa sạch 2 lỗi `Art37` / `Art70:Cl2 NĐ 145`), nhưng `legal_ontology_nodes.jsonl`, `legal_relations.jsonl` và **Neo4j** vẫn đang ở bản **9 sự kiện** cũ.

#### Bước 2.1 — Khởi động Docker Neo4j (nếu chưa bật)
```powershell
docker compose up -d neo4j
docker compose ps
```
Chờ cột `STATUS` của container `neo4j` báo `Up (healthy)`.

#### Bước 2.2 — Tái sinh file quan hệ & node Ontology từ `legal_ontology_seed.yaml`
*(Nếu bạn chỉ sửa YAML mà không muốn parse lại từ `data/raw/`, chạy hàm `build_and_save_relations` trực tiếp từ `legal_units.jsonl` hiện có):*
```powershell
uv run python -c "import json; from pathlib import Path; from ct_legalrag.ingestion.relations import build_and_save_relations; units=[json.loads(l) for l in Path('data/processed/legal_units.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]; print(json.dumps(build_and_save_relations(units), ensure_ascii=False, indent=2))"
```
Kiểm tra log đầu ra: số `:LegalEvent` phải tăng từ `9` lên **`13`**, có đầy đủ cạnh `GUIDES` (`145-2020-ND-CP:v2021:Art59`/`Art60` → `Art107`) và `EXCEPTION_OF` (`Art108` → `Art107:Cl2:Pta`, `Art137:Cl1` → `Art107`).

#### Bước 2.3 — Nạp lại toàn bộ đồ thị vào Neo4j và chạy kiểm chứng Cypher
```powershell
uv run python scripts/build_graph.py
```
Sau đó mở Neo4j Browser (`http://localhost:7474`, user `neo4j`, mật khẩu trong `.env`) kiểm tra nhanh **2 câu Cypher mới cho bản vá Phase 7**:

1. **Kiểm tra `disciplinary_dismissal` KHÔNG còn dính `Art37` và tách đúng `Art70:Cl2 NĐ 145`:**
   ```cypher
   MATCH (ev:LegalEvent {event_id: 'disciplinary_dismissal'})-[r]->(n)-[:GOVERNED_BY]->(u:LegalUnit)
   RETURN type(r) AS rel, coalesce(n.condition_id, n.exception_id) AS item_id, collect(u.unit_id) AS units
   ORDER BY rel, item_id;
   ```
   *Kỳ vọng:* Có `C_DISCIPLINARY_MEETING_PROCEDURE` → `145-2020-ND-CP:v2021:Art70:Cl2`, có `E_DISCIPLINARY_MATERNITY_PROTECTION` → `Art122:Cl4` & `Art137:Cl3`, và **không xuất hiện `Art37:Cl3`**.

2. **Kiểm tra chủ đề mới `overtime_work`:**
   ```cypher
   MATCH (ev:LegalEvent {event_id: 'overtime_work'})-[r]->(n)-[:GOVERNED_BY]->(u:LegalUnit)
   RETURN type(r) AS rel, coalesce(n.condition_id, n.exception_id) AS item_id, collect(u.unit_id) AS units;
   ```
   *Kỳ vọng:* Trả đủ `Art107`, `Art108`, `Art98`, `Art137:Cl1` và `145-2020-ND-CP:v2021:Art59:Cl1`, `Art60`.

#### Bước 2.4 — Chạy test đồ thị
```powershell
uv run pytest -q tests/test_graph.py tests/test_ct_legalrag.py tests/test_api.py
```

---

### Chặng 3 (`P7.3`): Mở rộng Corpus v2 với 4 văn bản thực tiễn trọng yếu *(Ngày 3–5)*

#### Bước 3.1 — Thu thập 4 văn bản chính thống vào `data/raw/`
Tải từ `vbpl.moj.gov.vn` hoặc `congbao.chinhphu.vn` (ưu tiên `.docx` hoặc `.html`/`.txt` sạch — tránh PDF scan để không tái diễn lỗi OCR!):

| Mã `doc_code` | Tên file lưu trong `data/raw/` | Văn bản | Hiệu lực (`effective_from` → `effective_to`) | Nội dung trọng tâm bổ sung cho LaoĐộngAI |
|---|---|---|---|---|
| `41-2024-QH15` | `41-2024-QH15.docx` | **Luật Bảo hiểm xã hội 2024** | `2025-07-01` → `null` | Chế độ ốm đau, thai sản, BHXH một lần, lương hưu, chậm/trốn đóng BHXH |
| `12-2022-ND-CP` | `12-2022-ND-CP.docx` | **Nghị định 12/2022/NĐ-CP** | `2022-01-17` → `null` | Mức xử phạt vi phạm hành chính khi DN ép làm thêm giờ, chậm lương, sa thải sai quy trình, không ký HĐLĐ |
| `74-2024-ND-CP` *(hoặc NĐ thay thế mới nhất 2026)* | `74-2024-ND-CP.docx` | **Nghị định lương tối thiểu vùng** | `2024-07-01` → *(cập nhật nếu có NĐ 2026)* | Bảng lương tối thiểu tháng & giờ theo 4 vùng (làm căn cứ cho Phase 8 `LegalCalculatorTool`) |
| `10-2020-TT-BLDTBXH` | `10-2020-TT-BLDTBXH.docx` | **Thông tư 10/2020/TT-BLĐTBXH** | `2021-01-01` → `null` | Hướng dẫn chi tiết nội dung HĐLĐ, thỏa thuận bảo mật, hội đồng trọng tài lao động |

> [!TIP]
> Kiểm tra nhanh trên `vbpl.moj.gov.vn` xem tại mốc tháng 12/2026 đã có Nghị định lương tối thiểu vùng mới thay thế `74/2024/NĐ-CP` chưa. Nếu có, nạp **cả 2 văn bản** kèm mốc `effective_to` cho `74-2024-ND-CP` và cạnh `REPLACES` để phát huy đúng thế mạnh Temporal Retrieval!

#### Bước 3.2 — Khai báo 4 văn bản mới trong hệ thống
Cập nhật đồng bộ ở **4 file**:
1. `data/raw/corpus_manifest.csv`: thêm 4 dòng metadata nguồn & ngày tải.
2. `src/ct_legalrag/ingestion/parser.py`: thêm 4 cấu hình văn bản vào danh sách tài liệu được parse (khai báo `doc_code`, `version_tag`, `doc_type`, `effective_from`, `effective_to`, `title`).
3. `data/processed/legal_ontology_seed.yaml`: thêm 4 mục vào khối `documents:` ở đầu file (và các cạnh `GUIDES` / `REFERENCES` giữa NĐ 12/2022 → BLLĐ 2019, TT 10/2020 → BLLĐ 2019).
4. `src/ct_legalrag/api/service.py`: bổ sung tên tiếng Việt đẹp vào `DOC_SHORT_NAMES` để thẻ trích dẫn & Kho Văn bản Luật trên frontend hiển thị tự nhiên (VD: `"12-2022-ND-CP": "Nghị định 12/2022/NĐ-CP"`).

#### Bước 3.3 — Chạy lại pipeline Corpus → Validate → BM25 → Neo4j
```powershell
uv run python scripts/build_corpus.py
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
uv run python scripts/validate_data.py --kind legal --file data/processed/legal_units.jsonl
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
uv run python scripts/build_indexes.py --bm25-only
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
uv run python scripts/build_graph.py
```
- **Lưu ý kiểm thử:** Cập nhật điều kiện `assert data["corpus_units"] >= 3976` trong `tests/test_api.py` (thay cho so sánh bằng cứng `== 3976`) để phản ánh Corpus v2 (`~5.500–6.500` đơn vị).
- Mở trang **Kho Văn bản Luật** trên http://localhost:5173 → xác minh thấy đủ **11 văn bản** và tìm thử *"phạt tiền làm thêm giờ"* ra ngay điều khoản của **Nghị định 12/2022/NĐ-CP**!

---

### Chặng 4 (`P7.4`): Mở rộng Ontology lên `17+` sự kiện & Query Understanding *(Ngày 6–7)*

#### Bước 4.1 — Thêm 4 sự kiện tranh chấp phổ biến vào `data/processed/legal_ontology_seed.yaml`
*(Trước khi ghi `unit_id` vào YAML, luôn chạy 1 lệnh Python nhỏ kiểm tra 100% `unit_id` tồn tại trong `legal_units.jsonl`!)*

| `event_id` mới | Nội dung điều chỉnh | Điều luật cốt lõi (`governed_by`) |
|---|---|---|
| `labor_discipline_other` | Các hình thức kỷ luật lao động ngoài sa thải (khiển trách, kéo dài nâng lương ≤ 6 tháng, cách chức) & cấm phạt tiền/cắt lương thay kỷ luật | `45-2019-QH14:v2021:Art124`, `Art122`, `Art127` |
| `workplace_accident_disease` | Quyền lợi & trách nhiệm của NSDLĐ khi NLĐ bị tai nạn lao động, bệnh nghề nghiệp | `45-2019-QH14` & `41-2024-QH15` (chế độ ốm đau/TNLĐ liên quan) |
| `labor_dispute_resolution` | Trình tự giải quyết tranh chấp lao động cá nhân (hòa giải bắt buộc vs khởi kiện thẳng Tòa án) & thời hiệu (6 tháng / 9 tháng / 1 năm) | `45-2019-QH14:v2021:Art187`, `Art188`, `Art189`, `Art190` |
| `administrative_sanctions` | Mức xử phạt vi phạm hành chính đối với DN khi vi phạm HĐLĐ, tiền lương, làm thêm giờ, kỷ luật | `12-2022-ND-CP` (các Điều tương ứng về vi phạm HĐLĐ, lương, thời giờ làm việc, kỷ luật) |

#### Bước 4.2 — Nối 4 sự kiện mới vào `QueryUnderstandingModule`
Cập nhật `src/ct_legalrag/reasoning/query_understanding.py`:
1. Thêm 4 mã sự kiện vào `CANONICAL_LEGAL_EVENTS` và `SYSTEM_PROMPT_QUERY_UNDERSTANDING`.
2. Thêm từ khóa nhận diện vào `detect_legal_events()` (chú ý gán trọng số cẩn thận để không làm nhiễu 9 sự kiện chấm dứt HĐLĐ cũ — ví dụ `"khởi kiện"` + `"tranh chấp"` → `labor_dispute_resolution`, `"bị phạt bao nhiêu"` / `"xử phạt"` → `administrative_sanctions`, `"phạt tiền"` / `"cắt lương thay kỷ luật"` / `"khiển trách"` → `labor_discipline_other`).

#### Bước 4.3 — Tái sinh quan hệ, nạp Neo4j & viết test hồi quy
```powershell
uv run python -c "import json; from pathlib import Path; from ct_legalrag.ingestion.relations import build_and_save_relations; units=[json.loads(l) for l in Path('data/processed/legal_units.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]; print(build_and_save_relations(units))"
uv run python scripts/build_graph.py
```
Bổ sung thêm 2–3 test case trong `tests/test_api.py` (VD: *"Công ty trừ 500.000đ tiền lương vì đi làm muộn có đúng luật không?"* → dẫn chiếu Điều 127 BLLĐ & NĐ 12/2022; *"Thời hiệu yêu cầu hòa giải và khởi kiện khi bị sa thải trái luật là bao lâu?"* → dẫn chiếu Điều 188, 190 BLLĐ).

---

## 3. Gate 7 — Checklist nghiệm thu trước khi sang Phase 8

Chỉ tích hoàn thành Phase 7 trong `ROADMAP.md` khi **tất cả 6 tiêu chí sau đều đạt**:

- [ ] **Sạch OCR:** Số đơn vị lỗi dấu OCR trên `145-2020-ND-CP` và `337-2025-ND-CP` giảm về `0` (trên tất cả điều khoản lõi), có log đối chiếu.
- [ ] **Không gãy Benchmark cũ:** 100% `unit_id` trong `data/benchmark/dev.jsonl` và `data/benchmark/test.jsonl` đều tồn tại trong `data/processed/legal_units.jsonl` mới.
- [ ] **Neo4j đồng bộ tuyệt đối:** `uv run python scripts/build_graph.py --verify-only` báo `ALL PASSED`, số nút/cạnh khớp `legal_ontology_nodes.jsonl` & `legal_relations.jsonl`.
- [ ] **Corpus v2 lên sóng Web:** Kho Văn bản Luật trên http://localhost:5173 hiển thị đủ văn bản mới (Luật BHXH 2024, NĐ 12/2022, NĐ lương tối thiểu, TT 10/2020) và tra cứu tức thì bằng BM25.
- [ ] **Toàn bộ kiểm thử xanh:** Chạy `uv run pytest -q` → 100% pass (không fail bất kỳ test nào từ Phase 2 → Phase 7).
- [ ] **Chia commit rõ ràng trước khi push:**
  1. `fix(data): clean OCR artifacts in ND145 and ND337 while preserving all unit_ids`
  2. `feat(graph): sync Neo4j ontology nodes and relations to 13+ events`
  3. `feat(corpus): ingest BHXH 2024, ND 12-2022, minimum wage decree and TT 10-2020`
  4. `feat(ontology): add discipline, dispute resolution, accident and sanction events`

> **Lưu ý cho Phase 8 tiếp theo:** Sau khi Corpus v2 hoàn tất ở Phase 7, sang **Phase 8 (`P8.1`)** bạn chỉ cần chạy 1 lần tạo vector embedding cho toàn bộ Corpus v2 (bằng `gemini-embedding-001` hoặc Kaggle BGE-M3) là có ngay **Hybrid Semantic Search** trên toàn bộ kho văn bản mở rộng!
