# 20 — Các lựa chọn không phải Postgres

| Lựa chọn | P0 | Production | **Chung** | Band | Lý do chính xếp thấp |
|---|---:|---:|---:|---|---|
| [Turso (libSQL)](#1-turso-libsql) | 67.5 | 47.8 | **47.8** | low | Không có RLS/role; dialect SQLite, rời đi phải viết lại |
| [Cloudflare D1](#2-cloudflare-d1) | 49.3 | 34.2 | **34.2** | low | Không có vector trong DB; không có RLS; gắn chặt với Workers |
| [SQLite nhúng](#3-sqlite-nhúng-file-trong-package) | 59.5 | 38.2 | **38.2** | low | Vận hành, backup, mã hoá đều tự lo; không multi-tenant được |
| [TiDB Cloud](#4-tidb-cloud-starter) | 68.0 | 50.3 | **50.3** | low | Không có RLS; tính phí theo RU khó đoán |
| [MongoDB Atlas](#5-mongodb-atlas) | 59.0 | 48.5 | **48.5** | low | **Không có khoá ngoại** → loại theo M1 |

**Điểm chung của cả nhóm:** không cái nào có Row-Level Security. Ở single-user điều đó không quan trọng (xem cột P0 — Turso, TiDB lọt vào nhóm moderate). Nhưng AmberX đi tới multi-user và multi-tenant, và khi đó mọi quy tắc "ai được thấy gì" phải viết hoàn toàn trong code — đúng điều `X-7` cấm ("no 'internal' bypass path").

**Đính chính:** trước đây từng nói "SQLite (Turso, D1) không có tương đương pgvector". Sai với Turso — Turso có vector search native. Lý do đúng để xếp nhóm này thấp là **thiếu RLS và khó rời đi**, không phải thiếu vector.

---

## 1. Turso (libSQL)

**Là gì:** SQLite được fork thành libSQL, chạy như dịch vụ cloud; mô hình gốc là **database-per-tenant** (hàng nghìn DB nhỏ), có embedded replica (bản sao SQLite ngay trong app).

### Giá (xác minh 2026-09-11)

| | Free | Developer | Scaler | Pro |
|---|---|---|---|---|
| Phí/tháng | $0 | $4.99 | $24.92 | $416.58 |
| Số DB | 100 | Không giới hạn | Không giới hạn | Không giới hạn |
| Storage | 5 GB | 9 GB (+$0.75/GB) | 24 GB (+$0.50/GB) | 50 GB (+$0.45/GB) |
| Rows read/tháng | 500 triệu | 2.5 tỷ | 100 tỷ | 250 tỷ |
| Rows written/tháng | 10 triệu | 25 triệu | 100 triệu | 250 triệu |
| Sync/tháng | 3 GB | 10 GB | 24 GB | 100 GB |
| PITR | 1 ngày | 10 ngày | 30 ngày | 90 ngày |

(Con số trước đây trong trao đổi — "500 DB, 9 GB free" — đã lỗi thời.)

### Vector search (xác minh 2026-09-11)

| | Chi tiết |
|---|---|
| Kiểu cột | `F32_BLOB(n)`, `F64_BLOB`, `F16_BLOB`, `FB16_BLOB`, `F8_BLOB`, `F1BIT_BLOB` |
| Khoảng cách | `vector_distance_cos`, `vector_distance_l2` |
| Index | DiskANN (xấp xỉ) — `libsql_vector_idx(...)` |
| Số chiều tối đa | 65.536 |

```sql
CREATE TABLE ai_cv (
  ai_cv_id        TEXT PRIMARY KEY,
  organization_id TEXT NOT NULL,
  embedding       F32_BLOB(1024)
);
CREATE INDEX ai_cv_vec ON ai_cv (libsql_vector_idx(embedding));

SELECT ai_cv.ai_cv_id
FROM vector_top_k('ai_cv_vec', vector32(?), 20)
JOIN ai_cv ON ai_cv.rowid = id
WHERE ai_cv.organization_id = ?;      -- lọc tenant phải tự viết, không có RLS
```

### Vì sao không hợp với AmberX

| Vấn đề | Hệ quả cụ thể |
|---|---|
| Không có RLS, không có role trong DB | Mọi truy vấn phải tự thêm `organization_id`; Claude Connector và API dùng chung một quyền |
| Trigger của SQLite không deferrable | `INV-CRIT-01` (tổng trọng số = 100 kiểm ở cuối transaction) không làm được như [04 §4.1](04-postgres-implementation-guide.md#41-inv-crit-01--tổng-trọng-số-của-một-version--100) — phải kiểm trong code |
| Khoá ngoại phụ thuộc cấu hình kết nối | Phải đảm bảo `PRAGMA foreign_keys = ON` trên mọi kết nối |
| Dialect SQLite, kiểu dữ liệu lỏng | Rời sang Postgres = viết lại schema và nhiều truy vấn |

### Khi nào nên xem lại

- AmberX thành **ứng dụng desktop/offline** (mỗi người dùng một file DB, đồng bộ lên cloud) — embedded replica là thế mạnh thật.
- Chắc chắn **mãi mãi single-user**, không bao giờ multi-tenant.

### Kết nối

```bash
turso db create amberx
turso db show amberx --url
turso db tokens create amberx
```

```ts
import { createClient } from "@libsql/client";

const db = createClient({
  url: process.env.TURSO_DATABASE_URL!,     // libsql://amberx-<org>.turso.io
  authToken: process.env.TURSO_AUTH_TOKEN!,
});
await db.execute({ sql: "SELECT * FROM requisition WHERE organization_id = ?", args: [orgId] });
```

---

## 2. Cloudflare D1

**Là gì:** SQLite serverless chạy trong hệ sinh thái Cloudflare Workers.

### Giá (xác minh 2026-09-11)

| | Workers Free | Workers Paid |
|---|---|---|
| Rows read | 5 triệu/ngày | 25 tỷ/tháng, sau đó $0.001/triệu |
| Rows written | 100.000/ngày | 50 triệu/tháng, sau đó $1.00/triệu |
| Storage | 5 GB tổng | 5 GB, sau đó $0.75/GB-tháng |
| Egress | Không tính | Không tính |

Giới hạn kích thước mỗi DB: xem trang Limits của D1 — thiết kế cho nhiều DB nhỏ, không phải một DB lớn.

### Vì sao không hợp với AmberX

| Vấn đề | Hệ quả |
|---|---|
| Không có vector trong DB | Phải ghép **Cloudflare Vectorize** → hai nơi lưu, hai nơi phải xoá khi erasure, hai nơi phải lọc tenant (M2) |
| Không có RLS | Như Turso (M4) |
| Truy cập chủ yếu qua binding trong Workers | Worker Python/OCR chạy ngoài Cloudflare phải gọi REST API — chậm và vòng vo |
| API riêng của Cloudflare | K11 = 3 — rời đi khó nhất bảng |

### Khi nào nên xem lại

Toàn bộ AmberX chạy trên Cloudflare Workers, và mô hình tenant là DB-per-tenant với logic quan hệ đơn giản.

### Kết nối

```toml
# wrangler.toml
[[d1_databases]]
binding = "DB"
database_name = "amberx"
database_id = "<database-id>"
```

```ts
export default {
  async fetch(req: Request, env: { DB: D1Database }) {
    const { results } = await env.DB
      .prepare("SELECT * FROM requisition WHERE organization_id = ?")
      .bind(orgId)
      .all();
    return Response.json(results);
  },
};
```

```bash
npx wrangler d1 create amberx
npx wrangler d1 migrations apply amberx --remote
```

---

## 3. SQLite nhúng (file trong package)

**Là gì:** một file `.db` nằm cùng ứng dụng — cách đã bàn trong trao đổi trước ("DB theo dạng folder lưu trong package").

### Đánh giá

| Ưu | Nhược |
|---|---|
| $0, không có dịch vụ nào phải quản lý | **Mất sạch khi redeploy** nếu file nằm trong container mà không mount ổ bền vững |
| Dev local cực đơn giản | Một người ghi tại một thời điểm |
| | Không mã hoá sẵn — cần SQLCipher hoặc mã hoá ổ đĩa |
| | Backup tự lo — Litestream (đẩy WAL liên tục lên S3/R2) là cách tốt nhất |
| | Không multi-tenant được một cách an toàn |

**Vector:** extension `sqlite-vec`.

### Khi nào nên dùng

Demo, test cục bộ, công cụ desktop cá nhân. Không dùng cho dữ liệu ứng viên thật trên server.

---

## 4. TiDB Cloud Starter

**Là gì:** DB phân tán tương thích MySQL, có cả lưu trữ dạng hàng và cột (HTAP). Đổi tên từ "TiDB Cloud Serverless" thành "Starter" ngày 12/8/2025.

### Giá (xác minh 2026-09-11)

| Hạng mục | Free |
|---|---|
| Số cluster free | Tối đa 5 / tổ chức |
| Mỗi cluster/tháng | 5 GiB row + 5 GiB columnar + 50 triệu Request Unit |
| Tổng | 25 GiB row storage, 250 triệu RU |
| Vượt mức | Tính theo RU và storage |

RU (Request Unit) đo mọi truy vấn và cả dữ liệu truyền ra (1 KiB qua endpoint public = 1 RU) — khó ước lượng trước.

### Vì sao không hợp với AmberX

| Vấn đề | Hệ quả |
|---|---|
| Không có RLS | M4 |
| Khoá ngoại chỉ có ở các phiên bản gần đây | Kiểm tra phiên bản cluster trước khi dựa vào |
| Dialect MySQL + cú pháp vector riêng | K11 = 5 |

**Vector:** kiểu `VECTOR(n)`, hàm `VEC_COSINE_DISTANCE()`, `VEC_L2_DISTANCE()`; cú pháp index vector theo tài liệu TiDB.

### Kết nối

```text
mysql://<prefix>.root:<mật-khẩu>@gateway01.ap-southeast-1.prod.aws.tidbcloud.com:4000/amberx
```

Bắt buộc TLS. Driver MySQL thông thường (`mysql2`, `PyMySQL`) và ORM hỗ trợ MySQL đều dùng được.

### Khi nào nên xem lại

Cần phân tích nặng (HTAP) trên khối dữ liệu rất lớn mà vẫn muốn một hệ thống duy nhất — không phải tình huống của AmberX trong vài năm tới.

---

## 5. MongoDB Atlas

### Giá (xác minh 2026-09-11)

| Tier | Giá | Ghi chú |
|---|---|---|
| M0 | Free mãi mãi | 512 MB, tới 100 ops/giây |
| Flex | ~$8–30/tháng | Base ~$8, cộng theo ops/giây, trần $30 |
| Dedicated | Từ vài chục USD/tháng | |
| Vector Search | Đi kèm mọi tier, không phí phần mềm riêng | |

### Vì sao không hợp với AmberX

| Vấn đề | Hệ quả |
|---|---|
| **Không có khoá ngoại** | M1 `hard_reject` — mọi quan hệ requisition → criterion → match_score phải tự giữ trong code |
| Không có RLS | M4 |
| Invariant như tổng trọng số = 100 | Chỉ kiểm được trong code |

**Một điểm mạnh thật:** Queryable Encryption / Client-Side Field Level Encryption — mã hoá từng trường mà vẫn truy vấn được. Rất hợp với identity store (C1). Nhưng thêm hẳn một hệ quản trị DB chỉ để chứa danh tính nghĩa là hai nơi phải bảo mật, backup và xoá khi erasure — cách làm ở [04 §5](04-postgres-implementation-guide.md#5-identity-store-c1-và-mã-hoá) đạt mục tiêu tương tự trong cùng một Postgres.

### Kết nối và vector (tham khảo)

```js
db.ai_cv.aggregate([
  {
    $vectorSearch: {
      index: "ai_cv_vec",
      path: "embedding",
      queryVector: jdEmbedding,
      numCandidates: 200,
      limit: 20,
      filter: { organization_id: orgId },   // trường này phải được khai báo là filter trong index
    },
  },
]);
```

---

## 6. Firestore và PlanetScale MySQL (chưa chấm điểm)

| | Ghi chú | Vì sao không chấm |
|---|---|---|
| **Firebase Firestore** | Document DB, có vector search (KNN), security rules phía client | Không SQL, không join, không khoá ngoại — cùng nhóm vấn đề với MongoDB nhưng nặng hơn. Giá chưa xác minh đợt này |
| **PlanetScale MySQL (Vitess)** | Đã có vector (GA) và khoá ngoại | Không có RLS; nếu chọn PlanetScale thì dùng bản Postgres ([14 §2](14-other-managed-postgres.md#2-planetscale-postgres)) |

## Nguồn

- Turso pricing: <https://turso.tech/pricing> (xác minh 2026-09-11)
- Turso — AI & embeddings: <https://docs.turso.tech/features/ai-and-embeddings> (xác minh 2026-09-11)
- Cloudflare D1 pricing: <https://developers.cloudflare.com/d1/platform/pricing/> (xác minh 2026-09-11)
- TiDB Cloud — chọn gói: <https://docs.pingcap.com/tidbcloud/select-cluster-tier/> (xác minh 2026-09-11)
- MongoDB pricing: <https://www.mongodb.com/pricing> (xác minh 2026-09-11)
- PlanetScale vectors GA: <https://planetscale.com/blog/announcing-planetscale-vectors-ga>
