# HƯỚNG DẪN CHI TIẾT PHASE 0: CHUẨN BỊ MÔI TRƯỜNG & HẠ TẦNG NGHIÊN CỨU

> **Thời lượng dự kiến:** 3–5 ngày  
> **Đối chiếu lộ trình:** `ROADMAP.md` (mục `PHASE 0`: `P0.1` → `P0.6`)  
> **Môi trường hướng dẫn:** Windows PowerShell 5.1, Python 3.11, `uv`, Docker Desktop (máy local) + **Kaggle GPU T4 x2** (chạy `Qwen3-4B`, `BGE-M3`, `BGE-Reranker`).

---

## 1. Hiểu bức tranh tổng thể: Phân tải Máy Local & Kaggle GPU

### 1.1. Tại sao nên chia việc giữa máy bạn và Kaggle?
Máy bạn hiện có **32 GB RAM, không có GPU NVIDIA rời**. Trong khi đó, **Kaggle cung cấp miễn phí GPU T4 x2 (30 GB VRAM), 30 giờ/tuần**, nhưng **tự reset môi trường sau 12 giờ**. Vì vậy, kiến trúc tối ưu nhất là kết hợp điểm mạnh của cả hai:

| Thành phần | Chạy ở đâu tối ưu? | Lý do |
|---|---|---|
| **Code, Git, Tài liệu Phase 1, Dataset/Benchmark Phase 2** | **Máy bạn** | Làm việc trực tiếp trên IDE, không sợ mất dữ liệu khi hết phiên Kaggle. |
| **Qdrant, Neo4j (+ APOC), MLflow (Docker)** | **Máy bạn** *(nhẹ, không cần GPU)* | Chỉ tốn ~2–3 GB RAM (máy bạn dư 32 GB), dữ liệu đồ thị/vector/log được **lưu vĩnh viễn** trong `docker_data/`. |
| **`Qwen3-4B` (LLM)** | **Kaggle GPU (T4 x2)** *(Khuyến nghị chính)* | Chạy bản gốc **FP16 chuẩn học thuật**, tốc độ nhanh gấp **15–30 lần** CPU máy bạn; không cần cài Ollama nặng máy. |
| **`BGE-M3` & `BGE-Reranker-v2-m3`** | **Kaggle GPU** *(lúc index & eval hàng loạt)* | Tạo vector và rerank trong vài giây thay vì vài phút trên CPU. |

### 1.2. Vai trò của từng công cụ trong CT-LegalRAG
Trước khi viết dòng code RAG đầu tiên hay đọc bài báo, một dự án nghiên cứu AI nghiêm túc cần **tính tái lập (Reproducibility)** và **khả năng theo vết thực nghiệm (Experiment Tracking)**:

| Thành phần | Vai trò trong kiến trúc CT-LegalRAG | Nếu không chuẩn hóa từ đầu thì gặp vấn đề gì? |
|---|---|---|
| **`.env`** | Tách mật khẩu DB, URL dịch vụ, đường link Kaggle Tunnel khỏi mã nguồn (được `.gitignore` chặn đẩy lên GitHub). | Dễ lộ mật khẩu/API key lên Git; mỗi lần đổi link Kaggle mới phải sửa tay khắp code. |
| **`uv` + `.venv`** | Tạo môi trường Python độc lập + khóa cứng phiên bản thư viện (`uv.lock`). | Chạy hôm nay ra 82%, 1 tháng sau cài lại lệch thư viện không tái lập được kết quả báo cáo. |
| **Qdrant** | Vector Database lưu vector ngữ nghĩa (`BGE-M3`) của từng Điều/Khoản/Điểm kèm metadata thời gian (`effective_from`, `effective_to`). | Không lọc hiệu lực theo ngày `event_date` ngay từ bước tìm kiếm vector. |
| **Neo4j (+ APOC)** | Graph Database lưu cấu trúc cây văn bản luật Việt Nam và các quan hệ `AMENDS`, `REPLACES`, `GUIDES`, `REFERENCES`, `EXCEPTION_OF`, `REQUIRES_CONDITION`. | Khó mở rộng sang điều khoản ngoại lệ (VD: Điều 36 → Điều 37) và lịch sử sửa đổi văn bản. |
| **MLflow** | Nhật ký thí nghiệm khoa học: tự động ghi lại tham số (`top_k`, prompt version, git commit) và 9 chỉ số của M1–M5 & Ablation. | Rất dễ nhầm lẫn bảng điểm giữa các lần chạy khi tổng hợp báo cáo ở Phase 5–6. |
| **Qwen3-4B (chuẩn OpenAI API)** | Mô hình ngôn ngữ lõi cố định cho toàn bộ M1–M5. Gọi qua chuẩn `/v1/chat/completions` nên chuyển đổi mượt giữa **Kaggle GPU (vLLM)** và **Ollama local**. | Bị khóa cứng vào một nền tảng; chạy batch 200+ câu × 5 mô hình trên CPU sẽ cực chậm. |
| **Git Workflow + Zotero/BibTeX** | Tách nhánh làm việc sạch và lưu trích dẫn học thuật chuẩn ngay từ bài báo đầu tiên. | Cuối kỳ phải gõ lại tay hàng chục tài liệu tham khảo và dễ xung đột file khi thử nghiệm nhiều ý tưởng. |

---

## 2. Hướng dẫn thực hiện & cấu hình từng bước (`P0.1` → `P0.6`)

Mở **PowerShell** tại thư mục gốc dự án:
```powershell
cd D:\AI\AI-Phapluat\AI-Luat-lao-dong
```

---

### Bước P0.1 — Cấu hình biến môi trường (`.env`)

#### Cách làm
Sao chép nội dung mẫu từ `.env.example` sang `.env`:
```powershell
Copy-Item .env.example .env -Force
```

#### Giải thích từng nhóm biến trong `.env`
Mở file `.env` trong trình soạn thảo và kiểm tra/chỉnh sửa theo 5 nhóm sau:

1. **Nhóm cấu hình chung của nghiên cứu**
   ```env
   PROJECT_ENV=development
   DEFAULT_REFERENCE_DATE=2026-12-10
   RANDOM_SEED=42
   ```
   - `DEFAULT_REFERENCE_DATE`: Mốc ngày mặc định được dùng khi câu hỏi của người dùng không nêu rõ ngày xảy ra sự việc.
   - `RANDOM_SEED`: Giữ cố định để chia tập `dev/test` và đánh giá thống kê nhất quán.

2. **Nhóm Qdrant (Vector Database)**
   ```env
   QDRANT_URL=http://localhost:6333
   QDRANT_API_KEY=
   QDRANT_COLLECTION_NAME=vn_labor_law_termination
   ```
   - Chạy local bằng Docker không cần điền `QDRANT_API_KEY`.

3. **Nhóm Neo4j (Temporal Legal Knowledge Graph)**
   ```env
   NEO4J_URI=bolt://localhost:7687
   NEO4J_USER=neo4j
   NEO4J_PASSWORD=ct_legalrag_dev_password
   NEO4J_DATABASE=neo4j
   ```
   - Bạn có thể giữ mật khẩu mặc định khi dev local hoặc đổi sang mật khẩu riêng (tối thiểu 8 ký tự).
   - ⚠️ **Lưu ý quan trọng:** Hãy chốt `NEO4J_PASSWORD` **trước khi chạy `docker compose up -d` lần đầu tiên**. Neo4j chỉ dùng biến này khi khởi tạo database lần đầu trong `docker_data/neo4j/data`. Nếu đổi mật khẩu trong `.env` *sau khi* đã khởi tạo container, Neo4j sẽ vẫn giữ mật khẩu cũ (muốn đặt lại phải dừng container và xóa `docker_data/neo4j/data`).

4. **Nhóm MLflow (Experiment Tracking)**
   ```env
   MLFLOW_TRACKING_URI=http://localhost:5000
   MLFLOW_EXPERIMENT_NAME=ct-legalrag-labor-law
   ```

5. **Nhóm LLM (`Qwen3-4B`) & Embedding**
   - Nếu dùng **Kaggle GPU + vLLM + Cloudflare Tunnel** *(Khuyến nghị chính)*:
     ```env
     LLM_BASE_URL=https://<link-tu-kaggle>.trycloudflare.com/v1
     LLM_API_KEY=ct-legalrag-kaggle
     LLM_MODEL=Qwen/Qwen3-4B
     LLM_TEMPERATURE=0.0
     LLM_MAX_TOKENS=2048
     LLM_TIMEOUT_SECONDS=120
     ```
   - *(Hoặc nếu chạy offline trên máy bằng Ollama thì giữ `http://localhost:11434/v1`, `LLM_API_KEY=ollama`, `LLM_MODEL=qwen3:4b`.)*
   - Embedding & Reranker:
     ```env
     EMBEDDING_MODEL=BAAI/bge-m3
     RERANKER_MODEL=BAAI/bge-reranker-v2-m3
     EMBEDDING_DEVICE=cpu
     ```
   - `LLM_TEMPERATURE=0.0`: Giảm tối đa tính ngẫu nhiên khi sinh câu trả lời để đảm bảo thí nghiệm tái lập được.
   - `EMBEDDING_DEVICE=cpu`: Dùng cho máy local; khi chạy script trên Kaggle GPU sẽ tự đổi sang `cuda`.
   - `JUDGE_LLM_*`: Tạm để trống ở Phase 0, sẽ dùng ở Phase 3/5 nếu chạy đánh giá tự động bằng LLM-as-a-Judge.

#### Kiểm tra đạt chuẩn (Deliverable P0.1)
- File `.env` đã có đủ giá trị và chạy `git status` **không thấy `.env` hiện ra** (đảm bảo không bị commit nhầm).

---

### Bước P0.2 — Cài đặt môi trường Python với `uv`

#### Hiểu cơ chế tách nhóm thư viện trong `pyproject.toml`
Trong `pyproject.toml`, thư viện đã được chia nhóm để máy bạn không phải tải ngay hàng GB thư viện nặng (PyTorch, Transformers...) khi còn đang làm Literature Review ở Phase 1:
- **Gói cốt lõi (mặc định):** `qdrant-client`, `neo4j`, `mlflow`, `openai`, `pydantic`, `jsonschema`, `pandas`, `httpx`...
- `--extra dev`: `pytest`, `ruff`, `jupyter`, `ipykernel`
- `--extra ingestion` *(cài ở Phase 2)*: `python-docx`, `beautifulsoup4`, `lxml`, `pypdf`
- `--extra retrieval` *(cài ở Phase 3)*: `FlagEmbedding`, `rank-bm25`, `underthesea`, `torch`, `transformers`
- `--extra eval` *(cài ở Phase 3 & 5)*: `ragas`, `deepeval`, `scipy`, `scikit-learn`, `matplotlib`, `seaborn`
- `--extra api` *(cài ở Phase 6)*: `fastapi`, `uvicorn`

#### Cách làm
```powershell
uv sync --extra dev
```

#### Kiểm tra đạt chuẩn (Deliverable P0.2)
1. Kiểm tra import được package `ct_legalrag` và đọc được `.env`:
   ```powershell
   uv run python -c "import ct_legalrag; from ct_legalrag.config import get_settings; s = get_settings(); print(ct_legalrag.__version__, s.llm_model, s.qdrant_url)"
   ```
2. Chạy thử script kiểm định schema trên file mẫu benchmark:
   ```powershell
   uv run python scripts/validate_data.py --kind benchmark --file data/benchmark/sample_benchmark.jsonl
   ```
   - Kỳ vọng: `[OK] 3 bản ghi trong sample_benchmark.jsonl hoàn toàn hợp lệ theo benchmark_item_schema.json.`

---

### Bước P0.3 — Khởi chạy hạ tầng Docker (Qdrant, Neo4j, MLflow)

#### Cách làm
1. Mở **Docker Desktop** từ Start Menu, chờ biểu tượng góc dưới bên trái chuyển xanh (**Engine running**).
2. Khởi chạy toàn bộ 3 dịch vụ được định nghĩa trong `docker-compose.yml`:
   ```powershell
   docker compose up -d
   ```
   *(Lần đầu chạy sẽ mất 2–5 phút để tải image Qdrant, Neo4j 5 Community + plugin APOC, và MLflow).*
3. Theo dõi trạng thái cho đến khi cả 3 đều báo `healthy`:
   ```powershell
   docker compose ps
   ```
   *(Neo4j lần đầu cần khoảng 30–60 giây để nạp plugin APOC).*
4. Nếu một dịch vụ báo lỗi hoặc chờ quá lâu, xem log trực tiếp:
   ```powershell
   docker compose logs -f neo4j
   ```
   *(Nhấn `Ctrl + C` để thoát xem log).*

#### Kiểm tra 3 giao diện trên trình duyệt
- **Qdrant Dashboard:** `http://localhost:6333/dashboard` → thấy màn hình quản trị Qdrant (Collections hiện đang rỗng).
- **Neo4j Browser:** `http://localhost:7474` → đăng nhập với `NEO4J_USER` (`neo4j`) và `NEO4J_PASSWORD` bạn đã đặt trong `.env`. Chạy thử câu lệnh Cypher:
  ```cypher
  RETURN "Neo4j OK" AS status;
  ```
- **MLflow UI:** `http://localhost:5000` → thấy giao diện quản lý Experiments.

#### Mẹo quản lý RAM & dữ liệu Docker
- Toàn bộ dữ liệu được lưu bền vững trong thư mục `./docker_data/` (đã nằm trong `.gitignore`).
- Khi không code hoặc cần tiết kiệm RAM:
  ```powershell
  docker compose stop
  ```
- Hôm sau bật lại nhanh (không mất dữ liệu):
  ```powershell
  docker compose start
  ```

---

### Bước P0.4 — Thiết lập kênh chạy `Qwen3-4B` (Ưu tiên Kaggle GPU)

Bạn có **2 cách dùng Kaggle GPU** (không cần cài Ollama nặng máy) và 1 phương án dự phòng offline:

#### Cách 1 (Khuyến nghị chính khi dev Phase 0, 3, 4, 6): Kaggle GPU làm "LLM Server" qua Cloudflare Tunnel
Cách này giúp bạn code/debug ngay trên máy local (kết nối Qdrant, Neo4j, MLflow local), nhưng toàn bộ việc chạy `Qwen/Qwen3-4B` đẩy lên **GPU T4 của Kaggle**:

1. **Upload notebook có sẵn lên Kaggle:**
   - Mở file `notebooks/kaggle_qwen3_server.ipynb` trong repo này và upload lên [kaggle.com/code](https://www.kaggle.com/code) (New Notebook → File → Import Notebook).
2. **Bật cấu hình GPU & mạng trên thanh cài đặt bên phải Kaggle:**
   - **Accelerator:** Chọn **GPU T4 x2** (hoặc **GPU T4**).
   - **Internet:** Bật **On** (để tải model từ HuggingFace và mở Cloudflare Tunnel).
   - *(Tài khoản Kaggle cần đã xác minh số điện thoại để bật GPU + Internet).*
3. **Chạy lần lượt các cell trong `kaggle_qwen3_server.ipynb`:**
   - Notebook sẽ cài `vLLM` (dùng cờ `--dtype half` vì **GPU T4 không hỗ trợ `bfloat16`**!), khởi động OpenAI-compatible server cho `Qwen/Qwen3-4B` kèm mã bảo vệ `--api-key`, và mở đường hầm `cloudflared` miễn phí (không cần tạo tài khoản).
   - Cell cuối sẽ in ra sẵn 3 dòng cấu hình dạng:
     ```env
     LLM_BASE_URL=https://xxxx-yyyy.trycloudflare.com/v1
     LLM_API_KEY=ct-legalrag-kaggle
     LLM_MODEL=Qwen/Qwen3-4B
     ```
   - *(Ghi chú: mỗi lần mở phiên Kaggle mới, đường link `trycloudflare.com` sẽ đổi — bạn chỉ cần dán link mới vào `.env`, **không sửa 1 dòng code nào**).*
   - *(Mẹo tiết kiệm quota 30 giờ/tuần của Kaggle: chỉ bật phiên Kaggle ở Phase 0 để test 10 phút rồi **Stop Session** ngay; trong suốt 2–3 tuần làm Literature Review Phase 1 không cần bật Kaggle!)*

4. **Test gọi `Qwen/Qwen3-4B` trên Kaggle từ máy local (trả về JSON tiếng Việt):**
   ```powershell
   uv run python -c "from openai import OpenAI; from ct_legalrag.config import get_settings; s = get_settings(); c = OpenAI(base_url=s.llm_base_url, api_key=s.llm_api_key); r = c.chat.completions.create(model=s.llm_model, temperature=0, response_format={'type':'json_object'}, messages=[{'role':'user','content':'/no_think Trích xuất JSON gồm các khóa actor_role, legal_event, event_date (YYYY-MM-DD) từ câu sau: Ngày 15/08/2026 công ty đơn phương chấm dứt HĐLĐ với nhân viên nữ đang nuôi con 8 tháng tuổi.'}]); print(r.choices[0].message.content)"
   ```
   - **Lưu ý kỹ thuật rất quan trọng về Qwen3:**
     - `Qwen3-4B` mặc định bật chế độ suy luận nội bộ (`<think>...</think>`).
     - Với các bước cần **tốc độ nhanh và JSON sạch** (như Module 1 — Query Understanding), thêm `/no_think` giúp giảm độ trễ và tránh lỗi parse JSON.
     - Với các bước cần **suy luận pháp lý sâu** (như Module 4 — Condition & Exception Verifier), có thể bật thinking rồi tách nội dung sau thẻ `</think>` trước khi parse JSON.

#### Cách 2 (Khuyến nghị khi chạy Batch Thực nghiệm ở Phase 3 & Phase 5): Chạy trọn bộ trên Kaggle
Khi cần chạy 180–240 câu × 5 mô hình (M1–M5) + 5 biến thể Ablation (khoảng ~2.000 lượt gọi LLM + embedding `BGE-M3` + `BGE-Reranker`):
1. Push code và dữ liệu `data/processed/` + `data/benchmark/` lên GitHub (hoặc upload làm Kaggle Dataset).
2. Trên Kaggle Notebook (GPU T4 x2), `git clone` repo về, chạy Qdrant ở chế độ file local (`QdrantClient(path=...)`), nạp đồ thị từ `legal_relations.jsonl` (hoặc nối Neo4j AuraDB Free) rồi chạy toàn bộ script đánh giá ngay trong Kaggle (không qua mạng tunnel nên cực nhanh và ổn định).
3. Tải file `experiments/results/*.csv` và dự đoán JSONL về máy để lưu Git và phân tích lỗi.

#### Cách 3 (Tùy chọn dự phòng khi mất mạng / không muốn bật Kaggle): Ollama trên máy local
Chỉ cần làm nếu bạn muốn test offline 1–2 câu trên CPU máy 32 GB RAM:
1. Cài Ollama tại `https://ollama.com/download` (hoặc `winget install Ollama.Ollama`).
2. Chạy `ollama pull qwen3:4b`.
3. Đổi `.env` về `LLM_BASE_URL=http://localhost:11434/v1`, `LLM_API_KEY=ollama`, `LLM_MODEL=qwen3:4b`.

---

### Bước P0.5 — Chạy kiểm tra sức khỏe toàn bộ môi trường

Chạy script có sẵn trong dự án:
```powershell
uv run python scripts/check_env.py
```

#### Kết quả mong đợi (Deliverable P0.5)
```text
[OK]   Đã tìm thấy file .env
[OK  ] Qdrant        : HTTP 200 (http://localhost:6333/readyz)
[OK  ] Neo4j         : Kết nối Bolt thành công (bolt://localhost:7687)
[OK  ] MLflow        : HTTP 200 (http://localhost:5000/health)
[OK  ] LLM Endpoint  : HTTP 200 (https://<your-kaggle-tunnel>.trycloudflare.com/v1/models)
Tất cả dịch vụ đã sẵn sàng!
```

#### Xử lý nhanh các lỗi hay gặp ở P0.5
| Thông báo lỗi | Nguyên nhân | Cách khắc phục |
|---|---|---|
| `Qdrant/Neo4j/MLflow: Không kết nối được` | Docker Desktop chưa chạy hoặc container chưa `up` | Mở Docker Desktop → chạy `docker compose up -d` → đợi 30–60s rồi test lại |
| `Neo4j: Unauthorized / authentication failure` | Đổi `NEO4J_PASSWORD` sau khi DB đã khởi tạo | Dừng container (`docker compose down`), xóa `docker_data/neo4j/data`, rồi `docker compose up -d` lại |
| `LLM Endpoint: Không kết nối được (trycloudflare.com)` | Phiên Kaggle đã tắt hoặc link tunnel đổi sang phiên mới | Chạy lại `notebooks/kaggle_qwen3_server.ipynb` trên Kaggle và cập nhật `LLM_BASE_URL` mới vào `.env` |
| `LLM Endpoint: HTTP 401` | `LLM_API_KEY` trong `.env` không khớp `--api-key` trên Kaggle | Kiểm tra `LLM_API_KEY` khớp với `API_KEY` đặt trong notebook Kaggle |
| `vLLM lỗi bfloat16 trên Kaggle T4` | Quên cờ `--dtype half` trên GPU T4 | Dùng đúng cờ `--dtype half` đã cấu hình sẵn trong `notebooks/kaggle_qwen3_server.ipynb` |
| `Chưa cài gói neo4j` | Chưa chạy `uv sync` hoặc chạy sai python ngoài `.venv` | Chạy `uv sync --extra dev` và luôn gọi lệnh qua `uv run python ...` |

---

### Bước P0.6 — Quy ước Git & Quản lý tài liệu khoa học (Zotero / BibTeX)

#### 1. Quy ước nhánh Git
Giữ nhánh `main` luôn ổn định (chỉ merge khi xong một mốc rõ ràng). Mỗi giai đoạn tạo một nhánh riêng:
- Phase 1 (tài liệu & khảo sát paper): `docs/phase1-literature-review`
- Phase 2 (dữ liệu luật & benchmark): `data/phase2-corpus-benchmark`
- Phase 3 (baselines M1–M4 & eval): `feat/phase3-baselines-eval`
- Phase 4 (CT-LegalRAG M5): `feat/phase4-ct-legalrag`
- Phase 5 (thực nghiệm & ablation): `exp/phase5-evaluation`
- Phase 6 (API + Frontend demo): `feat/phase6-demo-app`

Ví dụ tạo nhánh ngay khi bắt đầu Phase 1:
```powershell
git checkout -b docs/phase1-literature-review
```

#### 2. Thiết lập Zotero & BibTeX (Chuẩn bị cho 30–50 paper ở Phase 1)
1. Cài **Zotero** (`https://www.zotero.org/download/`) và tiện ích **Zotero Connector** cho trình duyệt.
2. Cài plugin **Better BibTeX for Zotero** để sinh citation key chuẩn dạng `nguyen2026crosslingual`, `chen2026legalgraphrag`.
3. Tạo 4 Collection con đúng theo 4 trụ cột nghiên cứu trong `docs/02_literature_review.md`:
   - `A_Legal_RAG_VN`
   - `B_Legal_GraphRAG`
   - `C_Temporal_IR_Legal`
   - `D_Condition_Verification`
4. Quy trình đọc mỗi bài báo ở Phase 1:
   - Lưu bài vào Zotero → Export/cập nhật BibTeX vào `docs/literature/references.bib`.
   - Ghi nhận 1 dòng đầy đủ (đặc biệt cột `limitations_and_future_work`) vào `docs/literature/papers_tracker.csv`.

---

## 3. Checklist nghiệm thu kết thúc Phase 0 (Gate 0)

Chỉ đánh dấu xong Phase 0 (và tick vào `ROADMAP.md`) khi đạt đủ 6 mục sau:

- [ ] **P0.1:** Có file `.env` hợp lệ, `git status` không hiện `.env`.
- [ ] **P0.2:** `uv sync --extra dev` thành công; `scripts/validate_data.py` báo `[OK]` với `sample_benchmark.jsonl`.
- [ ] **P0.3:** `docker compose ps` báo cả 3 dịch vụ `qdrant`, `neo4j`, `mlflow` đều `Up (healthy)` và truy cập được giao diện web.
- [ ] **P0.4:** Gọi được `Qwen/Qwen3-4B` qua Kaggle GPU Tunnel (hoặc Ollama dự phòng) và trả về JSON tiếng Việt hợp lệ. (Nhớ **Stop Session** trên Kaggle sau khi test xong để giữ quota GPU!)
- [ ] **P0.5:** `uv run python scripts/check_env.py` báo `[OK]` toàn bộ.
- [ ] **P0.6:** Đã thống nhất quy tắc nhánh Git và chuẩn bị sẵn Zotero + `docs/literature/references.bib`.
