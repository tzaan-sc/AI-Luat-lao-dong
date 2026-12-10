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
