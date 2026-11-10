# 12 — AWS RDS for PostgreSQL và Aurora PostgreSQL

| | P0 single-user | Production multi-tenant | **Điểm chung** | Band |
|---|---:|---:|---:|---|
| Aurora Serverless v2 ([03](03-scorecard.md)) | 74.0 | 83.3 | **74.0** | good |
| RDS for PostgreSQL | 71.0 | 83.0 | **71.0** | good |

**Vai trò trong AmberX:** không phải lựa chọn cho P0. Là nơi đặt **silo cho khách enterprise** đang dùng AWS, hoặc cần khoá do chính họ quản lý (CMK), kiểm toán sâu, private networking. Điểm bảo mật-tuân thủ cao nhất bảng (K5 = 10).

## 1. RDS hay Aurora

| | RDS for PostgreSQL | Aurora PostgreSQL Serverless v2 |
|---|---|---|
| Mô hình | Instance cố định (vd `db.t4g.micro`) | Tự co giãn theo ACU, **scale-to-zero** từ 11/2024 |
| Hợp với | Tải ổn định, muốn giá dễ đoán | Tải lên xuống thất thường, nhiều lúc không dùng |
| Storage | EBS (gp3), tự chọn dung lượng | Tự tăng, nhân bản 6 bản trên 3 AZ |
| Rủi ro chi phí | Thấp — trả theo giờ instance | ACU có thể vọt khi tải đột biến; có phí I/O ở cấu hình Standard |
| Silo nhiều tenant | Mỗi tenant một instance (đắt) hoặc `CREATE DATABASE` trong một instance | Tương tự; scale-to-zero giúp tenant ít dùng rẻ hơn |

## 2. Giá

| Hạng mục | Giá | Trạng thái |
|---|---|---|
| **Free tier cho tài khoản mới (từ 15/7/2025)** | $100 credit ngay + tối đa $100 khi làm các bước onboarding = **$200, hết hạn sau 6 tháng**; RDS trừ vào quỹ này | Xác minh 2026-09-11 |
| Tài khoản mở trước 15/7/2025 | 750 giờ/tháng `db.t3.micro`/`db.t2.micro` + 20 GB trong 12 tháng | Xác minh 2026-09-11 |
| RDS `db.t4g.micro` PostgreSQL | ~$0.016/giờ ở us-east-1 (≈ $11.7/tháng); Singapore cao hơn | Tham khảo |
| Aurora Serverless v2 | ~$0.12/ACU-giờ (us-east-1); 0 ACU khi pause → chỉ trả storage | Tham khảo (giá); scale-to-zero xác minh |
| Storage, backup vượt mức, I/O, data transfer | Tính riêng, theo region | Tham khảo — dùng AWS Pricing Calculator, chọn **ap-southeast-1** |

Luôn tính bằng [AWS Pricing Calculator](https://calculator.aws/) với region Singapore trước khi báo giá cho khách.

## 3. Phù hợp với ô nào

| Ô | Phù hợp | Ghi chú |
|---|---|---|
| A — P0 | Kém | Không có free tier dài hạn cho tài khoản mới; dựng mạng tốn công |
| B — enterprise riêng | **Rất tốt** | Đặt trong AWS account của khách hoặc account riêng cho khách; CMK, PrivateLink |
| C — nhiều headhunter | Được | Pool + RLS; nhưng Neon rẻ hơn ở quy mô nhỏ |
| D — SaaS đầy đủ | Tốt cho phần pool lớn; đắt cho silo nhỏ | |

## 4. Ưu và nhược

| Ưu | Nhược |
|---|---|
| KMS với CMK, IAM database auth, VPC, CloudTrail | Không có free tier dài hạn cho tài khoản mới |
| Danh mục chứng chỉ tuân thủ rộng nhất | Phải dựng VPC, subnet, security group, parameter group |
| PITR tới 35 ngày, Multi-AZ, read replica | Không có branching |
| `pgvector` được hỗ trợ | Mã hoá at rest **phải bật lúc tạo** — không bật sau được trên instance có sẵn |
| Postgres chuẩn, thoát ra dễ | Không có region Việt Nam; gần nhất là Singapore |

## 5. Kết nối và tích hợp

### 5.1 Hạ tầng tối thiểu

```text
VPC (ap-southeast-1)
├── Private subnet × 2 (2 AZ)  ──► DB subnet group
│     └── RDS / Aurora  (không public)
├── Security group "db": inbound 5432 CHỈ từ security group "app"
├── KMS key (CMK) cho encryption at rest
└── Secrets Manager: mật khẩu từng role, xoay vòng tự động
```

- **Không bật public access.** App kết nối từ cùng VPC; nếu người vận hành cần vào, dùng bastion/SSM Session Manager.
- **Encryption at rest với CMK phải chọn khi tạo** — muốn bật sau phải snapshot → copy có mã hoá → restore thành instance mới.
- Parameter group: kiểm tra `rds.force_ssl = 1` (bắt buộc TLS); bật `pg_stat_statements` qua `shared_preload_libraries`.

### 5.2 Ví dụ Terraform (Aurora Serverless v2)

```hcl
resource "aws_kms_key" "db" {
  description         = "amberx-db-at-rest"
  enable_key_rotation = true
}

resource "aws_rds_cluster" "amberx" {
  cluster_identifier          = "amberx-prod"
  engine                      = "aurora-postgresql"
  engine_mode                 = "provisioned"
  engine_version              = "16.6"          # chọn bản hỗ trợ scale-to-zero — kiểm tra tài liệu AWS
  database_name               = "amberx"
  master_username             = "amberx_admin"
  manage_master_user_password = true            # mật khẩu do Secrets Manager quản lý
  storage_encrypted           = true
  kms_key_id                  = aws_kms_key.db.arn
  db_subnet_group_name        = aws_db_subnet_group.private.name
  vpc_security_group_ids      = [aws_security_group.db.id]
  backup_retention_period     = 7               # khớp chính sách erasure
  deletion_protection         = true

  serverlessv2_scaling_configuration {
    min_capacity = 0                            # scale-to-zero
    max_capacity = 4
  }
}

resource "aws_rds_cluster_instance" "amberx" {
  cluster_identifier = aws_rds_cluster.amberx.id
  instance_class     = "db.serverless"
  engine             = aws_rds_cluster.amberx.engine
  engine_version     = aws_rds_cluster.amberx.engine_version
}
```

Phiên bản engine và thuộc tính provider Terraform thay đổi theo thời gian — đây là khung tham chiếu, kiểm tra lại với tài liệu hiện hành.

### 5.3 Connection string và TLS

```text
postgresql://amberx_app:<mật-khẩu>@amberx-prod.cluster-<id>.ap-southeast-1.rds.amazonaws.com:5432/amberx?sslmode=verify-full&sslrootcert=/etc/ssl/rds/global-bundle.pem
```

- Tải CA bundle của RDS: <https://truststore.pki.rds.amazonaws.com/global/global-bundle.pem>
- `verify-full` kiểm tra cả hostname — chặn tấn công giả mạo server.
- Aurora có endpoint ghi (`cluster-…`) và endpoint đọc (`cluster-ro-…`); app ghi dùng endpoint ghi.

### 5.4 Pooling

| Cách | Khi nào |
|---|---|
| Pool trong app (`pg.Pool`, `psycopg_pool`) | Mặc định, đủ cho vài instance app |
| **RDS Proxy** | Nhiều instance app/serverless mở nhiều kết nối. Lưu ý: RDS Proxy có thể "pin" kết nối khi thấy thay đổi trạng thái session — kiểm tra hành vi với `set_config(…, true)` trong transaction trước khi dựa vào nó |
| PgBouncer tự chạy | Khi cần kiểm soát hoàn toàn chế độ pool |

### 5.5 Xác thực

- Mặc định: mật khẩu từng role trong Secrets Manager, xoay vòng tự động.
- Tuỳ chọn: **IAM database authentication** — app lấy token ngắn hạn bằng IAM role của nó, không cần lưu mật khẩu. Hợp với khách enterprise yêu cầu không có mật khẩu dài hạn.

### 5.6 pgvector

```sql
CREATE EXTENSION IF NOT EXISTS vector;
SELECT extversion FROM pg_extension WHERE extname = 'vector';
```

Phiên bản pgvector đi theo phiên bản engine — chọn engine đủ mới để có pgvector ≥ 0.8.

## 6. Backup và khôi phục

| Có sẵn | Ghi chú |
|---|---|
| Automated backup + PITR, giữ 1–35 ngày | Chọn số ngày = chính sách erasure ([04 §5.3](04-postgres-implementation-guide.md#53-hạn-chế-cần-biết-backup-vẫn-giữ-dek-đã-wrap)) |
| Snapshot thủ công | **Không tự hết hạn** — nhớ xoá, nếu không sẽ giữ dữ liệu đã erasure mãi mãi |
| Copy snapshot sang region khác | Chỉ khi khách yêu cầu DR xuyên region — cân nhắc luật chuyển dữ liệu ([60](60-compliance-and-data-residency.md)) |
| AWS Backup | Quản lý tập trung chính sách giữ backup |

## 7. Lộ trình trong AmberX

| Tình huống | Cách dùng AWS |
|---|---|
| P0, P1 | Không dùng — Neon rẻ và nhanh hơn |
| Khách enterprise đầu tiên trên AWS | Silo: Aurora Serverless v2 (min 0 ACU) trong account riêng, cùng schema AmberX. Migration runner chạy trên DB này như mọi DB khác |
| Nhiều khách enterprise trên AWS | Một cluster, mỗi khách một `CREATE DATABASE` (silo trong instance chung) — rẻ hơn instance riêng, vẫn tách được khi cần |
| Toàn bộ SaaS chuyển sang AWS | Logical replication từ Neon → Aurora, cắt chuyển trong vài phút ([50](50-migration-and-exit-paths.md)) |

## 8. Checklist khi dựng silo cho khách

- [ ] Account/VPC riêng, subnet private, không public access
- [ ] CMK (của khách nếu hợp đồng yêu cầu), `storage_encrypted = true` ngay lúc tạo
- [ ] `rds.force_ssl = 1`, app dùng `sslmode=verify-full`
- [ ] Secrets Manager + xoay vòng, hoặc IAM auth
- [ ] `backup_retention_period` khớp chính sách erasure; quy trình xoá snapshot thủ công
- [ ] Chạy migration AmberX + test RLS/invariant
- [ ] Thêm DB vào `tenant_directory` ([01 §4.1](01-tenancy-and-user-models.md#41-định-tuyến-tenant-khi-đã-có-hybrid))
- [ ] CloudTrail + cảnh báo đăng nhập DB bất thường

## 9. Nguồn

- AWS — Free Tier thay đổi từ 7/2025: <https://aws.amazon.com/about-aws/whats-new/2025/07/aws-free-tier-credits-month-free-plan/> (xác minh 2026-09-11)
- AWS — Aurora Serverless v2 scale-to-zero: <https://aws.amazon.com/about-aws/whats-new/2024/11/amazon-aurora-serverless-v2-scaling-zero-capacity> (xác minh 2026-09-11)
- AWS Pricing Calculator: <https://calculator.aws/>
- AWS Database Blog — RLS cho multi-tenant: <https://aws.amazon.com/blogs/database/multi-tenant-data-isolation-with-postgresql-row-level-security>
