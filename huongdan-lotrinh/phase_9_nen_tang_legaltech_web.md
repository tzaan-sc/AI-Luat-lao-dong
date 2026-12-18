# Hướng dẫn triển khai PHASE 9: Nâng cấp Nền tảng Web thành Sản phẩm LegalTech Thực thụ (P9.1 – P9.5)

> **Mục tiêu:** Biến **LaoĐộngAI** từ công cụ hỏi đáp văn bản thuần túy thành nền tảng LegalTech toàn diện cho Người lao động, HR và sinh viên Luật: tải lên & rà soát điều khoản hợp đồng/quyết định (`PDF`, `DOCX`, `TXT`), streaming phản hồi thời gian thực (`SSE`), lưu trữ bền vững trên `SQLite` kèm thu thập phản hồi `👍/👎`, bảo vệ quyền riêng tư bằng lớp ẩn danh `PII Shield`, xuất biên bản In/PDF và kiểm thử tự động Frontend (`Vitest`).

---

## 1. Kiến trúc 5 nâng cấp cốt lõi

| Mục | Thành phần chính | Tệp mã nguồn | Giá trị thực tiễn |
| :--- | :--- | :--- | :--- |
| **P9.1** | Tải lên & Thẩm định Tài liệu (`PDF/DOCX/TXT`) | `src/ct_legalrag/tools/document_analyzer.py`<br>`POST /api/v1/documents/analyze` | Đọc hợp đồng lao động / quyết định sa thải, trích xuất trường cốt lõi và chỉ rõ điều khoản có dấu hiệu trái BLLĐ 2019–2026 & NĐ 293/2025 |
| **P9.2** | Streaming Thời gian Thực (`SSE`) | `POST /api/v1/query/stream`<br>`frontend/src/api.ts` | Phát sự kiện tiến trình thật (`stage` → `token` → `done`) thay cho bộ đếm giả lập; dừng tức thì bằng `AbortController` |
| **P9.3** | Lưu trữ Server (`SQLite`) & Phản hồi `👍/👎` | `src/ct_legalrag/api/storage.py`<br>`/api/v1/sessions`, `/api/v1/feedback` | Không mất phiên tư vấn khi đổi trình duyệt; ghi nhận lý do góp ý (`Sai điều luật`, `Thiếu ngoại lệ`, `Lập luận chưa sát`...) vào DB cục bộ `data/app_state.db` |
| **P9.4** | Lớp Ẩn danh `PII Shield` & In/Xuất PDF | `src/ct_legalrag/tools/pii_shield.py`<br>`frontend/src/styles.css` (`@media print`) | Tự che số CCCD/CMND, SĐT, email, MST, tài khoản ngân hàng & họ tên trước khi gửi ra cloud API và khôi phục khi hiển thị; xuất biên bản in/PDF sạch |
| **P9.5** | Kiểm thử Tự động Backend & Frontend | `tests/test_phase9.py`<br>`frontend/src/__tests__/` (`Vitest`) | Tự động kiểm chứng toàn bộ luồng upload, SSE, SQLite, PII Shield và tiện ích Frontend (`npm run test` & `pytest`) |

---

## 2. Lệnh kiểm chứng sau khi triển khai

```powershell
# 1. Cài gói multipart & kiểm thử Backend
uv sync --extra api --extra ingestion --extra dev
uv run pytest -q

# 2. Kiểm thử tự động Frontend (Vitest) & Build Production
Push-Location frontend
npm run test
npm run build
Pop-Location

# 3. Khởi chạy thực tế nền tảng LaoĐộngAI
uv run uvicorn ct_legalrag.api.main:app --reload --port 8000
# Terminal 2:
# Push-Location frontend; npm run dev
```

---

## 3. Lưu ý bảo mật & nguyên tắc khoa học

- Tệp `data/app_state.db` chứa lịch sử phiên và góp ý cục bộ đã nằm trong `.gitignore` (`*.db`), **không commit lên GitHub**.
- Tính năng **PII Shield** (`mask_pii: true`) thực hiện ẩn danh **hoàn toàn ở máy local** trước khi bất kỳ prompt nào rời máy đến Gemini API, đồng thời bảo toàn nguyên vẹn thông số pháp lý (ngày tháng, mức lương, số giờ làm thêm, loại hợp đồng).
- Không chỉnh sửa `data/benchmark/test.jsonl` (150 câu) hay kết quả thực nghiệm Phase 5.
