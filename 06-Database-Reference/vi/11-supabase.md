# 11 — Supabase

| | P0 single-user | Production multi-tenant | **Điểm chung** | Band |
|---|---:|---:|---:|---|
| Điểm ([03](03-scorecard.md)) | 79.0 | 82.2 | **79.0** | good |

**Vai trò trong AmberX:** phương án thay thế số một cho Neon. Một nền tảng gộp Postgres + Auth + Storage + Data API tự sinh + Edge Functions. Mạnh nhất về RLS; yếu ở chi phí silo và việc free tier bị pause.

## 1. Khi nào nên chọn Supabase thay vì Neon

| Chọn Supabase nếu… | Chọn Neon nếu… |
|---|---|
| Muốn **một tài khoản** lo cả DB, đăng nhập, file storage | Muốn DB độc lập, tự chọn auth và storage |
| Chấp nhận trả $25/tháng ngay từ đầu (Pro) để không bị pause | Muốn $0 thật sự ở P0 mà không phải lo pause |
| Multi-tenant sẽ chủ yếu là **pool** (chung DB, RLS) | Muốn giữ cửa mở cho **silo** giá rẻ |

## 2. Giá (xác minh 2026-09-11)

| Hạng mục | Free | Pro | Team |
|---|---|---|---|
| Phí cố định | $0 | **$25/tháng** | $599/tháng |
| Database | 500 MB (CPU chia sẻ, 500 MB RAM) | 8 GB/project, sau đó $0.125/GB | |
| File storage | 1 GB | 100 GB, sau đó $0.0213/GB | |
| Egress | 5 GB + 5 GB cached | Vượt: $0.09/GB; cached $0.03/GB | |
| Monthly active users (Auth) | 50.000 | | |
| Số project đang chạy | **2** | | |
| Compute | Chia sẻ | Có $10 credit/tháng (đủ 1 instance Micro) | |
| **Pause khi không hoạt động** | **Sau 1 tuần** | Không | Không |
| Backup | **Không có** | Hằng ngày, giữ 7 ngày | |
| PITR | — | Add-on $100/tháng cho mỗi 7 ngày lưu giữ | |
| Spend cap | — | Bật mặc định | |

Compute add-on (Pro/Team): Micro $10 · Small $15 · Medium $60 · Large $110 · XL $210 … tới 16XL $3.730/tháng.

### 2.1 Ước tính cho AmberX

| Kịch bản | ≈ /tháng |
|---|---:|
| P0 trên Free | $0 — nhưng project bị pause sau 1 tuần không dùng và **không có backup** |
| P0 trên Pro (Micro, trong hạn mức 8 GB + 100 GB storage) | **$25** (credit $10 đã trừ vào compute Micro) |
| Mỗi tenant silo thêm một project | +$10 trở lên (compute Micro cho project mới) |

## 3. Phù hợp với ô nào

| Ô | Phù hợp | Ghi chú |
|---|---|---|
| A — P0 | Tốt nếu trả Pro; tạm được trên Free | Free: pause 1 tuần, không backup |
| B — enterprise riêng | Tốt | Một project riêng, ~$25+/tháng |
| C — nhiều headhunter | Rất tốt | Pool + RLS là thế mạnh cốt lõi |
| D — SaaS đầy đủ | Tốt ở pool, đắt ở silo | Silo mỗi khách một project có compute riêng |

## 4. Ưu và nhược

| Ưu | Nhược |
|---|---|
| RLS tích hợp sâu với Auth (`auth.uid()`, claim JWT) | Free pause sau 1 tuần, không backup |
| Storage có RLS và signed URL, cùng tài khoản | Silo đắt (mỗi project một compute) |
| CLI dev local bằng Docker, gần giống production | Data API tự expose schema `public` — dễ lộ dữ liệu nếu cấu hình sai ([§5.3](#53-data-api--rủi-ro-lớn-nhất-với-amberx)) |
| Pro có giá cố định dễ đoán, spend cap mặc định | Dùng Auth/Storage/Data API càng nhiều thì càng khó rời đi |
| Region Singapore | Không có region Việt Nam |

## 5. Kết nối và tích hợp

### 5.1 Tạo project và dev local

```bash
npm i -g supabase            # hoặc: brew install supabase/tap/supabase
supabase login
supabase init                # tạo thư mục supabase/ trong repo
supabase start               # chạy stack local bằng Docker (Postgres, Auth, Storage, Studio)
supabase migration new create_core_tables
# … viết SQL từ 04-postgres-implementation-guide vào file migration vừa tạo …
supabase db reset            # dựng lại DB local từ migration + seed
supabase link --project-ref <project-ref>
supabase db push             # đẩy migration lên project thật
```

Tạo project ở region **Southeast Asia (Singapore)**. Hai project: một cho production, một cho dev/staging với dữ liệu synthetic — lý do giống Neon ([10 §5.5](10-neon.md#55-branching-và-env-1)): không được mang dữ liệu thật ra khỏi production.

### 5.2 Connection string

Supabase có hai đường vào Postgres:

| Đường | Dùng cho | Lưu ý |
|---|---|---|
| **Trực tiếp** — `db.<project-ref>.supabase.co:5432` | Migration, job chạy lâu | Mặc định **chỉ IPv6**. Máy/CI không có IPv6 cần add-on IPv4 hoặc dùng pooler |
| **Supavisor pooler** — chế độ transaction (cổng 6543) và session (cổng 5432) | App | Hỗ trợ IPv4. User có dạng `postgres.<project-ref>` |

Lấy chuỗi chính xác từ nút **Connect** trên dashboard — hostname pooler thay đổi theo region và theo đợt nâng cấp hạ tầng. Chế độ transaction yêu cầu `set_config(…, true)` như [04 §7.1](04-postgres-implementation-guide.md#71-tenant-context).

Tạo năm role AmberX ([04 §2.2](04-postgres-implementation-guide.md#22-role--mỗi-đường-truy-cập-một-role)) bằng SQL editor hoặc migration. Không dùng role `postgres` hay `service_role` trong app.

### 5.3 Data API — rủi ro lớn nhất với AmberX

Supabase tự sinh REST/GraphQL API (PostgREST) cho các schema được "expose" — mặc định là `public`. Client trình duyệt gọi bằng **anon key** công khai; khi đó **RLS là rào chắn duy nhất** giữa internet và dữ liệu.

Với AmberX, điều này mâu thuẫn trực tiếp với `AC-1` ("client never decides what a user may see") và `SPEC-PRIV-001`. Khuyến nghị:

| Việc | Cách |
|---|---|
| Tắt Data API, hoặc | Project Settings → Data API → tắt; hoặc để danh sách *exposed schemas* rỗng |
| Nếu vẫn dùng: chỉ expose một schema `api` gồm các view đã lọc | **Không bao giờ** expose `app`, `identity`, `audit` |
| Không để `service_role` key ở bất cứ đâu ngoài server | Key này bỏ qua RLS hoàn toàn |
| Truy cập DB từ server bằng connection string theo role | Giống mọi nhà cung cấp khác — [04 §12](04-postgres-implementation-guide.md#12-kết-nối-và-connection-pool) |

Bảng tạo trong schema được expose mà quên bật RLS = ai có anon key cũng đọc được. Supabase có cảnh báo trong dashboard (Security Advisor) — xem nó sau mỗi migration.

### 5.4 Auth (tuỳ chọn)

Nếu dùng Supabase Auth cho đăng nhập:
- Lưu `organization_id` và `role` trong `app_metadata` của user (người dùng không tự sửa được).
- Dùng **Custom Access Token Hook** để đưa claim đó vào JWT.
- Phía server: xác thực JWT, lấy `organization_id` từ claim, rồi `set_config('app.current_org_id', …, true)` như bình thường.

Cách này giữ nguyên thiết kế RLS của [04 §7](04-postgres-implementation-guide.md#7-row-level-security) — Auth chỉ là nơi cấp danh tính, không phải nơi quyết định quyền.

### 5.5 Storage

```ts
import { createClient } from "@supabase/supabase-js";

// Chỉ chạy phía server
const supabase = createClient(process.env.SUPABASE_URL!, process.env.SUPABASE_SERVICE_ROLE_KEY!);

await supabase.storage
  .from("cv-originals")                                   // bucket private
  .upload(`org/${orgId}/raw/${rawCandidateId}.pdf.enc`, encryptedBytes, { upsert: false });
```

- Bucket **private**; file CV gốc được mã hoá ở app trước khi upload ([04 §5.1](04-postgres-implementation-guide.md#51-mã-hoá-ở-ứng-dụng-không-mã-hoá-bằng-sql)).
- `upsert: false` — không bao giờ ghi đè file gốc (spec: immutable).
- Tải file gốc: server giải mã và stream, ghi audit trước — xem đánh đổi với signed URL ở [40 §4](40-object-storage.md#4-mã-hoá-file-và-signed-url--một-mâu-thuẫn-cần-biết).

### 5.6 pgvector

Supabase quy ước cài extension vào schema `extensions`:

```sql
CREATE EXTENSION IF NOT EXISTS vector WITH SCHEMA extensions;
-- khi khai báo cột: embedding extensions.vector(1024)
```

## 6. Backup và khôi phục

| Gói | Có sẵn | AmberX làm thêm |
|---|---|---|
| Free | **Không có backup** | Bắt buộc `pg_dump` hằng ngày (như [10 §6](10-neon.md#6-backup-và-khôi-phục)) |
| Pro | Backup hằng ngày, giữ 7 ngày | Vẫn nên có `pg_dump` sang tài khoản khác |
| Pro + PITR | $100/tháng cho mỗi 7 ngày | Chỉ khi thật sự cần khôi phục tới từng giây |

Thời gian giữ backup phải khớp chính sách erasure ([04 §5.3](04-postgres-implementation-guide.md#53-hạn-chế-cần-biết-backup-vẫn-giữ-dek-đã-wrap)).

## 7. Lộ trình theo giai đoạn

| Giai đoạn | Việc trên Supabase |
|---|---|
| **P0** | Free để thử (chấp nhận pause, tự backup) → Pro khi bắt đầu dùng dữ liệu thật |
| **P1** | Pro; theo dõi dung lượng 8 GB |
| **P1.5** | Không đổi hạ tầng; thêm policy RESTRICTIVE; role trong `app_metadata` |
| **Multi-tenant** | Pool trong project production; RLS |
| **Khách cần silo** | Project riêng (~$25–35+/tháng) hoặc đặt silo ở nhà cung cấp khác, cùng schema |

## 8. Rủi ro và cách giảm

| Rủi ro | Giảm thiểu |
|---|---|
| Project free bị pause, dịch vụ ngừng | Dùng Pro cho dữ liệu thật. Giữ project "sống" bằng truy vấn định kỳ là né chính sách, dễ bị đổi — không khuyến nghị |
| Data API expose dữ liệu | [§5.3](#53-data-api--rủi-ro-lớn-nhất-với-amberx): tắt hoặc chỉ expose view đã lọc |
| Lộ `service_role` key | Chỉ ở server, xoay vòng định kỳ |
| Lock-in qua Auth/Storage | Giữ logic quyền trong RLS + DB; Auth chỉ cấp danh tính; Storage truy cập qua lớp adapter S3-compatible |

## 9. Checklist khởi tạo

- [ ] Hai project ở Singapore: production và dev (dữ liệu synthetic)
- [ ] Data API: tắt, hoặc exposed schemas không chứa `app`/`identity`/`audit`
- [ ] Năm role AmberX, schema, RLS theo [04](04-postgres-implementation-guide.md)
- [ ] `CREATE EXTENSION vector WITH SCHEMA extensions`
- [ ] Bucket private cho CV, mã hoá ở app, không upsert
- [ ] Security Advisor sạch sau mỗi migration
- [ ] Backup: Pro hoặc `pg_dump` hằng ngày
- [ ] `service_role` key chỉ nằm ở server

## 10. Nguồn

- Supabase pricing: <https://supabase.com/pricing> (xác minh 2026-09-11)
- Supabase docs — Row Level Security: <https://supabase.com/docs/guides/database/postgres/row-level-security>
- Supabase docs — pgvector: <https://supabase.com/docs/guides/database/extensions/pgvector>
