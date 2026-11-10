# 00 — AmberX cần gì từ tầng dữ liệu

Mọi điểm số trong folder này đo một lựa chọn DB **so với danh sách yêu cầu dưới đây**, không so với "DB tốt nói chung". Mỗi yêu cầu truy về một điều khoản cụ thể trong spec — nếu spec đổi, tiêu chí chấm phải đổi theo.

## 1. Bảy store trong kiến trúc

Theo [`10-system-architecture-and-data-flow-spec.md` §6](../../02-BA-Specification/10-system-architecture-and-data-flow-spec.md), AmberX không cần "một database" mà cần bảy nơi lưu với vai trò khác nhau:

| Store | Chứa gì | Lớp dữ liệu | Khuyến nghị cho P0 | Tài liệu |
|---|---|---|---|---|
| **Operational DB** | Requisition (kèm metadata đăng tuyển), criteria, candidate (hồ sơ nghề nghiệp), AI analysis, score, decision, JD feature snapshot; dữ liệu tham chiếu: danh mục địa điểm, benchmark thị trường nhập tay ([spec 14](../../02-BA-Specification/14-talent-supply-and-jd-effectiveness-spec.md)) | C2, C3 | Postgres (Neon) | [04](04-postgres-implementation-guide.md), [10](10-neon.md) |
| **Identity store** | Họ tên, liên hệ, địa chỉ, ngày sinh, giấy tờ — đã mã hoá | **C1** | **Schema riêng** trong cùng Postgres, role riêng, mã hoá phía ứng dụng | [04 §5](04-postgres-implementation-guide.md#5-identity-store-c1-và-mã-hoá) |
| **Audit store** | `audit_entry`, `privacy_processing_record` — append-only | C4 | Schema riêng trong cùng Postgres, chặn UPDATE/DELETE | [04 §6](04-postgres-implementation-guide.md#6-audit-append-only) |
| **Analytics store** | Aggregate, read model — không có danh tính | C6 | Chưa cần tách: view/materialized view trong cùng Postgres | [04 §10](04-postgres-implementation-guide.md#10-analytics-store) |
| **Object store** | File CV/JD gốc, text đã trích xuất | C1 (file gốc chứa PII) | Cloudflare R2, file được mã hoá trước khi upload | [40](40-object-storage.md) |
| **Queue / job store** | Trạng thái batch, work item, retry | — | Bảng job trong chính Postgres | [41](41-queue-cache-and-secrets.md) |
| **Secret store / KMS** | API key Claude, khoá mã hoá | C5 | KMS của một cloud + biến môi trường | [41](41-queue-cache-and-secrets.md) |

**Ý chính cho P0:** bảy store logic có thể gói trong **hai dịch vụ vật lý** (một Postgres + một object storage), cộng một KMS. Tách thành nhiều dịch vụ là việc của lúc có tải thật — không phải điều kiện để bắt đầu.

## 2. Yêu cầu bắt buộc (mandatory)

Không đáp ứng những điều này thì DB bị loại hoặc bị phạt điểm nặng — xem cách áp dụng ở [02-scoring-methodology.md](02-scoring-methodology.md).

| # | Yêu cầu | Truy về spec | Vì sao DB phải lo, không để app lo |
|---|---|---|---|
| R-1 | Khoá ngoại, transaction, CHECK constraint | `INV-CRIT-01` (tổng trọng số = 100), `INV-SCORE-02`, FK khắp [02-data-model-spec](../../02-BA-Specification/02-data-model-spec.md) | Invariant chỉ kiểm trong code sẽ bị phá bởi một đường ghi quên kiểm |
| R-2 | Vector search (trong DB hoặc dịch vụ đi kèm hạng nhất) | [`05-Product-Strategy/01` §3](../../05-Product-Strategy/01-own-data-asset-and-vector-search.md) — talent pool matching (P2) | Dữ liệu vector nằm tách khỏi dữ liệu quan hệ = hai nơi phải xoá khi erasure, hai nơi phải cách ly tenant |
| R-3 | Mã hoá at rest | `K-1` ([07 §4](../../02-BA-Specification/07-security-compliance-and-data-governance-spec.md)) | Yêu cầu tối thiểu với dữ liệu ứng viên |
| R-4 | Cơ chế cách ly/phân quyền ở tầng DB | `AC-1`, `AC-2`, `X-7` ([01 §6](../../02-BA-Specification/01-functional-architecture-overview.md)): *"không có đường bypass nội bộ"* | Khi có nhiều tổ chức chung một DB, lỗi thiếu `WHERE organization_id = ...` ở app là rò dữ liệu giữa các công ty |

## 3. Yêu cầu quan trọng (không loại, nhưng ảnh hưởng điểm)

| # | Yêu cầu | Truy về spec |
|---|---|---|
| R-5 | Tách được khoá mã hoá của C1 khỏi C2/C3, hỗ trợ xoá bằng huỷ khoá (crypto-erasure) | `K-2`, `SPEC-DATA-002`, [06 §8](../../02-BA-Specification/06-privacy-anonymization-engine-spec.md) |
| R-6 | Kiểm soát được vị trí lưu dữ liệu | `organization.data_region`, `ENV-5`; luật BVDLCN ([60](60-compliance-and-data-residency.md)) |
| R-7 | Bảng append-only thật sự (không sửa, không xoá) | `INV-AUDIT-01`, `INV-PIPE-01` |
| R-8 | Retention tự động, xoá theo từng ứng viên | `RET-1`, `RET-2`, [02 §10](../../02-BA-Specification/02-data-model-spec.md) |
| R-9 | Backup mã hoá, restore được, giữ quyền truy cập | `OP-5` |
| R-10 | Dev/test không chạm dữ liệu thật | `ENV-1`, `OP-1` |
| R-11 | Batch song song, resume sau khi restart, không xử lý trùng | `REL-3`, `REL-4`, §5 ([10](../../02-BA-Specification/10-system-architecture-and-data-flow-spec.md)) |
| R-12 | Chuyển từ single-user → multi-user → multi-tenant **không đổi nền tảng** | [`00-product-vision-and-scope.md` §8.1](../../02-BA-Specification/00-product-vision-and-scope.md) `SU-2`, `SU-4` |

## 4. Ước lượng dung lượng

Ước lượng để biết free tier chịu được bao lâu. **Đây là con số giả định**, dựa trên cấu trúc bảng trong spec — cần đo lại khi có dữ liệu thật.

### 4.1 Mỗi lượt ứng viên được chấm (một CV × một requisition)

| Thành phần | Kích thước ước tính | Ghi chú |
|---|---:|---|
| `candidate.professional_profile` (JSON) | 5–15 KB | Mỗi field kèm provenance + confidence nên nặng hơn JSON thường |
| `ai_cv.content` | 5–20 KB | Bản ẩn danh gửi cho Claude |
| `ai_analysis` | 5–15 KB | Assessment, evidence, strengths/weaknesses |
| `match_score` (gồm `scoring_template_snapshot`) | 3–6 KB | Snapshot cấu hình được lưu đầy đủ theo spec |
| `score_breakdown_item` × ~7 | ~7 KB | Mỗi dòng có evidence quote |
| Embedding (1024 chiều × float32) + index HNSW | ~8–12 KB | 1536 chiều thì ~12–18 KB |
| Audit, pipeline event, privacy record | ~3 KB | |
| **Tổng DB** | **~40–80 KB** | Lấy trung bình ~60 KB để tính |
| File CV gốc (object storage) | 100 KB – 2 MB | Bản scan có thể tới 25 MB (giới hạn upload) — lấy trung bình ~500 KB |

`extracted_text` đã được spec đặt ở object storage (`extracted_text_ref`), nên không làm DB phình.

### 4.2 Free tier chịu được bao nhiêu

| Giới hạn | Tương đương |
|---|---|
| Neon free 0.5 GB / project | ~6.000–8.000 lượt ứng viên được chấm |
| Supabase free 500 MB | ~6.000–8.000 lượt |
| Cloudflare R2 free 10 GB | ~20.000 file CV (trung bình 500 KB) |

### 4.3 Với cách dùng single-user

Giả định một người dùng xử lý **~300 CV/tháng**:

| Sau | DB | Object storage |
|---|---:|---:|
| 6 tháng | ~110 MB | ~0.9 GB |
| 12 tháng | ~220 MB | ~1.8 GB |
| 12 tháng + retention 365 ngày | **phẳng ở ~220 MB** | **phẳng ở ~1.8 GB** |

Kết luận: ở quy mô single-user, free tier đủ dùng lâu dài nếu bật retention. Giới hạn đầu tiên bạn chạm sẽ không phải dung lượng mà là **tính năng** — ví dụ Neon free chỉ giữ lịch sử khôi phục 6 giờ, nên cần tự backup (xem [10 §6](10-neon.md#6-backup-và-khôi-phục)).

### 4.4 Nguồn ứng viên, hiệu quả JD & tín hiệu CV (spec 14, 15)

Dung lượng không đáng kể: mỗi phiên bản JD một dòng `jd_feature_snapshot` (~2–5 KB), vài trăm dòng `location_reference` dùng chung mọi tenant, và danh sách `market_benchmark` nhập tay. Không thêm kho, không thêm chi phí AI: nguồn ứng viên, độ khó và xu hướng là aggregate SQL trên dữ liệu đã có. Yêu cầu thực sự là **ghi metadata đăng tuyển từ P0** (`posted_at`, `work_mode`, `posting_channels`, `intake_completeness`), vì không bổ sung ngược được. `cv_signal_snapshot` thêm ~1–2 KB mỗi ứng viên đã chấm (nằm gọn trong mức trung bình ~60 KB) và cũng phải ghi từ P0.

## 5. Những gì tầng dữ liệu KHÔNG cần ở P0

Để tránh xây thừa (xem thêm nguyên tắc "thiết kế theo hình dạng đích, cấp phát theo thực tế" ở [01](01-tenancy-and-user-models.md)):

| Không cần bây giờ | Khi nào cần |
|---|---|
| Read replica, connection pooler riêng | Khi có nhiều instance app hoặc hàng trăm kết nối đồng thời |
| Vector DB riêng (Qdrant, Pinecone) | Khi vượt vài triệu vector hoặc QPS cao — xem [30](30-vector-search-options.md) |
| Redis/cache | Khi dashboard chậm dù đã có index và materialized view |
| Analytics store tách riêng (warehouse) | Khi truy vấn analytics làm chậm luồng screening |
| Partition bảng | Khi bảng lớn vượt vài triệu dòng — xem [04 §9](04-postgres-implementation-guide.md#9-retention-và-xoá-dữ-liệu) |
| DB instance riêng cho identity store | Khi có khách yêu cầu, hoặc khi tách region cho C1 — xem [60](60-compliance-and-data-residency.md) |
