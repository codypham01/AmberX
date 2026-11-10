# 01 — Mô hình người dùng và tenancy

## 1. Hai trục khác nhau, hay bị gộp làm một

| Trục | Câu hỏi | Trong AmberX |
|---|---|---|
| **Single-user / multi-user** | Trong **một tổ chức**, bao nhiêu người đăng nhập và có vai trò khác nhau? | `user.role`, role matrix ở [07 §3](../../02-BA-Specification/07-security-compliance-and-data-governance-spec.md) |
| **Single-tenant / multi-tenant** | Bao nhiêu **tổ chức (khách hàng)** dùng chung một hạ tầng dữ liệu? | `organization_id` |

Một "tenant" trong AmberX = một `organization`. Hai trục độc lập, nên có bốn tình huống:

|  | **Single-tenant** (một tổ chức / hạ tầng) | **Multi-tenant** (nhiều tổ chức chung hạ tầng) |
|---|---|---|
| **Single-user** | **Ô A — P0 hiện tại.** Một người, một tổ chức, một DB | **Ô C — nhiều headhunter tự do.** Mỗi người là một tenant riêng với đúng một tài khoản (persona P2) |
| **Multi-user** | **Ô B — enterprise riêng.** Một công ty, cả team TA, hạ tầng dành riêng (có thể đặt tại Việt Nam, trong cloud của chính khách) | **Ô D — SaaS đầy đủ.** Nhiều công ty, mỗi công ty nhiều người dùng |

**Yêu cầu của "DB chung nhất":** cùng một schema, cùng một codebase, chạy được cả bốn ô. Chỉ khác nhau ở *chỗ đặt dữ liệu*, không khác ở *hình dạng dữ liệu*.

## 2. Ba cách đặt dữ liệu tenant

| Mô hình | Cách làm | Ưu | Nhược |
|---|---|---|---|
| **Pool** (shared schema) | Mọi tenant chung bảng; mỗi dòng có `organization_id`; Row-Level Security chặn đọc chéo | Rẻ nhất, migrate schema một lần, một connection pool, một backup | Lỗi RLS = rò dữ liệu; "noisy neighbor"; khó cam kết vị trí dữ liệu riêng cho từng khách |
| **Bridge** (schema-per-tenant) | Mỗi tenant một Postgres schema trong cùng DB | Tách vừa phải | Migrate phải chạy N lần; không rẻ hơn silo mà thêm rủi ro. **Không khuyến nghị** — cả Neon lẫn phần lớn tài liệu SaaS 2026 đều khuyên tránh |
| **Silo** (database-per-tenant) | Mỗi tenant một DB riêng (Neon project, RDS instance, hoặc `CREATE DATABASE` riêng trên cùng server) | Cách ly mạnh nhất; PITR riêng; đặt được ở region khách yêu cầu; xoá cả tenant = xoá một DB | Migrate phải chạy trên mọi DB; chi phí tỷ lệ theo số tenant (trừ khi có scale-to-zero) |

**Hybrid là đích thực tế:** pool cho khách nhỏ (Ô C, phần lớn Ô D), silo cho khách lớn hoặc có yêu cầu pháp lý (Ô B). Hybrid chỉ khả thi khi **schema giống hệt nhau** ở cả hai nơi — đó là lý do `organization_id` tồn tại ngay cả trong DB silo chỉ có một tenant.

### 2.1 Chi phí silo theo nhà cung cấp — yếu tố quyết định

| Nhà cung cấp | Chi phí thêm một tenant silo khi tenant đó ít hoạt động | Nguồn |
|---|---|---|
| Neon | Gần như 0 — scale-to-zero; 100 project free, không giới hạn trên gói trả phí; tạo project qua API trong mili-giây | Xác minh 2026-09-11 ([neon.com/docs/guides/multitenancy](https://neon.com/docs/guides/multitenancy)) |
| Turso | Gần như 0 — database-per-tenant là mô hình gốc | Xác minh 2026-09-11 |
| Nile | 0 — "virtual tenant database" không giới hạn cả ở free | Xác minh 2026-09-11 |
| Supabase | ~$10/tháng trở lên (mỗi project cần compute riêng) | Xác minh 2026-09-11 |
| PlanetScale Postgres | Từ $5/tháng (PS-5 single node) | Xác minh 2026-09-11 |
| AWS RDS / Azure | ~$12–15/tháng trở lên cho instance nhỏ nhất (tham khảo) — hoặc `CREATE DATABASE` riêng trong một instance chung | Tham khảo |
| Tự host | Thêm một `CREATE DATABASE` trên server sẵn có — gần như 0, nhưng công vận hành tăng | — |

Đây là lý do Neon dẫn đầu cả hai giai đoạn: nó làm cho **silo rẻ như pool**, nên bạn không phải chọn trước.

## 3. Thiết kế để chạy được cả bốn ô

Những quy tắc này áp dụng từ P0, dù P0 chỉ có một người dùng và một tổ chức. Chúng rẻ khi làm từ đầu và đắt khi làm sau.

| # | Quy tắc | Vì sao |
|---|---|---|
| T-1 | **Mọi bảng thuộc tenant đều có cột `organization_id NOT NULL`** — kể cả bảng con như `criterion`, `match_score`, `score_breakdown_item`, `pipeline_event` | RLS cần cột này trên từng bảng; nếu phải join ngược lên `requisition` để biết tenant thì policy chậm và dễ sai. Spec hiện chỉ đặt `organization_id` ở một số bảng gốc — đây là **đề xuất bổ sung** cho [02-data-model-spec](../../02-BA-Specification/02-data-model-spec.md), chưa áp dụng |
| T-2 | **Khoá chính và khoá ngoại có `organization_id`**: `PRIMARY KEY (organization_id, id)`, `FOREIGN KEY (organization_id, requisition_id) REFERENCES requisition (organization_id, requisition_id)` | DB tự chặn việc một dòng của tổ chức A trỏ vào dữ liệu của tổ chức B |
| T-3 | **Bật RLS ngay ở P0**, dù chỉ có một tổ chức | Ở P0 policy luôn đúng; nhưng code đã đi qua đúng đường mà multi-tenant cần — không có "bật RLS sau" |
| T-4 | **Mỗi transaction set tenant context**: `SELECT set_config('app.current_org_id', $1, true)` | `true` = chỉ trong transaction, an toàn với connection pooler |
| T-5 | **Background job cũng set tenant context** | Job batch là chỗ hay quên nhất — và là chỗ xử lý nhiều dữ liệu nhất |
| T-6 | **ID là UUID, không phải số tự tăng toàn cục**; mã hiển thị như `CAND-000123` là cột riêng, duy nhất trong phạm vi tổ chức | Gộp/tách tenant không bị đụng ID; không lộ số lượng khách qua dãy số |
| T-7 | **Không có bảng "toàn cục" chứa dữ liệu khách hàng.** Bảng dùng chung chỉ chứa dữ liệu hệ thống (danh mục enum, phiên bản engine) | Bảng toàn cục là thứ không tách được khi chuyển một tenant sang silo |
| T-8 | **Retention đọc từ `organization.retention_days_candidate`**, không hard-code | Mỗi tenant có thể có retention khác nhau (xem [04 §9](04-postgres-implementation-guide.md#9-retention-và-xoá-dữ-liệu)) |
| T-9 | **Cache key, file path trong object storage, tên queue đều có tiền tố tổ chức** | Cách ly không chỉ nằm trong DB: `org/{organization_id}/cv/{raw_candidate_id}` |

SQL cụ thể cho từng quy tắc: [04-postgres-implementation-guide.md](04-postgres-implementation-guide.md).

## 4. Mỗi ô chạy thế nào với cùng thiết kế đó

| Ô | Đặt dữ liệu | Tenant context | Phân quyền trong tổ chức | Việc phải làm thêm so với P0 |
|---|---|---|---|---|
| **A — P0** | Một DB (một Neon project) | Luôn là một `organization_id` cố định | Một tài khoản `admin` | — |
| **B — enterprise riêng** | Một DB riêng cho khách, đặt ở cloud/region khách yêu cầu | Một `organization_id` | Role matrix đầy đủ ([07 §3](../../02-BA-Specification/07-security-compliance-and-data-governance-spec.md)) | Build RBAC enforcement (P1.5); pipeline deploy cho nhiều DB |
| **C — nhiều headhunter** | Pool: chung một DB, RLS cách ly | Theo tài khoản đăng nhập | Một tài khoản mỗi tenant | Luồng đăng ký tạo `organization` mới; billing |
| **D — SaaS đầy đủ** | Hybrid: pool cho khách nhỏ, silo cho khách lớn | Theo tài khoản đăng nhập | Role matrix đầy đủ | Cả hai việc trên + định tuyến "tenant này ở DB nào" |

### 4.1 Định tuyến tenant (khi đã có hybrid)

Khi tenant có thể ở nhiều DB, app cần một bảng tra "tổ chức X ở đâu":

```text
control-plane DB (nhỏ, chung)          tenant DBs
┌──────────────────────────────┐       ┌───────────────────────┐
│ tenant_directory             │       │ pool-sg-01            │
│  organization_id             │──────►│  (nhiều org nhỏ, RLS) │
│  placement: pool | silo      │       └───────────────────────┘
│  database_ref (tên secret)   │       ┌───────────────────────┐
│  data_region                 │──────►│ silo-acme (1 org)     │
│  schema_version              │       └───────────────────────┘
└──────────────────────────────┘
```

- `database_ref` trỏ tới **tên** secret chứa connection string, không lưu connection string trong bảng.
- `schema_version` để migration runner biết DB nào đã chạy tới đâu.
- Ở P0 và Ô B không cần bảng này — chỉ có một DB. Chỉ thêm khi thực sự có tenant thứ hai ở chỗ khác.

## 5. Di chuyển một tenant

| Hướng | Khi nào | Cách làm |
|---|---|---|
| Pool → silo | Khách lớn lên, cần cách ly, hoặc cần đổi region | Logical replication có **row filter** (Postgres 15+): `CREATE PUBLICATION org_acme FOR TABLE app.requisition WHERE (organization_id = '…'), …` → subscriber là DB mới → chuyển `tenant_directory` → xoá dữ liệu cũ trong pool. Downtime gần 0 |
| Pool → silo (đơn giản) | Tenant nhỏ, chấp nhận vài phút tạm dừng | `COPY (SELECT * FROM app.<bảng> WHERE organization_id = $1) TO STDOUT` từng bảng theo thứ tự FK, rồi `COPY … FROM STDIN` vào DB mới |
| Silo → pool | Khách thu nhỏ, muốn tiết kiệm | Ngược lại: export toàn bộ DB silo (chỉ một org) → import vào pool. UUID đảm bảo không đụng ID |
| Đổi nhà cung cấp | Neon → RDS, tự host → Neon, … | `pg_dump` / `pg_restore`, hoặc logical replication — xem [50](50-migration-and-exit-paths.md) |

Không cách nào ở trên cần sửa schema — đó là toàn bộ giá trị của quy tắc T-1 → T-9.

**Hai thứ không đi theo tự động, phải chuyển riêng:**
1. **File trong object storage** (`org/{organization_id}/…`) — copy bằng `rclone` sang bucket mới.
2. **Khoá mã hoá C1** — nếu mỗi tenant có khoá riêng trong KMS, phải cấp quyền khoá cho môi trường mới trước khi chuyển dữ liệu (xem [41](41-queue-cache-and-secrets.md)).

## 6. Nguyên tắc chung khi phát triển

> **Thiết kế theo hình dạng đích, cấp phát theo thực tế hiện tại.**

| Làm ngay (rẻ bây giờ, đau khi sửa sau) | Hoãn (thêm lúc nào cũng được) |
|---|---|
| `organization_id` trên mọi bảng, FK có tenant, UUID | Bảng `tenant_directory`, định tuyến nhiều DB |
| RLS bật sẵn, tenant context mỗi transaction | RBAC enforcement theo role (P1.5) |
| Identity store schema riêng, role DB riêng, mã hoá phía app | Tách identity store sang instance/region khác |
| Audit append-only bằng quyền DB | Xuất audit sang kho lưu trữ dài hạn |
| `created_at NOT NULL` trên bảng lớn; retention đọc từ cấu hình tổ chức | Partition bảng |
| Đường dẫn object storage có tiền tố tổ chức | Bucket riêng theo tenant/region |
| `pgvector` trong cùng DB | Vector DB riêng |

## 7. Nguồn

- Neon — multi-tenancy guide: <https://neon.com/docs/guides/multitenancy> (xác minh 2026-09-11)
- AWS Database Blog — Multi-tenant data isolation with PostgreSQL RLS: <https://aws.amazon.com/blogs/database/multi-tenant-data-isolation-with-postgresql-row-level-security>
- ClickHouse — How to architect multi-tenant SaaS on Postgres: <https://clickhouse.com/resources/engineering/multi-tenant-saas-postgres-architecture>
- PostgreSQL docs — Row Security Policies: <https://www.postgresql.org/docs/current/ddl-rowsecurity.html>
- PostgreSQL docs — `CREATE PUBLICATION` (row filter từ PG15): <https://www.postgresql.org/docs/current/sql-createpublication.html>
