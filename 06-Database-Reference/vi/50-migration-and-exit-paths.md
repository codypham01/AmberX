# 50 — Chuyển đổi và đường thoát

**Nguyên tắc:** chọn nhà cung cấp nào cũng được, miễn là **luôn có sẵn đường ra**. Với AmberX, đường ra là: Postgres chuẩn + schema không phụ thuộc nhà cung cấp + `pg_dump` hằng ngày + diễn tập khôi phục sang chỗ khác.

Chỉ trong khoảng hai năm gần đây, các nhà cung cấp đã đổi chính sách liên tục (Oracle cắt đôi free tier, Render rút ngắn DB free từ 90 xuống 30 ngày, MinIO bỏ bản cộng đồng, AWS bỏ 12 tháng RDS miễn phí cho tài khoản mới, Neon đổi chủ). Kế hoạch không có đường thoát là kế hoạch đặt cược vào việc điều đó sẽ không xảy ra với bạn.

## 1. Cái gì mang đi được, cái gì không

| Thành phần | Mang đi được? | Ghi chú |
|---|---|---|
| Bảng, dữ liệu, index, constraint, trigger, RLS policy | **Có** — nằm trong `pg_dump` | Là lý do toàn bộ logic quan trọng được đặt trong DB ([04](04-postgres-implementation-guide.md)) |
| Role và mật khẩu | Không | Tạo lại ở đích bằng script [04 §2.2](04-postgres-implementation-guide.md#22-role--mỗi-đường-truy-cập-một-role) |
| GRANT | Có, nhưng nên tái áp dụng từ migration | Dump với `--no-acl` rồi chạy `grants.sql` — tránh mang theo role đặc thù nhà cung cấp |
| Extension | Phải cài lại ở đích | Kiểm tra phiên bản `pgvector` tương thích; index HNSW được dựng lại khi restore |
| File trong object storage | Có (S3-compatible) | `rclone` — [§4](#4-chuyển-object-storage) |
| Khoá mã hoá (KEK trong KMS) | Không trực tiếp | Wrap lại DEK bằng KEK mới — [§5](#5-chuyển-kms) |
| Branching (Neon), Auth/Storage/Data API (Supabase) | Không | Chỉ dùng cho quy trình dev, hoặc bọc sau lớp adapter |

## 2. Rủi ro lock-in theo nhà cung cấp

| Nhà cung cấp | Mức | Chỗ dễ bị trói |
|---|---|---|
| Neon | Thấp | Workflow branching; serverless driver HTTP (đổi driver là xong) |
| Supabase | Trung bình | Schema `auth`, `storage`; extension nằm trong schema `extensions`; client dùng Data API |
| RDS / Aurora / Azure / Google | Thấp | IAM auth, role `rds_*`/`azure_*` trong dump nếu không dùng `--no-acl` |
| PlanetScale Postgres, Railway, Render | Thấp | Postgres chuẩn |
| Tự host | Không | — |
| Nile | Trung bình–cao | Schema tenant-aware theo quy ước Nile |
| Turso, D1, TiDB, MongoDB | Cao | Dialect/API khác — rời đi là viết lại |

## 3. Chuyển DB giữa hai nhà cung cấp Postgres

### 3.1 Cách đơn giản: dump / restore (tạm dừng vài phút)

Hợp với DB nhỏ — ở quy mô single-user (vài trăm MB) mất vài phút.

```bash
# 1. Bật chế độ bảo trì ở app (dừng ghi)
# 2. Dump từ nguồn
pg_dump "$SOURCE_URL" --format=custom --no-owner --no-acl --file=amberx.dump

# 3. Chuẩn bị đích: role, schema owner, extension (bằng tài khoản admin của nhà cung cấp đích)
psql "$TARGET_ADMIN_URL" -f 00-roles-and-extensions.sql

# 4. Restore dưới quyền amberx_migrator để object có đúng owner
pg_restore --dbname="$TARGET_ADMIN_URL" --role=amberx_migrator --no-owner --no-acl --jobs=4 amberx.dump

# 5. Tái áp dụng quyền từ migration
psql "$TARGET_ADMIN_URL" -f grants.sql

# 6. Kiểm tra: đếm dòng từng bảng hai phía, chạy test RLS + invariant (04 §7.5)
# 7. Đổi 5 biến môi trường sang đích, tắt chế độ bảo trì
```

### 3.2 Cách gần như không dừng: logical replication

```sql
-- Ở nguồn (Neon: bật logical replication trong cài đặt project trước)
CREATE PUBLICATION amberx_all FOR ALL TABLES;

-- Ở đích: dựng schema trước bằng pg_dump --schema-only, rồi
CREATE SUBSCRIPTION amberx_move
  CONNECTION 'host=<nguồn> dbname=amberx user=<replicator> password=<…> sslmode=require'
  PUBLICATION amberx_all;
```

Rồi: chờ đồng bộ xong → dừng ghi vài giây → xác nhận độ trễ = 0 → đổi biến môi trường → `DROP SUBSCRIPTION`.

| Lưu ý | Chi tiết |
|---|---|
| DDL không được replicate | Đóng băng migration trong lúc chuyển |
| Mọi bảng cần khoá chính | Đã đúng theo thiết kế ([04 §3](04-postgres-implementation-guide.md#3-bảng-thuộc-tenant)) |
| Sequence không được replicate | Không ảnh hưởng — AmberX dùng UUID (quy tắc T-6) |
| RLS ở đích | Tiến trình apply chạy dưới quyền chủ subscription — dùng role của nhà cung cấp có quyền bỏ qua RLS cho việc này, hoặc tạm tắt `FORCE ROW LEVEL SECURITY` ở đích trong lúc đồng bộ. **Bật lại và chạy test RLS trước khi cắt chuyển** |
| Trigger ở đích | Trigger thường không chạy khi apply replication (mặc định) — đúng ý muốn, dữ liệu nguồn đã hợp lệ |

### 3.3 Bẫy theo nhà cung cấp

| Nguồn/đích | Bẫy |
|---|---|
| Từ Supabase | `vector` nằm ở schema `extensions` → tạo schema `extensions` ở đích trước, hoặc sửa kiểu cột; bỏ qua schema `auth`, `storage` nếu không dùng |
| Tới Azure | Thêm `vector` vào `azure.extensions` **trước** khi restore |
| Tới RDS / Aurora | Dump với `--no-acl` để không kéo theo role `rds_*`; đích phải bật encryption at rest ngay lúc tạo |
| Từ Neon | Bật logical replication trong cài đặt project nếu dùng §3.2 |

## 4. Chuyển object storage

```bash
# rclone với hai remote kiểu S3 đã cấu hình (vd r2 và s3)
rclone sync r2:amberx-files s3:amberx-files --checksum --progress
rclone check r2:amberx-files s3:amberx-files --one-way
```

File đã được mã hoá bằng DEK ở app ([40 §4](40-object-storage.md#4-mã-hoá-file-và-signed-url--một-mâu-thuẫn-cần-biết)) → chuyển chỉ là copy byte, không cần giải mã. Chuyển một tenant: `rclone sync r2:amberx-files/org/<organization_id> …`.

## 5. Chuyển KMS

Dữ liệu không cần mã hoá lại — chỉ **wrap lại DEK**:

```text
cho mỗi dòng identity.data_key còn sống (wrapped_dek IS NOT NULL):
  dek        = KMS_cũ.Decrypt(wrapped_dek, context)
  wrapped_mới = KMS_mới.Encrypt(dek, context)
  UPDATE identity.data_key SET wrapped_dek = wrapped_mới, kms_key_ref = <KEK mới>
  xoá dek khỏi bộ nhớ
```

Chạy như một job có ghi audit; giữ KEK cũ ở trạng thái vô hiệu hoá (không xoá ngay) cho tới khi backup cuối cùng dùng nó hết hạn.

## 6. Lộ trình dự kiến của AmberX

```text
P0            Neon Free (Singapore) + R2
  │           pg_dump đêm sang R2 tài khoản khác
  ▼
P1            Neon Launch (không đổi gì ngoài gói)
  │
  ├──► Khách enterprise trên AWS/Azure  → silo trên RDS/Aurora/Azure, cùng schema (§3.1)
  ├──► Khách cần dữ liệu tại Việt Nam   → silo tự host / cloud VN (13, 14 §6)
  └──► Toàn bộ SaaS cần chuyển          → logical replication (§3.2)
```

## 7. Diễn tập đường thoát — mỗi quý

1. Lấy bản `pg_dump` mới nhất.
2. Restore vào Postgres chạy bằng Docker trên máy local ([13 §4.1](13-self-hosted-postgres.md#41-dev-bằng-docker-compose)).
3. Chạy test RLS + invariant.
4. Ghi lại thời gian restore và mọi bước phải sửa tay.

Bước 4 là quan trọng nhất: mỗi lần phải sửa tay là một chỗ phụ thuộc vào nhà cung cấp chưa được ghi lại.

## 8. Nguồn

- PostgreSQL — `pg_dump`: <https://www.postgresql.org/docs/current/app-pgdump.html> · `pg_restore`: <https://www.postgresql.org/docs/current/app-pgrestore.html>
- PostgreSQL — Logical replication: <https://www.postgresql.org/docs/current/logical-replication.html>
- rclone — S3 providers (gồm Cloudflare R2): <https://rclone.org/s3/>
