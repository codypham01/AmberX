# 03 — Bảng điểm chi tiết

Phương pháp: [02-scoring-methodology.md](02-scoring-methodology.md). `raw_score` 0–10 cho từng tiêu chí; trọng số theo hồ sơ A (P0 single-user) và B (production multi-tenant). Giá dùng để chấm K7/K8 xác minh ngày **2026-09-11**.

## 1. Bảng raw score

| Lựa chọn | K1 Quan hệ | K2 Vector | K3 Pool | K4 Silo | K5 Bảo mật | K6 Vị trí | K7 Phí P0 | K8 Phí scale | K9 Vận hành | K10 DX | K11 Di động |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Neon** | 10 | 9 | 9 | 10 | 7 | 7 | 9 | 7 | 8 | 10 | 9 |
| **Supabase** | 10 | 9 | 10 | 4 | 8 | 7 | 6 | 8 | 8 | 9 | 7 |
| **PlanetScale Postgres** | 10 | 9 | 9 | 5 | 8 | 7 | 5 | 8 | 9 | 7 | 9 |
| **AWS Aurora Serverless v2** | 10 | 9 | 9 | 5 | 10 | 8 | 4 | 6 | 9 | 5 | 8 |
| **Postgres tự host** | 10 | 10 | 9 | 6 | 5 | 10 | 7 | 9 | 2 | 6 | 10 |
| **Azure PG Flexible** | 10 | 9 | 9 | 4 | 9 | 8 | 4 | 8 | 8 | 5 | 9 |
| **AWS RDS PostgreSQL** | 10 | 9 | 9 | 4 | 10 | 8 | 3 | 8 | 7 | 5 | 9 |
| **Railway** | 10 | 8 | 8 | 5 | 5 | 6 | 5 | 6 | 5 | 8 | 9 |
| **Nile** | 8 | 8 | 10 | 8 | 5 | 4 | 9 | 5 | 7 | 6 | 6 |
| **Render** | 10 | 8 | 8 | 4 | 6 | 6 | 2 | 7 | 6 | 7 | 9 |
| **Cloud Việt Nam (Postgres)** | 10 | 7 | 9 | 5 | 6 | 10 | 3 | 7 | 4 | 4 | 9 |
| **TiDB Cloud** | 7 | 7 | 3 | 6 | 7 | 7 | 8 | 6 | 8 | 6 | 5 |
| **MongoDB Atlas** | 3 | 8 | 4 | 6 | 8 | 7 | 7 | 6 | 8 | 7 | 4 |
| **Turso (libSQL)** | 6 | 7 | 3 | 9 | 5 | 5 | 9 | 8 | 7 | 7 | 4 |
| **SQLite nhúng** | 6 | 5 | 1 | 5 | 3 | 9 | 10 | 7 | 2 | 7 | 5 |
| **Cloudflare D1** | 5 | 4 | 2 | 8 | 5 | 4 | 9 | 8 | 7 | 4 | 3 |

## 2. Kết quả sau trọng số và mandatory rule

| # | Lựa chọn | Base A | Mandatory (A) | **Final A** | Base B | Mandatory (B) | **Final B** | **Chung** | Band |
|---|---|---:|---|---:|---:|---|---:|---:|---|
| 1 | Neon | 88.0 | — | **88.0** | 84.8 | — | **84.8** | **84.8** | strong |
| 2 | Supabase | 79.0 | — | **79.0** | 82.2 | — | **82.2** | **79.0** | good |
| 3 | PlanetScale Postgres | 77.0 | — | **77.0** | 82.8 | — | **82.8** | **77.0** | good |
| 4 | AWS Aurora Serverless v2 | 74.0 | — | **74.0** | 83.3 | — | **83.3** | **74.0** | good |
| 4 | Postgres tự host | 74.0 | — | **74.0** | 77.1 | — | **77.1** | **74.0** | good |
| 6 | Azure PG Flexible | 73.0 | — | **73.0** | 82.5 | — | **82.5** | **73.0** | good |
| 7 | AWS RDS PostgreSQL | 71.0 | — | **71.0** | 83.0 | — | **83.0** | **71.0** | good |
| 8 | Railway | 68.0 | — | **68.0** | 69.6 | — | **69.6** | **68.0** | moderate |
| 9 | Nile | 72.5 | — | **72.5** | 67.9 | — | **67.9** | **67.9** | moderate |
| 10 | Render | 63.0 | — | **63.0** | 71.8 | — | **71.8** | **63.0** | moderate |
| 11 | Cloud Việt Nam (Postgres) | 62.0 | — | **62.0** | 73.3 | — | **73.3** | **62.0** | moderate |
| 12 | TiDB Cloud | 68.0 | M4 cảnh báo | **68.0** | 62.9 | M4 −20% | **50.3** | **50.3** | low |
| 13 | MongoDB Atlas | 63.0 | **M1 trần 59** | **59.0** | 60.6 | M4 −20%, M1 trần 59 | **48.5** | **48.5** | low |
| 14 | Turso (libSQL) | 67.5 | M4 cảnh báo | **67.5** | 59.8 | M4 −20% | **47.8** | **47.8** | low |
| 15 | SQLite nhúng | 59.5 | M4 cảnh báo | **59.5** | 47.7 | M4 −20% | **38.2** | **38.2** | low |
| 16 | Cloudflare D1 | 58.0 | M2 −15% | **49.3** | 50.3 | M2 −15%, M4 −20% | **34.2** | **34.2** | low |

**Kiểm tra lại một dòng bằng tay (Neon, hồ sơ A):**
`10×15 + 9×10 + 9×5 + 10×5 + 7×10 + 7×5 + 9×20 + 7×5 + 8×10 + 10×10 + 9×5 = 880` → `880 / 10 = 88.0`.

## 3. Ba nhận xét quan trọng hơn con số

1. **Ranh giới thật là Postgres / không Postgres.** Mọi lựa chọn Postgres đều ≥ 62; mọi lựa chọn không phải Postgres đều < 51 ở điểm chung. Nguyên nhân chính không phải vector (Turso, TiDB, MongoDB đều có) mà là **thiếu RLS** (M4) cộng với **đi ra khó** (K11).
2. **Ở production, các nhà cung cấp Postgres gần như ngang nhau** (82–85, trừ tự host/Railway/Nile/Render/cloud VN). Chênh lệch nằm trong sai số phán đoán. Chọn theo yêu cầu cụ thể của khách: họ dùng AWS hay Azure, dữ liệu phải ở đâu, cần chứng chỉ gì.
3. **Neon thắng vì K4 và K7, không phải vì vượt trội mọi mặt.** Nó *yếu hơn* RDS/Aurora ở bảo mật-tuân thủ (7 vs 10). Nếu khách enterprise đầu tiên yêu cầu CMK và kiểm toán sâu, đặt silo của khách đó trên RDS/Azure — cùng schema, không có gì phải viết lại.

## 4. Lý do chấm từng lựa chọn

Chỉ ghi các điểm lệch khỏi mức "đương nhiên" (Postgres chuẩn = 10 ở K1, K11). Chi tiết đầy đủ trong file của từng nhà cung cấp.

### Neon — [10-neon.md](10-neon.md)
- **K4 = 10:** project-per-tenant là mô hình Neon chính thức khuyến nghị; scale-to-zero nên tenant ít dùng gần như miễn phí; 100 project ở free, tạo qua API.
- **K5 = 7:** mã hoá at rest, chứng chỉ SOC 2; nhưng không có khoá do khách quản lý (CMK) như RDS/Azure — điểm trừ khi bán cho enterprise.
- **K6 = 7:** có Singapore (`aws-ap-southeast-1`), không có Việt Nam; region Azure đã ngừng nhận project mới.
- **K7 = 9:** free 0.5 GB/project, 100 CU-giờ/project, scale-to-zero sau 5 phút rồi tự thức dậy — không bao giờ phải bấm khôi phục tay. Trừ 1 vì lịch sử khôi phục chỉ 6 giờ.
- **K8 = 7:** không phí tối thiểu, compute $0.106/CU-giờ (Launch); nhưng storage $0.35/GB-tháng đắt hơn RDS.
- **K10 = 10:** branching DB cho mỗi nhánh code/PR, serverless driver, Neon Auth đi kèm.

### Supabase — [11-supabase.md](11-supabase.md)
- **K3 = 10:** RLS là trung tâm của sản phẩm, tích hợp sẵn với Auth (`auth.uid()`, claim trong JWT).
- **K4 = 4:** mỗi project cần compute riêng (~$10/tháng trở lên); free chỉ 2 project.
- **K7 = 6:** free rộng rãi (500 MB DB + 1 GB storage + Auth) nhưng **pause sau 1 tuần không hoạt động** và free không có backup.
- **K8 = 8:** Pro $25 gồm 8 GB DB + 100 GB storage, có spend cap mặc định.
- **K11 = 7:** DB là Postgres chuẩn; nhưng nếu dựa vào Supabase Auth/Storage/Data API thì phần đó phải viết lại khi rời đi.

### PlanetScale Postgres — [14 §2](14-other-managed-postgres.md#2-planetscale-postgres)
- **K7 = 5:** không có free tier; rẻ nhất $5/tháng (PS-5, 1/16 vCPU, 512 MB RAM).
- **K9 = 9:** HA 3 node từ $15/tháng, danh tiếng vận hành tốt.
- **K2 = 9:** có `pgvector` và `pgvectorscale`.

### AWS Aurora Serverless v2 và RDS — [12-aws-rds-aurora.md](12-aws-rds-aurora.md)
- **K5 = 10:** KMS với CMK, IAM auth, VPC, CloudTrail, danh mục chứng chỉ đầy đủ nhất.
- **K7 = 3–4:** tài khoản AWS mới (sau 15/7/2025) không còn 750 giờ RDS miễn phí 12 tháng — chỉ có tối đa $200 credit trong 6 tháng. Aurora được 4 vì scale-to-zero (từ 11/2024).
- **K10 = 5:** không có branching; phải dựng VPC, security group, parameter group.
- **Aurora K8 = 6:** tính theo ACU dễ vượt dự kiến khi tải tăng đột ngột.

### Postgres tự host — [13-self-hosted-postgres.md](13-self-hosted-postgres.md)
- **K2 = 10, K11 = 10:** cài extension gì cũng được (`pgvector`, `pgvectorscale`, `pg_partman`); không phụ thuộc ai.
- **K6 = 10:** đặt được ở bất cứ đâu, kể cả máy chủ tại Việt Nam.
- **K9 = 2:** backup, PITR, HA, nâng cấp, vá bảo mật, giám sát đều là việc của bạn.
- **K7 = 7:** Oracle Always Free vẫn còn nhưng đã bị cắt đôi trong 2026 và có thể thu hồi instance idle; VPS trả phí vài USD/tháng.

### Azure PostgreSQL Flexible — [14 §3](14-other-managed-postgres.md#3-azure-database-for-postgresql-flexible-server)
- **K5 = 9:** CMK, xác thực Microsoft Entra ID — tiện nếu tổ chức đã dùng Microsoft 365/Entra.
- **K2 = 9:** có `pgvector`, và Azure còn có extension DiskANN riêng.

### Railway, Render — [14 §4–5](14-other-managed-postgres.md#4-railway)
- **Render K7 = 2:** Postgres free **tự hết hạn sau 30 ngày**, bị xoá sau 14 ngày gia hạn — không dùng được làm DB thật.
- **Railway K7 = 5:** trial $5 trong 30 ngày, sau đó Hobby $5/tháng.
- **Cả hai K5, K9 thấp hơn:** tiện deploy, nhưng tính năng bảo mật-tuân thủ và vận hành DB mỏng hơn các nhà cung cấp DB chuyên dụng.

### Nile — [14 §1](14-other-managed-postgres.md#1-nile)
- **K3 = 10:** Postgres được thiết kế riêng cho multi-tenant, cách ly tenant sẵn, kể cả cho vector.
- **K7 = 9:** free 1 GB, **không bao giờ pause**.
- **K1 = 8, K11 = 6:** bảng tenant có quy tắc riêng (tenant_id trong khoá chính), nên đi ra khỏi Nile cần chỉnh.
- **K5 = 5, K6 = 4, K9 = 7:** vendor trẻ; chưa xác minh được region Singapore và chứng chỉ.

### Cloud Việt Nam — [14 §6](14-other-managed-postgres.md#6-cloud-việt-nam-viettel-idc-vng-cloud-fpt-cloud)
- **K6 = 10:** dữ liệu nằm trong Việt Nam — lợi thế lớn nhất khi có yêu cầu pháp lý hoặc khách nhà nước/ngân hàng.
- **K9 = 4, K10 = 4:** dịch vụ DB managed kém trưởng thành và ít tài liệu hơn; **giá chưa xác minh** được qua nguồn công khai.

### TiDB, MongoDB, Turso, SQLite, D1 — [20-non-postgres-alternatives.md](20-non-postgres-alternatives.md)
- **Không có RLS** → bị phạt M4 ở production.
- **MongoDB K1 = 3:** không có khoá ngoại → M1 `hard_reject`.
- **D1 K2 = 4:** không có vector trong DB, phải ghép Cloudflare Vectorize → M2.
- **Turso K2 = 7:** có vector native (DiskANN), nhưng hệ sinh thái mỏng hơn `pgvector`.
- **SQLite nhúng K9 = 2:** mất dữ liệu khi redeploy nếu không mount ổ bền vững; backup tự lo.

## 5. Nếu thay đổi giả định

| Nếu… | Thì bảng xếp hạng đổi thế nào |
|---|---|
| Bỏ semantic search khỏi roadmap (K2 = 0 trọng số) | Không đổi thứ tự đầu bảng; Turso/D1 bớt thua thiệt nhưng vẫn thua vì M4 |
| Khách đầu tiên bắt buộc dữ liệu ở Việt Nam | K6 tăng mạnh → cloud Việt Nam và tự host (máy chủ tại VN) lên đầu cho khách đó. Neon vẫn giữ cho các khách khác (hybrid) |
| Công ty bắt buộc dùng Azure | Azure PG Flexible lên đầu ở production; P0 vẫn có thể dùng Neon rồi chuyển bằng `pg_dump` |
| Chỉ bao giờ single-user, không bao giờ multi-tenant | Bảng A là bảng duy nhất có ý nghĩa: Neon 88 > Supabase 79 > PlanetScale 77. Turso 67.5 và TiDB 68 lọt vào nhóm moderate |
