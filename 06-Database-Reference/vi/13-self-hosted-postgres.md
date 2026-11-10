# 13 — Postgres tự host

| | P0 single-user | Production multi-tenant | **Điểm chung** | Band |
|---|---:|---:|---:|---|
| Điểm ([03](03-scorecard.md)) | 74.0 | 77.1 | **74.0** | good |

**Vai trò trong AmberX:** hai trường hợp cụ thể — (1) khách yêu cầu **dữ liệu nằm tại Việt Nam** hoặc trong hạ tầng của chính họ (ô B), và (2) muốn chi phí hạ tầng gần 0 và chấp nhận tự vận hành. Kiểm soát tuyệt đối (K2, K6, K11 = 10), đổi lại toàn bộ việc vận hành là của bạn (K9 = 2).

## 1. Ba nơi có thể đặt

| Nơi | Chi phí | Hợp với | Rủi ro chính |
|---|---|---|---|
| **Oracle Cloud Always Free** | $0 | Thử nghiệm, P0 cá nhân | Đã bị cắt đôi năm 2026; có thể thu hồi instance idle; hay hết capacity khi tạo instance ARM |
| **VPS trả phí** (Singapore hoặc Việt Nam) | Vài USD – vài chục USD/tháng cho 2 vCPU / 4 GB (tham khảo) | P0–P1 nghiêm túc, khách cần dữ liệu tại VN | Một máy = một điểm lỗi, trừ khi dựng replica |
| **Hạ tầng của khách** (on-prem / cloud riêng của họ) | Khách trả | Ô B — enterprise, ngân hàng, cơ quan nhà nước | Bạn phụ thuộc quy trình vận hành của khách |

### 1.1 Oracle Always Free — tình trạng 2026

| Hạng mục | Trước | Hiện tại (theo tài liệu Oracle năm 2026) |
|---|---|---|
| Ampere A1 (ARM) | 4 OCPU / 24 GB RAM (3.000 OCPU-giờ + 18.000 GB-giờ/tháng) | **2 OCPU / 12 GB RAM** (1.500 OCPU-giờ + 9.000 GB-giờ/tháng) |
| AMD micro | 2 × (1/8 OCPU, 1 GB) | Không đổi |
| Block + boot storage | 200 GB | Không đổi |
| Instance vượt giới hạn mới | — | Bị tắt cho tới khi giảm cấu hình; cách thực thi chưa nhất quán |

Nguồn: TerminalBytes (2026) tổng hợp thay đổi tài liệu Oracle; **Oracle gần như không thông báo chính thức**. Kiểm tra trang Always Free của Oracle trước khi dựa vào.

**Bài học:** trước đây tài liệu này (và tư vấn ban đầu) mô tả Oracle Always Free là "miễn phí vĩnh viễn theo hợp đồng". Sai — đó là chính sách nhà cung cấp tự đổi được, và họ vừa đổi. Mọi free tier đều nên được coi là **có thể biến mất**, và kế hoạch phải có đường thoát (backup độc lập — [§5](#5-backup-và-pitr)).

2 OCPU / 12 GB vẫn đủ cho Postgres của AmberX ở quy mô single-user. Nhưng Oracle có thể **thu hồi instance bị coi là idle** (CPU/mạng/bộ nhớ thấp kéo dài) — một DB single-user phần lớn thời gian nhàn rỗi rất dễ rơi vào diện này.

## 2. Phù hợp với ô nào

| Ô | Phù hợp | Ghi chú |
|---|---|---|
| A — P0 | Tạm được | Rẻ, nhưng tốn công vận hành cho một người đang cần tập trung build sản phẩm |
| B — enterprise riêng | **Rất tốt** khi khách cần dữ liệu tại VN hoặc on-prem | Cùng schema, đặt trên máy của khách |
| C, D — SaaS | Được, nhưng công vận hành tăng theo số tenant | Chỉ khi có người vận hành chuyên trách |

## 3. Kiến trúc tối thiểu

```text
VM (Ubuntu LTS, ổ đĩa mã hoá LUKS)
├── PostgreSQL 17 (cài từ kho PGDG) + pgvector
├── pgBackRest ──► object storage (R2 / Garage) — WAL liên tục + full backup định kỳ
├── Firewall: 5432 chỉ mở cho IP/mạng private của app; SSH chỉ bằng key
└── Giám sát: dung lượng ổ đĩa, kết nối, replication lag, tuổi backup gần nhất
```

**Production: cài Postgres trực tiếp trên VM** (gói PGDG), không qua Docker — pgBackRest, nâng cấp major version và tinh chỉnh kernel đều đơn giản hơn. **Dev: Docker** (dưới đây) để giống production mà không phải cài gì.

## 4. Cài đặt

### 4.1 Dev bằng Docker Compose

```yaml
services:
  postgres:
    image: pgvector/pgvector:pg17
    restart: unless-stopped
    environment:
      POSTGRES_DB: amberx
      POSTGRES_USER: amberx_admin
      POSTGRES_PASSWORD_FILE: /run/secrets/pg_admin_password
    secrets: [pg_admin_password]
    command:
      - postgres
      - -c
      - password_encryption=scram-sha-256
      - -c
      - shared_preload_libraries=pg_stat_statements
      - -c
      - log_statement=ddl          # KHÔNG dùng 'all' — sẽ ghi giá trị PII vào log (PRO-5)
    volumes:
      - pgdata:/var/lib/postgresql/data
    ports:
      - "127.0.0.1:5432:5432"      # chỉ nghe trên máy local
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U amberx_admin -d amberx"]
      interval: 10s
      timeout: 5s
      retries: 5

secrets:
  pg_admin_password:
    file: ./secrets/pg_admin_password.txt   # thêm vào .gitignore

volumes:
  pgdata:
```

Dev chỉ chứa dữ liệu synthetic (`ENV-1`).

### 4.2 Production trên VM

```bash
# Kho PGDG chính thức
sudo apt-get install -y postgresql-common
sudo /usr/share/postgresql-common/pgdg/apt.postgresql.org.sh -y
sudo apt-get install -y postgresql-17 postgresql-17-pgvector pgbackrest
```

Cấu hình quan trọng trong `postgresql.conf`:

| Tham số | Giá trị | Vì sao |
|---|---|---|
| `listen_addresses` | IP private của VM | Không nghe trên IP public |
| `ssl` | `on` (+ chứng chỉ) | `K-1` — mã hoá đường truyền |
| `password_encryption` | `scram-sha-256` | Không dùng md5 |
| `shared_preload_libraries` | `pg_stat_statements` | Tìm truy vấn chậm |
| `log_statement` | `ddl` | Ghi lại thay đổi schema, **không** ghi câu có giá trị PII |
| `log_min_duration_statement` | vd `1000` | Log truy vấn chậm — lưu ý câu truy vấn có tham số vẫn có thể lộ giá trị; dùng prepared statement để log chỉ thấy `$1` |
| `archive_mode`, `archive_command` | `on`, `pgbackrest --stanza=amberx archive-push %p` | PITR |

`pg_hba.conf` — chỉ cho kết nối TLS, chỉ từ mạng của app:

```text
# TYPE   DATABASE  USER            ADDRESS          METHOD
hostssl  amberx    all             10.0.1.0/24      scram-sha-256
local    all       postgres                         peer
```

**Mã hoá at rest (`K-1`, M3):** Postgres không tự mã hoá file dữ liệu — dùng mã hoá ổ đĩa (LUKS) cho volume chứa `/var/lib/postgresql`. Cộng với mã hoá C1 ở tầng app ([04 §5](04-postgres-implementation-guide.md#5-identity-store-c1-và-mã-hoá)) là đạt yêu cầu.

## 5. Backup và PITR

pgBackRest đẩy WAL liên tục + full backup định kỳ lên object storage có mã hoá:

```ini
# /etc/pgbackrest/pgbackrest.conf
[global]
repo1-type=s3
repo1-s3-endpoint=<account-id>.r2.cloudflarestorage.com
repo1-s3-bucket=amberx-pgbackrest
repo1-s3-region=auto
repo1-s3-uri-style=path
repo1-s3-key=<access-key-id>
repo1-s3-key-secret=<secret-access-key>
repo1-path=/amberx
repo1-cipher-type=aes-256-cbc
repo1-cipher-pass=<chuỗi-ngẫu-nhiên-dài>
repo1-retention-full=2
start-fast=y

[amberx]
pg1-path=/var/lib/postgresql/17/main
```

```bash
sudo -u postgres pgbackrest --stanza=amberx stanza-create
sudo -u postgres pgbackrest --stanza=amberx --type=full backup      # cron hằng tuần
sudo -u postgres pgbackrest --stanza=amberx --type=diff backup      # cron hằng ngày
```

- `repo1-retention-full=2` + full hằng tuần ≈ 2 tuần PITR — chỉnh cho khớp chính sách erasure ([04 §5.3](04-postgres-implementation-guide.md#53-hạn-chế-cần-biết-backup-vẫn-giữ-dek-đã-wrap)).
- `repo1-cipher-pass` không nằm cùng máy với backup ở dạng đọc được — lưu trong secret manager.
- Vẫn nên có `pg_dump` logic hằng ngày ([10 §6](10-neon.md#6-backup-và-khôi-phục)) — dễ khôi phục sang nhà cung cấp khác hơn backup vật lý.
- Nếu khách yêu cầu dữ liệu tại Việt Nam, object storage của backup cũng phải ở Việt Nam (Garage trên máy VN hoặc object storage của cloud VN) — xem [40](40-object-storage.md).

## 6. Vận hành định kỳ

| Tần suất | Việc |
|---|---|
| Liên tục | Cảnh báo: ổ đĩa > 80%, backup cuối > 26 giờ, kết nối gần `max_connections`, Postgres down |
| Hằng tuần | Xem `pg_stat_statements` (truy vấn chậm), log lỗi xác thực |
| Hằng tháng | Diễn tập restore; cập nhật bản vá OS (`unattended-upgrades` cho bản vá bảo mật); minor version Postgres |
| Hằng năm | Lên major version (`pg_upgrade` hoặc dump/restore) — trước khi bản cũ hết hỗ trợ |

Công cụ giám sát gọn: `postgres_exporter` + Prometheus/Grafana; hoặc đơn giản hơn là Uptime Kuma + script kiểm tra tuổi backup gửi cảnh báo.

Ước lượng công sức: vài giờ mỗi tháng khi mọi thứ bình thường — nhiều hơn hẳn khi có sự cố, và sự cố thường xảy ra vào lúc bất tiện nhất. Đây là chi phí thật dù hoá đơn hạ tầng bằng 0.

## 7. Multi-tenant trên máy tự host

| Mô hình | Cách |
|---|---|
| Pool | Một DB `amberx`, RLS — y như [04](04-postgres-implementation-guide.md) |
| Silo nhẹ | `CREATE DATABASE amberx_tenant_<slug>` trên cùng server; migration runner lặp qua các DB |
| Silo cứng | Máy/VM riêng cho khách |

Silo nhẹ gần như không tốn thêm tiền nhưng chia chung CPU/RAM/ổ đĩa — một tenant nặng ảnh hưởng tenant khác.

## 8. Checklist

- [ ] VM ở Singapore hoặc Việt Nam (theo yêu cầu dữ liệu), ổ đĩa LUKS
- [ ] Postgres 17 từ PGDG, pgvector ≥ 0.8
- [ ] `listen_addresses` private, `pg_hba` chỉ `hostssl` + `scram-sha-256`
- [ ] `log_statement = ddl`, không log giá trị PII
- [ ] Role/schema/RLS theo [04](04-postgres-implementation-guide.md)
- [ ] pgBackRest + mã hoá + retention khớp erasure; `pg_dump` hằng ngày
- [ ] Cảnh báo ổ đĩa, tuổi backup, Postgres down
- [ ] Firewall, SSH chỉ key, bản vá bảo mật tự động
- [ ] Diễn tập restore đầu tiên trước khi đưa dữ liệu thật vào

## 9. Nguồn

- TerminalBytes — Oracle Cloud free tier changes 2026: <https://terminalbytes.com/oracle-cloud-free-tier-changes-2026/> (xác minh 2026-09-11)
- PostgreSQL — apt repository (PGDG): <https://wiki.postgresql.org/wiki/Apt>
- pgBackRest — user guide: <https://pgbackrest.org/user-guide.html>
- pgvector Docker image: <https://hub.docker.com/r/pgvector/pgvector>
