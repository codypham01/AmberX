# 14 — Các nhà cung cấp Postgres managed khác

Sáu lựa chọn đã chấm điểm và một lựa chọn chỉ ghi chú. Tất cả đều là Postgres, nên toàn bộ [04-postgres-implementation-guide.md](04-postgres-implementation-guide.md) áp dụng được — trừ các điểm khác biệt ghi rõ bên dưới.

| Lựa chọn | P0 | Production | **Chung** | Band | Dùng khi |
|---|---:|---:|---:|---|---|
| [Nile](#1-nile) | 72.5 | 67.9 | **67.9** | moderate | Muốn Postgres "sinh ra để multi-tenant", chấp nhận vendor trẻ |
| [PlanetScale Postgres](#2-planetscale-postgres) | 77.0 | 82.8 | **77.0** | good | Cần HA rẻ, danh tiếng vận hành tốt, không cần free tier |
| [Azure PG Flexible](#3-azure-database-for-postgresql-flexible-server) | 73.0 | 82.5 | **73.0** | good | Tổ chức/khách đã dùng Microsoft (Entra ID, Azure) |
| [Railway](#4-railway) | 68.0 | 69.6 | **68.0** | moderate | Prototype nhanh, deploy app + DB cùng chỗ |
| [Render](#5-render) | 63.0 | 71.8 | **63.0** | moderate | App đã chạy trên Render |
| [Cloud Việt Nam](#6-cloud-việt-nam-viettel-idc-vng-cloud-fpt-cloud) | 62.0 | 73.3 | **62.0** | moderate | Dữ liệu bắt buộc nằm tại Việt Nam |
| [Google Cloud SQL / AlloyDB](#7-google-cloud-sql--alloydb-chưa-chấm-điểm) | — | — | — | — | Khách đã ở Google Cloud |

---

## 1. Nile

**Là gì:** Postgres được thiết kế lại cho SaaS B2B — tenant là khái niệm có sẵn trong DB, mỗi tenant là một "virtual tenant database" được cách ly, có thể đặt trên compute riêng.

### Giá (xác minh 2026-09-11)

| | Free | Pro | Scale |
|---|---|---|---|
| Phí | $0 | $15/tháng | $350/tháng |
| Storage | 1 GB (+$1.50/GB) | 5 GB (+$1.00/GB) | |
| Query tokens | 50 triệu (+$0.06/triệu) | 150 triệu (+$0.05/triệu) | |
| Kết nối | 500 | 10.000 | |
| Tenant DB | Không giới hạn | Không giới hạn | |
| Pause | **Không bao giờ**, không cold start | | |
| SLA | — | 99.95% | |

### Ưu và nhược với AmberX

| Ưu | Nhược |
|---|---|
| Cách ly tenant có sẵn, kể cả cho vector (`pgvector`) | Bảng tenant-aware dùng quy ước riêng của Nile (cột `tenant_id`, bảng `tenants` hệ thống) — **schema lệch khỏi bản chuẩn ở [04](04-postgres-implementation-guide.md)**, nên mất đúng thứ làm Postgres "chung nhất" |
| Free không pause, không cold start | Tính phí theo query token — khó ước lượng trước |
| Tenant không giới hạn ở mọi gói | Storage đắt ($1–1.50/GB) |
| | Vendor trẻ; chưa xác minh region Singapore và chứng chỉ |

### Kết nối

- Connection string Postgres chuẩn lấy từ console Nile; driver `pg`/`psycopg` dùng bình thường.
- Tenant context đặt bằng tham số session riêng của Nile (theo tài liệu Nile: `SET nile.tenant_id = '<uuid>'`) — thay cho `app.current_org_id` ở [04 §7.1](04-postgres-implementation-guide.md#71-tenant-context). Kiểm tra cách tham số này cư xử với connection pool trước khi dùng.

**Kết luận:** hay về ý tưởng, nhưng với AmberX lợi ích (RLS có sẵn) nhỏ hơn cái giá (schema riêng, vendor trẻ). Postgres chuẩn + RLS tự viết cho kết quả tương đương mà vẫn di động.

---

## 2. PlanetScale Postgres

**Là gì:** PlanetScale (nổi tiếng với MySQL/Vitess) nay có Postgres managed, tính giá theo cluster cố định.

### Giá (xác minh 2026-09-11 trừ khi ghi khác)

| Hạng mục | Giá |
|---|---|
| Free tier | Không có |
| Rẻ nhất: PS-5 single node | **$5/tháng** — 1/16 vCPU, 512 MiB RAM |
| PS-5 HA (1 primary + 2 replica) | $15/tháng |
| Các cỡ lớn hơn | Tới PS-2560 (32 vCPU, 256 GB), mỗi bậc gần gấp đôi |
| Storage, egress, backup | Tính riêng — nguồn thứ cấp ghi $0.50/GB vượt 10 GB, egress $0.06/GB vượt 100 GB (tham khảo) |
| Kết nối private (PrivateLink/PSC) | $0.01/GB |

### Ưu và nhược

| Ưu | Nhược |
|---|---|
| HA 3 node chỉ $15/tháng | Không free tier |
| `pgvector` + `pgvectorscale` | Silo = một cluster/tenant, tối thiểu $5 |
| Có `aws ap-southeast-1` (Singapore) | Postgres là sản phẩm mới hơn mảng MySQL của họ |
| Postgres chuẩn — [04](04-postgres-implementation-guide.md) chạy nguyên văn | |

**Dùng khi:** P1 trở đi, muốn HA thật với giá thấp và không cần scale-to-zero. Là ứng viên tốt cho DB pool production nếu rời Neon.

---

## 3. Azure Database for PostgreSQL Flexible Server

### Giá

| Hạng mục | Giá | Trạng thái |
|---|---|---|
| Burstable B1ms (1 vCPU, 2 GiB) | Từ ~$12/tháng ở US East; Southeast Asia cao hơn | Tham khảo |
| Tài khoản Azure miễn phí | Thường kèm giờ chạy B1ms + storage trong 12 tháng | Tham khảo — chưa xác minh đợt này |
| Chính xác theo region | [Trang giá chính thức](https://azure.microsoft.com/en-us/pricing/details/postgresql/flexible-server/) hoặc Azure Pricing Calculator, chọn **Southeast Asia** | |

### Điểm riêng của Azure

| Điểm | Chi tiết |
|---|---|
| **Phải allowlist extension** | Trước khi `CREATE EXTENSION vector`, thêm `vector` vào server parameter `azure.extensions`. Quên bước này là lỗi đầu tiên mọi người gặp |
| Vector | `pgvector` và extension DiskANN riêng của Azure (`pg_diskann`) cho index lớn |
| Xác thực | Microsoft Entra ID — tiện nếu khách đã quản lý người dùng bằng Microsoft 365/Entra |
| Mã hoá | CMK qua Azure Key Vault |
| Mạng | Private access (VNet integration) hoặc public có firewall |
| HA | Zone-redundant HA ở tier General Purpose trở lên |
| Backup | Tự động, giữ 7–35 ngày |
| Region | Southeast Asia (Singapore); không có Việt Nam |
| Liên quan Neon | Neon đã ngừng nhận project mới trên region Azure — muốn Postgres "trên Azure" thì dùng Flexible Server |

### Kết nối

```text
postgresql://amberx_app:<mật-khẩu>@amberx-prod.postgres.database.azure.com:5432/amberx?sslmode=verify-full
```

Dùng chứng chỉ CA của Azure cho `verify-full`. Pooling: Flexible Server có PgBouncer tích hợp (bật qua server parameter) — cổng riêng, chế độ transaction.

**Dùng khi:** công ty của bạn hoặc khách enterprise bắt buộc dùng Azure. Chuyển từ Neon sang bằng `pg_dump`/logical replication ([50](50-migration-and-exit-paths.md)).

---

## 4. Railway

### Giá (xác minh 2026-09-11)

| Gói | Giá |
|---|---|
| Trial | $5 credit một lần, hết hạn sau 30 ngày |
| Hobby | $5/tháng, gồm $5 usage |
| Tài nguyên | Tính theo vCPU, RAM, volume, egress đã dùng |

### Đánh giá

| Ưu | Nhược |
|---|---|
| Deploy app + Postgres cùng một nơi, rất nhanh | Postgres chạy như container trên volume — gần "tự host có giao diện" hơn là DBaaS |
| Có template Postgres + pgvector | Tính năng bảo mật/tuân thủ và vận hành DB mỏng |
| Có region Singapore | Không có free tier lâu dài |

**Dùng khi:** prototype/demo cần dựng cả stack trong một buổi. Không khuyến nghị cho dữ liệu ứng viên thật.

---

## 5. Render

### Giá (xác minh 2026-09-11)

| Hạng mục | Giá |
|---|---|
| Postgres free | 1 GB, **hết hạn sau 30 ngày**; sau 14 ngày gia hạn thì **xoá cả DB lẫn dữ liệu** |
| Postgres trả phí | Từ $6/tháng (Basic-256mb) + storage $0.30/GB-tháng |

### Đánh giá

| Ưu | Nhược |
|---|---|
| Giá trả phí thấp, dễ dùng | Free tier tự xoá dữ liệu → **không dùng được làm DB thật**, kể cả P0 |
| Có `pgvector`, có region Singapore | Tính năng DB và tuân thủ mỏng hơn nhà cung cấp chuyên DB |

**Dùng khi:** app đã chạy trên Render và muốn DB cùng chỗ — dùng gói trả phí.

---

## 6. Cloud Việt Nam (Viettel IDC, VNG Cloud, FPT Cloud)

**Vì sao có mặt:** là cách trực tiếp nhất để dữ liệu nằm trong lãnh thổ Việt Nam ([60](60-compliance-and-data-residency.md)).

| Nhà cung cấp | Điều đã xác minh (2026-09-11) |
|---|---|
| Viettel IDC | 11 data center ở 3 miền; đang xây data center hyperscale 140 MW tại TP.HCM (dự kiến 2030) |
| VNG Cloud | Data center VINA DATA; hợp tác với ST Telemedia xây data center 60 MW |
| FPT Cloud | Nền tảng cloud dựa trên VMware/OpenStack |

**Giá và danh mục DB managed không xác minh được qua nguồn công khai** — cần liên hệ báo giá. Điểm số của mục này vì vậy có độ tin cậy thấp hơn các mục khác.

### Hai cách triển khai

| Cách | Khi nào |
|---|---|
| **VM của cloud VN + Postgres tự vận hành** theo [13](13-self-hosted-postgres.md) | Mặc định — kiểm soát được phiên bản Postgres và `pgvector` |
| **DB managed của nhà cung cấp** | Chỉ khi họ trả lời "có" cho các câu hỏi dưới đây |

### Câu hỏi phải hỏi nhà cung cấp trước khi ký

| Câu hỏi | Vì sao |
|---|---|
| Phiên bản Postgres? Có `pgvector` không, bản nào (cần ≥ 0.8)? | M2, [04 §8](04-postgres-implementation-guide.md#8-vector-search-với-pgvector) |
| Có cho tạo role, bật RLS, dùng constraint trigger không? | [04 §2, §4, §7](04-postgres-implementation-guide.md) |
| Mã hoá at rest? Có HSM/KMS để quản lý khoá không? | `K-1`, `K-2` |
| PITR bao nhiêu ngày? Backup lưu ở đâu (có ra khỏi VN không)? | `OP-5`, luật chuyển dữ liệu |
| Có object storage S3-compatible tại VN không? | File CV gốc cũng phải ở VN |
| Chứng chỉ: ISO 27001, PCI DSS, chứng nhận an toàn thông tin cấp độ? | Khách enterprise sẽ hỏi |
| SLA, hỗ trợ ngoài giờ, kênh báo sự cố? | K9 |
| Giá theo vCPU, RAM, GB, egress; có cam kết tối thiểu không? | K7, K8 |

---

## 7. Google Cloud SQL / AlloyDB (chưa chấm điểm)

Không chấm vì chưa xác minh giá trong đợt này. Ghi chú để tham khảo khi có khách trên Google Cloud:
- Có region `asia-southeast1` (Singapore); hỗ trợ `pgvector`.
- AlloyDB có index vector riêng dựa trên ScaNN cho tập dữ liệu lớn.
- CMK qua Cloud KMS, IAM database authentication.
- Là Postgres — [04](04-postgres-implementation-guide.md) áp dụng; chuyển vào/ra bằng `pg_dump` hoặc Database Migration Service.

## Nguồn

- Nile pricing: <https://www.thenile.dev/pricing> (xác minh 2026-09-11); Nile pgvector: <https://www.thenile.dev/docs/ai-embeddings/vectors/pg_vector>
- PlanetScale pricing: <https://planetscale.com/pricing> (xác minh 2026-09-11); PlanetScale pgvector: <https://planetscale.com/docs/postgres/extensions/pgvector>
- Azure PostgreSQL Flexible Server pricing: <https://azure.microsoft.com/en-us/pricing/details/postgresql/flexible-server/>
- Railway plans: <https://docs.railway.com/pricing/plans> (xác minh 2026-09-11)
- Render — free Postgres hết hạn sau 30 ngày: <https://render.com/changelog/free-postgresql-instances-now-expire-after-30-days-previously-90> (xác minh 2026-09-11)
- Data center Việt Nam: <https://www.trade.gov/market-intelligence/vietnam-data-centers>
