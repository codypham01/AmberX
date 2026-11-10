# 06 — Database Reference

**Mục đích:** tài liệu tham chiếu để chọn, dựng và phát triển tầng dữ liệu (database, object storage, queue, secrets) cho AmberX — từ bản single-user hiện tại tới multi-user, multi-tenant và single-tenant riêng cho khách hàng lớn.
**Trạng thái:** Draft v1.0 · Giá và giới hạn free tier **xác minh ngày 2026-09-11** — giá cloud thay đổi thường xuyên, luôn kiểm tra lại trang chính thức trước khi quyết định.
**Liên quan:** [`05-Product-Strategy/02-infrastructure-cost-and-database-choice.md`](../../05-Product-Strategy/02-infrastructure-cost-and-database-choice.md) (quyết định chi phí ở mức chiến lược) · [`02-BA-Specification/02-data-model-spec.md`](../../02-BA-Specification/02-data-model-spec.md) (schema gốc) · [`02-BA-Specification/10-system-architecture-and-data-flow-spec.md`](../../02-BA-Specification/10-system-architecture-and-data-flow-spec.md) §6 (các store cần có)
**English version:** [../en/README.md](../en/README.md) — bản tiếng Việt này là bản gốc

---

## Câu trả lời ngắn

**DB "chung nhất" cho cả single-user, multi-user, single-tenant và multi-tenant là PostgreSQL — không phải một nhà cung cấp cụ thể.**

Lý do: chỉ Postgres đồng thời có (1) ràng buộc quan hệ đủ mạnh cho các invariant của AmberX, (2) `pgvector` cho semantic search, và (3) Row-Level Security để cách ly tenant ngay trong DB. Và vì mọi nhà cung cấp dưới đây chạy cùng một Postgres, **cùng một schema** có thể đặt ở bất kỳ đâu: chung một DB (pool) cho nhiều khách nhỏ, hoặc DB riêng (silo) cho khách cần cách ly — chuyển qua lại bằng export/replication, không phải viết lại.

**Nơi chạy Postgres đó:**

| Giai đoạn | Khuyến nghị | Vì sao |
|---|---|---|
| **P0 — single-user (bây giờ)** | **Neon** (region Singapore) + **Cloudflare R2** | Free tier không bị pause thủ công, 100 project free, branching cho dev — điểm cao nhất ở cả hai giai đoạn |
| **Multi-tenant SaaS** | Ở lại Neon (gói trả phí), mỗi khách nhỏ chung một DB có RLS | Không phải migrate; khách lớn tách thành project riêng qua API |
| **Khách enterprise cần single-tenant / dữ liệu ở Việt Nam** | Cùng schema, đặt trên Postgres mà khách yêu cầu: AWS RDS/Aurora, Azure, cloud Việt Nam, hoặc tự host | Quyết định theo yêu cầu hợp đồng/pháp lý của khách, không theo sở thích kỹ thuật |

## Bảng xếp hạng tóm tắt

Điểm theo đúng mô hình chấm của chính AmberX ([03-scoring-and-weighting-engine-spec](../../02-BA-Specification/03-scoring-and-weighting-engine-spec.md)): tiêu chí × trọng số, mandatory rule có penalty/ceiling, band 90/80/70/60. **Điểm chung = điểm thấp hơn trong hai giai đoạn** — một DB chỉ "chung" khi nó không yếu ở giai đoạn nào. Chi tiết: [02-scoring-methodology.md](02-scoring-methodology.md), [03-scorecard.md](03-scorecard.md).

| # | Lựa chọn | P0 single-user | Production multi-tenant | **Điểm chung** | Band |
|---|---|---:|---:|---:|---|
| 1 | [Neon](10-neon.md) | 88.0 | 84.8 | **84.8** | strong |
| 2 | [Supabase](11-supabase.md) | 79.0 | 82.2 | **79.0** | good |
| 3 | [PlanetScale Postgres](14-other-managed-postgres.md#2-planetscale-postgres) | 77.0 | 82.8 | **77.0** | good |
| 4 | [AWS Aurora Serverless v2](12-aws-rds-aurora.md) | 74.0 | 83.3 | **74.0** | good |
| 4 | [Postgres tự host](13-self-hosted-postgres.md) | 74.0 | 77.1 | **74.0** | good |
| 6 | [Azure PostgreSQL Flexible](14-other-managed-postgres.md#3-azure-database-for-postgresql-flexible-server) | 73.0 | 82.5 | **73.0** | good |
| 7 | [AWS RDS for PostgreSQL](12-aws-rds-aurora.md) | 71.0 | 83.0 | **71.0** | good |
| 8 | [Railway](14-other-managed-postgres.md#4-railway) | 68.0 | 69.6 | **68.0** | moderate |
| 9 | [Nile](14-other-managed-postgres.md#1-nile) | 72.5 | 67.9 | **67.9** | moderate |
| 10 | [Render](14-other-managed-postgres.md#5-render) | 63.0 | 71.8 | **63.0** | moderate |
| 11 | [Cloud Việt Nam (Postgres)](14-other-managed-postgres.md#6-cloud-việt-nam-viettel-idc-vng-cloud-fpt-cloud) | 62.0 | 73.3 | **62.0** | moderate |
| 12 | [TiDB Cloud](20-non-postgres-alternatives.md#4-tidb-cloud-starter) | 68.0 | 50.3 | **50.3** | low |
| 13 | [MongoDB Atlas](20-non-postgres-alternatives.md#5-mongodb-atlas) | 59.0 | 48.5 | **48.5** | low |
| 14 | [Turso (libSQL)](20-non-postgres-alternatives.md#1-turso-libsql) | 67.5 | 47.8 | **47.8** | low |
| 15 | [SQLite nhúng](20-non-postgres-alternatives.md#3-sqlite-nhúng-file-trong-package) | 59.5 | 38.2 | **38.2** | low |
| 16 | [Cloudflare D1](20-non-postgres-alternatives.md#2-cloudflare-d1) | 49.3 | 34.2 | **34.2** | low |

**Cách đọc đúng bảng này:** ở cột Production, bảy lựa chọn Postgres đứng đầu chỉ cách nhau khoảng 3 điểm (82–85) — chênh lệch đó nằm trong sai số của việc chấm bằng phán đoán. Nghĩa là ở production, *nhà cung cấp Postgres nào cũng dùng được*; thứ quyết định là yêu cầu cụ thể của khách (cloud họ đang dùng, nơi dữ liệu phải nằm, chứng chỉ tuân thủ). Khoảng cách thật sự nằm ở **P0** (chi phí, pause, độ tiện khi phát triển) và giữa **Postgres với phần còn lại** (không có RLS → bị phạt ở multi-tenant).

## Cấu trúc folder

| File | Nội dung |
|---|---|
| [00-amberx-data-requirements.md](00-amberx-data-requirements.md) | AmberX thực sự cần gì từ tầng dữ liệu — rút từ spec, kèm ước lượng dung lượng |
| [01-tenancy-and-user-models.md](01-tenancy-and-user-models.md) | Ma trận single/multi-user × single/multi-tenant; pool / silo / hybrid; cách di chuyển tenant |
| [02-scoring-methodology.md](02-scoring-methodology.md) | Tiêu chí, trọng số hai giai đoạn, mandatory rule, cách tính điểm |
| [03-scorecard.md](03-scorecard.md) | Bảng điểm chi tiết từng tiêu chí, kèm lý do chấm |
| [04-postgres-implementation-guide.md](04-postgres-implementation-guide.md) | Hướng dẫn dựng chung cho **mọi** Postgres: schema, RLS, identity store, mã hoá, audit, pgvector, retention |
| [10-neon.md](10-neon.md) | Neon — khuyến nghị P0, chi tiết kết nối và lộ trình |
| [11-supabase.md](11-supabase.md) | Supabase — phương án thay thế gộp nhiều dịch vụ |
| [12-aws-rds-aurora.md](12-aws-rds-aurora.md) | AWS RDS / Aurora — cho khách enterprise trên AWS |
| [13-self-hosted-postgres.md](13-self-hosted-postgres.md) | Tự host (VPS, Oracle Free, máy chủ tại Việt Nam) |
| [14-other-managed-postgres.md](14-other-managed-postgres.md) | Nile, PlanetScale, Azure, Railway, Render, cloud Việt Nam, Google Cloud |
| [20-non-postgres-alternatives.md](20-non-postgres-alternatives.md) | Turso, D1, SQLite, TiDB, MongoDB, Firestore — vì sao xếp thấp, khi nào nên xem lại |
| [30-vector-search-options.md](30-vector-search-options.md) | pgvector vs vector DB riêng; chọn embedding model mà không phá Privacy Gate |
| [40-object-storage.md](40-object-storage.md) | Nơi lưu file CV/JD gốc: R2, Supabase Storage, S3, B2, tự host |
| [41-queue-cache-and-secrets.md](41-queue-cache-and-secrets.md) | Các store còn lại trong kiến trúc: job queue, cache, KMS/secret |
| [50-migration-and-exit-paths.md](50-migration-and-exit-paths.md) | Chuyển giữa các nhà cung cấp, tách/gộp tenant, tránh lock-in |
| [60-compliance-and-data-residency.md](60-compliance-and-data-residency.md) | Luật Bảo vệ dữ liệu cá nhân 2025 và ảnh hưởng tới việc chọn region |

**Đọc theo nhu cầu:**
- *Cần quyết định nhanh:* README → [03](03-scorecard.md) → [10](10-neon.md)
- *Chuẩn bị code tầng dữ liệu:* [00](00-amberx-data-requirements.md) → [01](01-tenancy-and-user-models.md) → [04](04-postgres-implementation-guide.md) → [10](10-neon.md) → [40](40-object-storage.md) → [41](41-queue-cache-and-secrets.md)
- *Có khách enterprise yêu cầu riêng:* [01](01-tenancy-and-user-models.md) → [60](60-compliance-and-data-residency.md) → [12](12-aws-rds-aurora.md) / [13](13-self-hosted-postgres.md) / [14](14-other-managed-postgres.md) → [50](50-migration-and-exit-paths.md)

## Những điều nghiên cứu này đã sửa lại so với tư vấn trước đó

Ghi rõ để không ai dựa vào thông tin cũ trong lịch sử trao đổi:

| Trước đây nói | Thực tế (2026-09-11) | Ảnh hưởng |
|---|---|---|
| "SQLite (Turso, D1) không có pgvector tương đương" | **Turso có vector search native** (DiskANN, cosine/L2). D1 thì không, phải ghép Vectorize | Lý do đúng để xếp SQLite thấp là **không có RLS/role** — càng quan trọng khi tính cả multi-tenant. Xem [20](20-non-postgres-alternatives.md) |
| "Oracle Always Free: 4 ARM core, 24 GB RAM, miễn phí vĩnh viễn theo hợp đồng" | Oracle đã **giảm còn 2 OCPU / 12 GB** trong 2026, thực thi không nhất quán, gần như không thông báo | "Free vĩnh viễn" là chính sách nhà cung cấp tự đổi được, không phải cam kết. Xem [13](13-self-hosted-postgres.md) |
| "Tự host object storage bằng MinIO" | **MinIO Community Edition đã bị archive** (4/2026), không còn bản vá bảo mật | Dùng Garage hoặc SeaweedFS. Xem [40](40-object-storage.md) |
| "Partition theo tháng để hết hạn thì DROP PARTITION — nên làm ngay" | Chỉ đúng khi mọi dòng trong partition hết hạn cùng lúc. Multi-tenant với retention khác nhau theo tổ chức thì không. Ở quy mô P0, `DELETE` + autovacuum là đủ | Partition là việc của lúc bảng lớn, không phải P0. Xem [04 §9](04-postgres-implementation-guide.md#9-retention-và-xoá-dữ-liệu) |
| Spec trích dẫn "Nghị định 13/2023/NĐ-CP" | Đã được thay bằng **Luật BVDLCN số 91/2025/QH15** + **Nghị định 356/2025/NĐ-CP**, hiệu lực 2026-01-01 | Cả bộ spec cần cập nhật căn cứ pháp lý. Xem [60](60-compliance-and-data-residency.md) |
| "Retention 180–365 ngày, hết hạn thì xoá" là đủ | Luật mới có điều khoản riêng về tuyển dụng (theo Rouse): cần consent của ứng viên, và **dữ liệu người không được tuyển phải xoá trừ khi có thoả thuận** | Retention phải tính theo sự kiện (kết thúc tuyển dụng) + bảng consent; 180–365 ngày chỉ là giới hạn trên. Talent pool (P2) cần consent riêng. Xem [60 §4](60-compliance-and-data-residency.md#4-thay-đổi-đề-xuất-cho-data-model) |

## Quy ước

| Quy ước | Nghĩa |
|---|---|
| "Xác minh 2026-09-11" | Đã đọc từ trang chính thức hoặc nguồn công khai vào ngày đó |
| "Tham khảo" | Con số từ nguồn thứ cấp hoặc kiến thức chung, **chưa** xác minh trong đợt này — kiểm tra trước khi dùng |
| P0 / P1 / P1.5 / P2 | Các giai đoạn trong [`00-product-vision-and-scope.md` §8](../../02-BA-Specification/00-product-vision-and-scope.md) |
| C1–C6 | Các lớp dữ liệu trong [`07-security-compliance-and-data-governance-spec.md` §2](../../02-BA-Specification/07-security-compliance-and-data-governance-spec.md) (C1 = danh tính ứng viên) |

## Cập nhật tài liệu này

Giá và free tier nên kiểm tra lại **mỗi 6 tháng** và **trước mọi quyết định có chi phí**. Khi cập nhật: sửa giá trong file nhà cung cấp, đổi ngày xác minh, và nếu điểm thay đổi thì sửa cả [03-scorecard.md](03-scorecard.md) lẫn bảng tóm tắt ở trên — hai nơi này phải luôn khớp nhau.
