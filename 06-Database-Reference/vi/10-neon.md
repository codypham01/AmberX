# 10 — Neon

| | P0 single-user | Production multi-tenant | **Điểm chung** | Band |
|---|---:|---:|---:|---|
| Điểm ([03](03-scorecard.md)) | 88.0 | 84.8 | **84.8** | strong |

**Vai trò trong AmberX:** khuyến nghị cho P0, và có thể giữ nguyên tới multi-tenant SaaS. Postgres serverless, tách compute khỏi storage, scale-to-zero, branching dữ liệu như git.

## 1. Vì sao Neon đứng đầu

| Điểm mạnh | Nghĩa với AmberX |
|---|---|
| Scale-to-zero **tự thức dậy** khi có kết nối | Không bao giờ phải vào dashboard bấm khôi phục như Supabase free |
| 100 project free, tạo project qua API | Silo (DB riêng cho mỗi tenant) rẻ như pool — chưa cần chọn trước ([01 §2.1](01-tenancy-and-user-models.md#21-chi-phí-silo-theo-nhà-cung-cấp--yếu-tố-quyết-định)) |
| Branching | Mỗi nhánh code có DB riêng để test migration — nhưng xem cảnh báo `ENV-1` ở [§5.5](#55-branching-và-env-1) |
| Postgres chuẩn + `pgvector` | Toàn bộ [04](04-postgres-implementation-guide.md) chạy nguyên văn |
| Region Singapore | Gần Việt Nam, độ trễ thấp |

## 2. Giá (xác minh 2026-09-11)

| Hạng mục | Free | Launch | Scale |
|---|---|---|---|
| Phí cố định | $0 | Không phí tối thiểu (hoá đơn < $0.50 không thu) | Không phí tối thiểu |
| Storage | 0.5 GB / project | $0.35 / GB-tháng | $0.35 / GB-tháng |
| Compute | 100 CU-giờ / project / tháng | $0.106 / CU-giờ | $0.222 / CU-giờ |
| Autoscaling | Tới 2 CU (8 GB RAM) | Có | Có |
| Scale-to-zero | Sau 5 phút | Cấu hình được | Cấu hình được |
| Số project | 100 | — | — |
| Branch | 10 / project | Branch thêm $1.50 / branch-tháng | Như Launch |
| Lịch sử khôi phục (PITR) | **6 giờ** (tối đa 1 GB) | $0.20 / GB-tháng | $0.20 / GB-tháng |
| Egress | 5 GB | 500 GB, sau đó $0.10 / GB | Như Launch; mạng private $0.01 / GB |
| Neon Auth | Tới 60.000 MAU | | |

1 CU ≈ 4 GB RAM; compute nhỏ nhất 0.25 CU.

### 2.1 Ước tính chi phí cho AmberX (tự tính từ đơn giá trên)

| Kịch bản | Tính | ≈ /tháng |
|---|---|---:|
| P0 single-user, làm việc ~4 giờ/ngày ở 0.25 CU | 0.25 × 4 × 30 = 30 CU-giờ → nằm trong 100 CU-giờ free | **$0** |
| P0 trên Launch, DB 0.3 GB, dùng như trên | 30 × $0.106 + 0.3 × $0.35 | **~$3.3** |
| Chạy liên tục 24/7 ở 0.25 CU (tắt scale-to-zero) | 0.25 × 730 × $0.106 | **~$19.3** |
| Multi-tenant nhỏ: 2 GB, trung bình 0.5 CU × 10 giờ/ngày | 150 × $0.106 + 2 × $0.35 | **~$16.6** |

**Chú ý giới hạn free:** 100 CU-giờ ≈ 400 giờ chạy ở 0.25 CU. Đủ cho một người dùng làm việc trong ngày nhờ scale-to-zero, nhưng một batch job giữ kết nối mở suốt đêm có thể ăn hết quota. Batch nên đóng kết nối khi xong để compute được về 0.

## 3. Phù hợp với ô nào ([01 §1](01-tenancy-and-user-models.md#1-hai-trục-khác-nhau-hay-bị-gộp-làm-một))

| Ô | Phù hợp | Cách triển khai |
|---|---|---|
| A — P0 single-user | Rất tốt | Một project `amberx-prod` |
| B — enterprise riêng | Tốt, trừ khi khách cần CMK hoặc dữ liệu ở Việt Nam | Một project riêng cho khách |
| C — nhiều headhunter | Rất tốt | Pool trong một project, RLS |
| D — SaaS đầy đủ | Rất tốt | Pool + project-per-tenant cho khách lớn, qua API |

## 4. Ưu và nhược

| Ưu | Nhược |
|---|---|
| Free tier dùng thật được, không pause thủ công | Không có region Việt Nam; region Azure đã ngừng nhận project mới |
| Silo gần như miễn phí → hybrid tenancy dễ | Không có khoá do khách quản lý (CMK) — điểm trừ với enterprise |
| Branching cho migration/CI | PITR free chỉ 6 giờ → phải tự backup |
| Serverless driver cho môi trường edge/serverless | Cold start vài trăm ms sau khi scale về 0 |
| Postgres chuẩn, thoát ra bằng `pg_dump` | Storage $0.35/GB-tháng đắt hơn RDS khi dữ liệu lớn |
| Không phí tối thiểu ở gói trả phí | Thuộc Databricks từ 2025 — chính sách giá có thể đổi theo chủ mới |

## 5. Kết nối và tích hợp

### 5.1 Tạo project

Qua console hoặc CLI:

```bash
npm i -g neonctl
neonctl auth
neonctl projects create --name amberx-prod --region-id aws-ap-southeast-1
neonctl projects create --name amberx-dev  --region-id aws-ap-southeast-1
```

Hai project riêng — lý do ở [§5.5](#55-branching-và-env-1).

### 5.2 Connection string

Neon cho hai loại endpoint:

```text
# Qua pooler (PgBouncer, chế độ transaction) — dùng cho app
postgresql://amberx_app:<mật-khẩu>@ep-<tên>-<id>-pooler.ap-southeast-1.aws.neon.tech/amberx?sslmode=require&channel_binding=require

# Trực tiếp — dùng cho migration, job chạy lâu, LISTEN/NOTIFY
postgresql://amberx_migrator:<mật-khẩu>@ep-<tên>-<id>.ap-southeast-1.aws.neon.tech/amberx?sslmode=require&channel_binding=require
```

Khác nhau duy nhất ở hậu tố `-pooler` trong hostname. Lấy chuỗi chính xác từ nút **Connect** trên dashboard hoặc `neonctl connection-string`.

Map vào năm biến môi trường ở [04 §12.1](04-postgres-implementation-guide.md#121-biến-môi-trường): `DATABASE_URL`, `AI_WORKER_DATABASE_URL`, `IDENTITY_DATABASE_URL` dùng endpoint pooler; `RETENTION_DATABASE_URL`, `MIGRATION_DATABASE_URL` dùng endpoint trực tiếp.

### 5.3 Role

Role mặc định `neondb_owner` dùng để chạy script tạo role ở [04 §2.2](04-postgres-implementation-guide.md#22-role--mỗi-đường-truy-cập-một-role). Role tạo bằng SQL cần mật khẩu đủ mạnh — sinh ngẫu nhiên, lưu vào secret manager. Không dùng `neondb_owner` trong app.

### 5.4 Driver và ORM

| Môi trường | Driver | Ghi chú |
|---|---|---|
| Server Node chạy lâu (container, VM) | `pg` hoặc `postgres` (postgres.js) | Dùng helper `withTenant` ở [04 §12.3](04-postgres-implementation-guide.md#123-helper-tenant--typescript-pg) |
| Serverless/edge (Vercel, Cloudflare Workers) | `@neondatabase/serverless` | Chế độ HTTP: mỗi câu là một transaction riêng → **phải** gom `set_config` và truy vấn vào cùng `sql.transaction([...])`, nếu không tenant context mất giữa hai câu. Hoặc dùng chế độ WebSocket `Pool` |
| Python | `psycopg` 3 + `psycopg_pool` | Helper `tenant_tx` ở [04 §12.4](04-postgres-implementation-guide.md#124-helper-tenant--python-psycopg-3) |
| ORM (tuỳ chọn, chỉ cho truy vấn) | Drizzle, Prisma, SQLAlchemy 2 | Schema/policy vẫn bằng file SQL ([04 §11](04-postgres-implementation-guide.md#11-migration)) |

### 5.5 Branching và `ENV-1`

**Cảnh báo quan trọng:** một branch của Neon là **bản sao dữ liệu** của branch cha. Tạo branch từ production = sao chép dữ liệu ứng viên thật sang môi trường dev — vi phạm `ENV-1` và `OP-1` ("real candidate data never leaves production").

Bố trí đúng:

```text
amberx-prod (project)                 amberx-dev (project)
└── main  ← dữ liệu thật              └── main  ← chỉ dữ liệu giả (seed script)
    (không bao giờ tạo branch             ├── pr-123   ← branch cho mỗi PR
     cho mục đích dev)                    └── pr-124
```

- Branch cho CI/PR tạo từ `amberx-dev/main`, chứa dữ liệu synthetic.
- Chỉ tạo branch trong `amberx-prod` cho mục đích vận hành có kiểm soát (ví dụ khôi phục sau sự cố), và xoá ngay sau đó.
- Neon có tuỳ chọn branch chỉ lấy schema (không lấy dữ liệu) — kiểm tra trạng thái tính năng trước khi dựa vào; ngay cả khi có, tách hai project vẫn là ranh giới rõ ràng nhất.

Tự động hoá trong GitHub Actions:

```bash
neonctl branches create --project-id "$NEON_DEV_PROJECT_ID" --name "pr-$PR_NUMBER" --parent main
neonctl connection-string "pr-$PR_NUMBER" --project-id "$NEON_DEV_PROJECT_ID"
# … chạy migration + test RLS/invariant trên branch …
neonctl branches delete "pr-$PR_NUMBER" --project-id "$NEON_DEV_PROJECT_ID"
```

Neon cũng có sẵn GitHub Action `neondatabase/create-branch-action` / `neondatabase/delete-branch-action` làm đúng việc này.

### 5.6 pgvector

```sql
CREATE EXTENSION IF NOT EXISTS vector;
SELECT extversion FROM pg_extension WHERE extname = 'vector';   -- cần ≥ 0.8 cho iterative scan
```

### 5.7 Tạo tenant silo qua API (khi đã multi-tenant)

```ts
import { createApiClient } from "@neondatabase/api-client";

const neon = createApiClient({ apiKey: process.env.NEON_API_KEY! });

const { data } = await neon.createProject({
  project: { name: `amberx-tenant-${orgSlug}`, region_id: "aws-ap-southeast-1" },
});
// → chạy migration lên project mới → lưu tên secret chứa connection string vào tenant_directory
```

Tên hàm và tham số theo SDK hiện hành — kiểm tra lại tài liệu Neon API trước khi dùng.

## 6. Backup và khôi phục

| Lớp | Neon cung cấp | AmberX cần làm thêm |
|---|---|---|
| PITR | Free: 6 giờ. Gói trả phí: cửa sổ dài hơn, tính $0.20/GB-tháng | Chọn cửa sổ khớp chính sách erasure ([04 §5.3](04-postgres-implementation-guide.md#53-hạn-chế-cần-biết-backup-vẫn-giữ-dek-đã-wrap)) |
| Snapshot tay | Free: 1 | Chụp trước mỗi migration lớn |
| Logical backup độc lập | Không | `pg_dump` hằng ngày, mã hoá, sang R2 ở tài khoản khác |

Ví dụ job backup chạy hằng đêm (GitHub Actions):

```yaml
name: nightly-db-backup
on:
  schedule: [{ cron: "0 19 * * *" }]   # 02:00 giờ Việt Nam (UTC+7)
  workflow_dispatch: {}
jobs:
  backup:
    runs-on: ubuntu-latest
    steps:
      - name: Cài PostgreSQL 17 client
        run: |
          sudo apt-get update
          sudo apt-get install -y postgresql-common age
          sudo /usr/share/postgresql-common/pgdg/apt.postgresql.org.sh -y
          sudo apt-get install -y postgresql-client-17
      - name: Dump và mã hoá
        env:
          DATABASE_URL: ${{ secrets.BACKUP_DATABASE_URL }}
          AGE_RECIPIENT: ${{ secrets.BACKUP_AGE_RECIPIENT }}
        run: |
          pg_dump "$DATABASE_URL" --format=custom --no-owner --file=amberx.dump
          age -r "$AGE_RECIPIENT" -o "amberx-$(date +%F).dump.age" amberx.dump
          rm amberx.dump
      - name: Đẩy lên R2
        env:
          AWS_ACCESS_KEY_ID: ${{ secrets.R2_BACKUP_ACCESS_KEY_ID }}
          AWS_SECRET_ACCESS_KEY: ${{ secrets.R2_BACKUP_SECRET_ACCESS_KEY }}
          AWS_DEFAULT_REGION: auto
        run: aws s3 cp amberx-*.dump.age s3://amberx-backups/db/ --endpoint-url "${{ secrets.R2_ENDPOINT }}"
```

- Khoá giải mã `age` (private key) **không** để trong GitHub — giữ offline hoặc trong secret manager chỉ người vận hành truy cập được.
- Nếu coi runner của GitHub là nằm ngoài phạm vi production (nó thấy bản dump chưa mã hoá trong vài giây), chạy cùng script này bằng cron trên hạ tầng production thay vì GitHub Actions.
- Bật lifecycle rule trên bucket backup để tự xoá sau N ngày — N khớp chính sách erasure.

## 7. Lộ trình theo giai đoạn

| Giai đoạn | Việc trên Neon | Chi phí dự kiến |
|---|---|---|
| **P0** | Free: `amberx-prod` + `amberx-dev`; backup đêm sang R2 | $0 |
| **P1** (analytics, dữ liệu tích luỹ) | Lên Launch khi cần PITR dài hơn hoặc vượt 0.5 GB | vài USD/tháng |
| **P1.5** (multi-user) | Không đổi hạ tầng; thêm policy RESTRICTIVE ([04 §7.3](04-postgres-implementation-guide.md#73-phân-quyền-trong-tổ-chức-p15--chưa-cần-ở-p0)) | Như P1 |
| **Multi-tenant** | Pool trong `amberx-prod`; khách lớn → project riêng qua API; thêm `tenant_directory` | Theo dùng thật |
| **Khách cần CMK / dữ liệu ở Việt Nam** | Không đặt khách đó trên Neon — silo trên RDS/Azure/cloud VN, cùng schema ([50](50-migration-and-exit-paths.md)) | Theo nhà cung cấp kia |

## 8. Rủi ro và cách giảm

| Rủi ro | Giảm thiểu |
|---|---|
| Neon đổi chính sách giá/free tier (đã đổi nhiều lần; nay thuộc Databricks) | Postgres chuẩn + `pg_dump` hằng ngày = đường thoát luôn sẵn sàng |
| Hết 100 CU-giờ free giữa tháng | Batch đóng kết nối khi xong; bật cảnh báo usage; lên Launch (không phí tối thiểu) |
| Mất dữ liệu do thao tác sai, quá 6 giờ mới phát hiện | Backup đêm độc lập + snapshot trước migration |
| Dữ liệu thật lọt vào dev qua branch | Hai project tách biệt ([§5.5](#55-branching-và-env-1)) |
| Khách enterprise yêu cầu CMK | Đặt silo của khách đó ở nhà cung cấp có CMK |

## 9. Checklist khởi tạo

- [ ] Tạo `amberx-prod` và `amberx-dev` ở `aws-ap-southeast-1`
- [ ] Chạy script role/schema ở [04 §2](04-postgres-implementation-guide.md#2-schema-và-role), mật khẩu lưu vào secret manager
- [ ] `CREATE EXTENSION vector`, kiểm tra phiên bản ≥ 0.8
- [ ] Năm biến môi trường: ba qua pooler, hai trực tiếp
- [ ] Seed dữ liệu synthetic cho `amberx-dev`
- [ ] CI tạo branch từ `amberx-dev` cho mỗi PR, chạy test RLS + invariant, xoá branch
- [ ] Job backup đêm sang R2 (tài khoản khác) + lifecycle xoá sau N ngày
- [ ] Bật cảnh báo usage (CU-giờ, storage)
- [ ] Diễn tập restore bản dump đầu tiên vào một DB tạm

## 10. Nguồn

- Neon pricing: <https://neon.com/pricing> (xác minh 2026-09-11)
- Neon regions: <https://neon.com/docs/introduction/regions> (xác minh 2026-09-11)
- Neon multi-tenancy: <https://neon.com/docs/guides/multitenancy> (xác minh 2026-09-11)
