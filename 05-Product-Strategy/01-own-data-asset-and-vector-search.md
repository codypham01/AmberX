# 01 — Own Data Asset: Building a DB Independent of Claude

> Bản tiếng Anh: [01-own-data-asset-and-vector-search_EN.md](01-own-data-asset-and-vector-search_EN.md). Hai bản có cùng nội dung; sửa bản này thì sửa bản kia trong cùng lần.

## 1. Câu hỏi xuất phát

Sau khi chốt loại sourcing tự động khỏi scope ([00 §4](00-strategic-direction-decision-log.md)), câu hỏi tiếp theo là: có cách nào xây một "DB riêng" — một tài sản dữ liệu tích luỹ theo thời gian — mà **không phụ thuộc vào Claude** cho mỗi lần truy vấn? Đây là trục khác với sourcing: không phải "đi lấy dữ liệu người khác đang giữ", mà là "giữ lại và tái sử dụng dữ liệu chính hệ thống đã hợp pháp xử lý qua".

## 2. Nguyên lý: Claude trích xuất một lần, DB dùng mãi

```
CV thô (PDF/DOCX)
     │
     ▼
Claude (1 lần, lúc ingest) ──► structured evidence JSON
                                {skills[], experience[], education[], evidence quotes...}
                                      │
                                      ▼
                         LƯU VĨNH VIỄN vào DB riêng (Postgres, v.v.)
                                      │
              ┌───────────────────────┼───────────────────────┐
              ▼                       ▼                       ▼
       Scoring Engine          Filter/Search SQL         Vector search
       (không AI)              (không AI)                (không cần Claude)
```

Claude chỉ chạm vào một hồ sơ **một lần** ở bước ingest (parse + extract evidence). Mọi thao tác về sau — tính lại điểm, lọc, tìm kiếm, so khớp với JD mới — chạy trên dữ liệu đã trích xuất, lưu trong DB của bạn.

`SPEC-ARCH-003` trong [`02-BA-Specification/01-functional-architecture-overview.md`](../02-BA-Specification/01-functional-architecture-overview.md) đã quy định đúng nguyên lý này ở phạm vi hẹp hơn: đổi trọng số/tiêu chí không được gọi lại AI nếu evidence đã có sẵn. Tài liệu này mở rộng nguyên lý đó thành kiến trúc dữ liệu chung.

## 3. Ba cách truy vấn DB không cần Claude

| # | Cách | Cơ chế | Chi phí AI |
|---|---|---|---|
| 1 | **Scoring Engine** (đã có trong [`03-scoring-and-weighting-engine-spec.md`](../02-BA-Specification/03-scoring-and-weighting-engine-spec.md)) | criterion × weight × evidence đã lưu = điểm — thuần toán học | Zero |
| 2 | **Filter/SQL trên trường có cấu trúc** | skills, số năm kinh nghiệm, địa điểm, học vấn đã được chuẩn hoá thành JSON structured từ bước ingest — query như DB thông thường | Zero |
| 3 | **Semantic/vector search** | Tính embedding cho mỗi hồ sơ **một lần** khi ingest (có thể dùng model embedding rẻ, kể cả model mã nguồn mở chạy local — không nhất thiết cùng nhà cung cấp với Claude), lưu vào vector index (`pgvector`, Qdrant, Weaviate); tìm kiếm sau đó là phép so sánh khoảng cách vector — thuần toán học | Zero (sau lần tính embedding ban đầu) |

## 4. Đây là cách hợp lệ để xây "data moat" — khác sourcing

Khác với sourcing (đi tìm dữ liệu người khác đang giữ — đã loại ở [00 §4](00-strategic-direction-decision-log.md)), đây là **tích luỹ dữ liệu chính khách hàng của hệ thống đã hợp pháp đưa vào** — mỗi CV một recruiter từng upload để chấm cho JD A vẫn nằm trong DB, tái sử dụng miễn phí khi JD B xuất hiện.

Đây đúng là **P2 — "Talent pool matching against the existing candidate database"** đã có sẵn trong roadmap ([`00-product-vision-and-scope.md` §8](../02-BA-Specification/00-product-vision-and-scope.md)), và [`10-system-architecture-and-data-flow-spec.md:252`](../02-BA-Specification/10-system-architecture-and-data-flow-spec.md) đã ghi: *"Candidate records already carry stored professional profiles and reusable `ai_cv` views"*.

## 5. Ranh giới pháp lý chưa được chốt — cần quyết định

> **P0 scope note** ([00 §8](00-strategic-direction-decision-log.md)): ở bản build đầu single-user chỉ có đúng một tenant, nên câu hỏi dưới đây **chưa cần chốt để bắt đầu**. Nó phải được trả lời trước khi implement P2 (talent pool matching) hoặc trước khi tenant thứ hai vào hệ thống — cái nào đến trước.

Câu hỏi mở, chưa có câu trả lời trong spec hiện tại: **DB này cô lập theo từng tenant (công ty/khách hàng), hay dùng chung across tenants?**

| Trường hợp | Đánh giá |
|---|---|
| Headhunter/agency dùng lại chính pool ứng viên của họ cho nhiều client (Persona P2 trong [`01-User-Requirements/00-overview-and-personas.md`](../01-User-Requirements/00-overview-and-personas.md)) | **Hợp lệ rõ ràng** — họ là data controller hợp pháp của toàn bộ pool |
| Công ty A upload CV, công ty B tìm kiếm trong pool đó | **Rơi vào đúng bẫy pháp lý** đã phân tích ở [00 §4.3](00-strategic-direction-decision-log.md) — công ty B không có quan hệ trực tiếp với ứng viên đó |
| In-house TA: CV ứng viên nộp cho JD A của công ty X có tự động "chảy" sang JD B cùng công ty X không | Về nguyên tắc hợp lệ (cùng một data controller), nhưng nên có cơ chế consent/retention rõ ràng thay vì ngầm định |

**Quyết định cần chốt trước khi implement P2:** mặc định DB cô lập theo tenant (an toàn pháp lý nhất), chỉ mở rộng chia sẻ trong phạm vi một tenant (ví dụ một agency với nhiều client) khi tenant đó xác nhận họ là data controller hợp pháp của toàn bộ pool.

## 6. Liên hệ

- [00-strategic-direction-decision-log.md](00-strategic-direction-decision-log.md) — bối cảnh loại sourcing, lý do pháp lý/chi phí/data moat
- [02-infrastructure-cost-and-database-choice.md](02-infrastructure-cost-and-database-choice.md) — chi phí thực tế để vận hành DB này
- [`02-BA-Specification/13-glossary.md`](../02-BA-Specification/13-glossary.md) — định nghĩa "Unified candidate profile"
