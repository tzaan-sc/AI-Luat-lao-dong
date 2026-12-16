# HƯỚNG DẪN TRIỂN KHAI PHASE 6 — DEMO WEB (FASTAPI + REACT/TS) & BÁO CÁO KHOA HỌC

> **Mục tiêu:** Đóng gói toàn bộ nghiên cứu **CT-LegalRAG** thành sản phẩm demo tương tác có thể kiểm chứng căn cứ pháp lý (Ma trận Điều kiện/Ngoại lệ, nhãn hiệu lực theo thời gian, đối chiếu Naive RAG vs CT-LegalRAG, tra cứu lịch sử sửa đổi điều luật) và hoàn thiện **Bản thảo Báo cáo Khoa học** kèm biểu đồ 300 DPI + kịch bản bảo vệ.

---

## Kiến trúc Demo (`P6.1` + `P6.2`)

```
Frontend React + TypeScript + Vite (http://localhost:5173)
  ├─ Ô nhập tình huống + chọn Ngày sự việc + Vai trò (NLĐ / NSDLĐ / Tự động) + 3 Kịch bản Demo 1-click
  ├─ Nút bật "So sánh Naive RAG vs CT-LegalRAG" (dùng trực tiếp khi bảo vệ đề tài!)
  ├─ Cột trái: Kết luận pháp lý + Câu trả lời 5 phần + Cảnh báo miễn trừ pháp lý
  ├─ Cột phải: Bảng kiểm chứng Điều kiện & Ngoại lệ (SATISFIED / VIOLATED / MISSING_INFO)
  │            + Thẻ Căn cứ pháp lý có nhãn hiệu lực + Drawer xem Toàn văn & Lịch sử sửa đổi
  └─ Tab "Kết quả Thực nghiệm": Bảng Main Table (M1–M5) & Ablation Study đọc trực tiếp từ CSV
        │ HTTP JSON (/api/v1/*)
        ▼
Backend FastAPI (http://localhost:8000 | Swagger: http://localhost:8000/docs)
  ├─ GET  /api/v1/health                (kiểm tra Qdrant, Neo4j, BM25, LLM)
  ├─ GET  /api/v1/demo-scenarios        (3 kịch bản bảo vệ chuẩn P6.4)
  ├─ GET  /api/v1/benchmark-results     (Main Table + Ablation Study Phase 5)
  ├─ POST /api/v1/query                 (chạy CT-LegalRAG M5 + tùy chọn so sánh Naive RAG)
  └─ GET  /api/v1/articles/{unit_id}    (toàn văn điều khoản + lịch sử sửa đổi AMENDS/REPLACES)
```

---

## Lệnh khởi chạy Demo tại local

```powershell
# Terminal 1: Chạy Backend FastAPI (tự động dùng LLM trong .env nếu bật, hoặc fallback Offline Verified Mode cực nhanh!)
uv run uvicorn ct_legalrag.api.main:app --reload --port 8000

# Terminal 2: Chạy Frontend React + TypeScript
cd frontend
npm install
npm run dev
```

Truy cập:
- **Web Demo:** http://localhost:5173
- **Swagger API Docs:** http://localhost:8000/docs
- **MLflow UI (15 runs M1–M5 & Ablation):** http://localhost:5000

---

## Checklist hoàn thành Phase 6
- [ ] **P6.1:** FastAPI Backend (`src/ct_legalrag/api/`) + bộ kiểm thử API `tests/test_api.py` pass 100%.
- [ ] **P6.2:** Frontend React + TypeScript (`frontend/`) build production sạch (`npm run build` 0 lỗi).
- [ ] **P6.3:** Biểu đồ chuẩn xuất bản 300 DPI (`docs/figures/*.png`) + Bản thảo Báo cáo Khoa học hoàn chỉnh (`docs/09_final_research_report.md`).
- [ ] **P6.4:** 3 Kịch bản Demo bảo vệ + Slide outline (`docs/10_defense_demo_script.md`) + cập nhật `README.md` và `ROADMAP.md`.
