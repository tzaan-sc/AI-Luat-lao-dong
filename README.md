# CT-LegalRAG — Condition-aware Temporal Legal RAG cho Pháp luật Lao động Việt Nam

> **Đề tài nghiên cứu:** Nghiên cứu phương pháp truy xuất và suy luận pháp luật lao động Việt Nam có nhận thức về **điều kiện pháp lý**, **ngoại lệ** và **hiệu lực văn bản theo thời gian**.

---

## 1. Tổng quan nhanh

| Hạng mục | Nội dung chốt |
|---|---|
| **Phương pháp đề xuất** | **CT-LegalRAG** (Condition-aware Temporal Legal RAG) |
| **Lĩnh vực & Phạm vi** | Pháp luật Lao động Việt Nam — trọng tâm thực nghiệm: **Chấm dứt hợp đồng lao động** |
| **Đối tượng phục vụ** | **Cả hai (Option C)**: Người lao động (NLĐ) & Người sử dụng lao động (NSDLĐ) |
| **Nguồn pháp luật cốt lõi** | BLLĐ 45/2019/QH14 (và VBHN 18/VBHN-VPQH ngày 12/02/2026), NĐ 145/2020/NĐ-CP, Luật Việc làm 38/2013/QH13 & 74/2025/QH15, NĐ 337/2025/NĐ-CP |
| **Mô hình đối chứng** | M1 (Naive RAG), M2 (Hybrid RAG), M3 (GraphRAG), M4 (Temporal RAG), **M5 (CT-LegalRAG)** |
| **Stack công nghệ** | Python 3.11 (`uv`), Qwen3-4B, BGE-M3, BGE Reranker, Qdrant, Neo4j, BM25, Underthesea, FastAPI, React + TS, MLflow, RAGAS/DeepEval |

---

## 2. Cấu trúc thư mục dự án

```text
AI-Luat-lao-dong/
├── ROADMAP.md                      # Lộ trình triển khai chi tiết từng bước nhỏ (Phase 0 -> Phase 6)
├── pyproject.toml                  # Quản lý gói Python (dùng với uv)
├── docker-compose.yml              # Hạ tầng local: Qdrant + Neo4j + MLflow
├── .env.example                    # Mẫu biến môi trường
├── configs/
│   └── experiment.yaml             # Cấu hình chung cho thực nghiệm M1–M5
├── docs/                           # Tài liệu nghiên cứu nền tảng (Làm trước khi code!)
│   ├── 01_research_scope.md
│   ├── 02_literature_review.md
│   ├── 03_research_gap_matrix.md
│   ├── 04_research_questions_and_method.md
│   ├── 05_experimental_design.md
│   └── literature/
│       └── papers_tracker.csv      # Bảng quản lý 30–50 bài báo khoa học
├── data/
│   ├── README.md                   # Quy ước dữ liệu & nguồn pháp luật chính thống
│   ├── raw/                        # Văn bản luật gốc tải từ VBPL / Công báo
│   ├── processed/                  # Điều khoản đã chuẩn hóa + Temporal Metadata
│   ├── schemas/                    # JSON Schema văn bản luật, Ontology Neo4j, Schema Benchmark
│   └── benchmark/                  # Bộ dữ liệu đánh giá (dev / test) + file mẫu
├── src/ct_legalrag/                # Mã nguồn chính theo kiến trúc 5 module
├── experiments/                    # Kịch bản chạy baselines, ablation & kết quả
├── notebooks/                      # Notebook phân tích dữ liệu và phân tích lỗi
├── scripts/
│   └── check_env.py                # Script kiểm tra môi trường & kết nối dịch vụ
├── frontend/                       # Giao diện demo React + TypeScript (Phase 6)
└── tests/                          # Unit tests
```

---

## 3. Bắt đầu nhanh (Quick Start)

> **Nguyên tắc nghiên cứu:** Hoàn thành **Phase 0 (Setup)** và **Phase 1 (Literature Review + Chốt Research Gap)** trong thư mục [`docs/`](./docs/) trước khi viết code pipeline chính. Xem chi tiết từng bước tại [**ROADMAP.md**](./ROADMAP.md).

### Bước 1: Tạo biến môi trường
```powershell
Copy-Item .env.example .env
```

### Bước 2: Cài môi trường Python với `uv`
```powershell
uv sync
```

### Bước 3: Khởi động Qdrant, Neo4j và MLflow bằng Docker
```powershell
docker compose up -d
```

- Qdrant Dashboard: `http://localhost:6333/dashboard`
- Neo4j Browser: `http://localhost:7474` (tài khoản mặc định xem trong `.env.example`)
- MLflow UI: `http://localhost:5000`

### Bước 4: Kiểm tra môi trường
```powershell
uv run python scripts/check_env.py
```

---

## 4. Lưu ý quan trọng về pháp lý

Hệ thống này được xây dựng cho mục đích **nghiên cứu khoa học về AI và truy xuất/suy luận tri thức pháp luật**, không thay thế tư vấn pháp lý chính thức của luật sư hoặc cơ quan nhà nước có thẩm quyền.
