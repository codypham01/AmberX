# 30 — Vector search

**Mục đích:** semantic search cho talent pool matching (P2) — tìm ứng viên đã có trong DB phù hợp với một JD mới mà không phải gọi lại Claude ([`05-Product-Strategy/01` §3](../../05-Product-Strategy/01-own-data-asset-and-vector-search.md)).

**Khuyến nghị:** `pgvector` ngay trong Postgres, embedding tính bằng **model mã nguồn mở chạy trong worker của AmberX**. Không cần vector DB riêng trong nhiều năm tới.

## 1. Hai quyết định tách biệt

| Quyết định | Câu hỏi | Khuyến nghị |
|---|---|---|
| **Lưu và tìm vector ở đâu** | pgvector hay vector DB riêng? | pgvector ([§2](#2-lưu-vector-ở-đâu)) |
| **Ai tính embedding** | Model nào, chạy ở đâu? | Model mở, chạy local — vì lý do **quyền riêng tư**, không phải chi phí ([§3](#3-ai-tính-embedding--quyết-định-quan-trọng-hơn)) |

## 2. Lưu vector ở đâu

### 2.1 So sánh

| Lựa chọn | Free tier (xác minh 2026-09-11 trừ khi ghi khác) | Cách ly tenant | Erasure | Nhận xét |
|---|---|---|---|---|
| **pgvector trong Postgres** | Theo DB (Neon 0.5 GB…) | **RLS tự áp dụng** | Xoá `ai_cv` là xoá vector | Mặc định cho AmberX |
| `pgvectorscale` (StreamingDiskANN) | Có trên PlanetScale, tự host | RLS | Như trên | Khi index vượt RAM |
| Azure `pg_diskann` | Trên Azure Flexible Server | RLS | Như trên | Nếu đặt DB trên Azure |
| Qdrant Cloud | 1 node 0.5 vCPU / 1 GB RAM / 4 GB disk; **suspend sau 1 tuần không dùng, xoá sau 4 tuần** (nguồn thứ cấp) | Tự lọc theo payload | Phải xoá riêng | Mạnh, nhưng free tier tự xoá dữ liệu |
| Pinecone Starter | 2 GB, **chỉ region us-east-1**, pause sau 3 tuần không dùng (nguồn thứ cấp) | Namespace | Phải xoá riêng | Dữ liệu ở Mỹ — vấn đề pháp lý ([60](60-compliance-and-data-residency.md)) |
| Cloudflare Vectorize | Chưa xác minh | Metadata filter | Phải xoá riêng | Chỉ hợp nếu cả app ở Workers |

### 2.2 Vì sao pgvector thắng với AmberX

1. **Cách ly tenant miễn phí.** RLS trên `ai_cv` áp dụng cho cả truy vấn vector ([04 §8.2](04-postgres-implementation-guide.md#82-truy-vấn-trong-một-tenant)). Vector DB riêng thì mọi truy vấn phải tự thêm bộ lọc tenant — quên một lần là trả về ứng viên của công ty khác.
2. **Erasure một chỗ.** `RET-2` yêu cầu xoá mọi dữ liệu của ứng viên "across every store". Vector nằm cùng dòng với `ai_cv` → một `DELETE` là xong.
3. **Kết hợp lọc quan hệ.** "Ứng viên tương tự JD này, ≥ 5 năm kinh nghiệm, ở TP.HCM, chưa bị loại" = một câu SQL.
4. **Quy mô.** Một tổ chức vài chục nghìn ứng viên = vài chục nghìn vector 1024 chiều — rất nhỏ với HNSW.

### 2.3 Khi nào mới cần tách

| Dấu hiệu | Thường xảy ra ở |
|---|---|
| Hàng chục triệu vector | Không phải AmberX trong vài năm tới |
| Truy vấn vector làm chậm luồng screening dù đã tinh chỉnh HNSW | Rất nhiều tenant chung một pool |
| Cần tính năng tìm kiếm lai phức tạp mà Postgres làm kém | Hiếm |

Trước khi tách, thử theo thứ tự: tinh chỉnh `hnsw.ef_search` → `halfvec` (giảm một nửa bộ nhớ) → `pgvectorscale` → đưa tenant lớn sang silo riêng.

## 3. Ai tính embedding — quyết định quan trọng hơn

### 3.1 Vấn đề

Embedding API (OpenAI, Voyage, Cohere…) là **một nhà cung cấp AI thứ hai** nhận nội dung CV. Nhưng spec của AmberX:
- `SPEC-ARCH-006`: *chỉ Claude Connector* được có egress ra nhà cung cấp AI; mọi thành phần khác bị chặn ở tầng mạng.
- `P-5`: đổi hoặc thêm nhà cung cấp là **quyết định quản trị cần phê duyệt**, không phải cấu hình.
- `P-1`: chỉ nội dung đã ẩn danh mới được gửi đi.

Gọi một embedding API nghĩa là mở thêm một đường egress, thêm một sub-processor, và phải cập nhật spec, DPIA, đánh giá chuyển dữ liệu xuyên biên giới ([60](60-compliance-and-data-residency.md)).

### 3.2 Hai lựa chọn

| | **A — Model mở chạy trong worker** (khuyến nghị) | B — Embedding API hosted |
|---|---|---|
| Ví dụ | `BAAI/bge-m3` (1024 chiều, đa ngôn ngữ, gồm tiếng Việt); `intfloat/multilingual-e5-large` (1024 chiều) | Voyage AI (Anthropic giới thiệu cho embedding — Claude không có API embedding riêng); OpenAI `text-embedding-3-small` (1536 chiều); Cohere multilingual |
| Egress mới | Không | Có — phải cập nhật `SPEC-ARCH-006` |
| Sub-processor mới | Không | Có — cần phê duyệt `P-5`, cập nhật DPIA |
| Chi phí | CPU của worker (vài trăm CV/tháng: không đáng kể) | Theo token — rẻ, nhưng không phải 0 |
| Chất lượng | Tốt cho tiếng Việt + Anh | Thường tốt hơn một chút |
| Vận hành | Tải model (~vài GB), cần RAM | Không |

Với single-user (~300 CV/tháng), chạy `bge-m3` trên CPU hoàn toàn khả thi — mỗi CV mất cỡ vài giây, chạy nền trong batch.

### 3.3 Quy tắc bất kể chọn A hay B

| Quy tắc | Lý do |
|---|---|
| **Chỉ embed `ai_cv.content`** (bản đã ẩn danh), không bao giờ embed CV gốc | Vector tính từ văn bản có PII sẽ mang theo thông tin danh tính |
| Embed JD bằng **cùng một model** | Vector của hai model khác nhau không so sánh được |
| Lưu `embedding_model` và `embedding_version` cạnh vector | Khi đổi model phải embed lại toàn bộ; cần biết dòng nào đã embed bằng model nào |
| Không trộn vector của hai model trong cùng một index | Kết quả tìm kiếm vô nghĩa |
| Embedding là C2/C3 → theo retention của ứng viên | Xoá cùng `ai_cv` |

```sql
ALTER TABLE app.ai_cv
  ADD COLUMN embedding         vector(1024),
  ADD COLUMN embedding_model   text,          -- vd 'BAAI/bge-m3'
  ADD COLUMN embedding_version text,
  ADD COLUMN embedded_at       timestamptz;
```

## 4. Tìm kiếm lai (vector + từ khoá)

Tên chứng chỉ, mã công nghệ ("S/4HANA", "PMP") thường khớp chính xác tốt hơn khớp ngữ nghĩa. Kết hợp hai điểm:

```sql
-- Phần từ khoá: full-text của Postgres. Tiếng Việt không có từ điển có sẵn → dùng cấu hình 'simple'
ALTER TABLE app.ai_cv ADD COLUMN search_tsv tsvector
  GENERATED ALWAYS AS (to_tsvector('simple', content::text)) STORED;
CREATE INDEX ai_cv_search_tsv ON app.ai_cv USING gin (search_tsv);
```

Rồi trộn thứ hạng hai phía (ví dụ Reciprocal Rank Fusion) trong một truy vấn hoặc ở tầng app. Chưa cần ở P0 — ghi lại để P2 dùng.

## 5. Kiểm tra chất lượng

Trước khi đưa talent pool matching cho người dùng: một bộ ~50 cặp (JD, ứng viên phù hợp đã biết), đo tỉ lệ ứng viên đúng nằm trong top 10. Chạy lại mỗi khi đổi model hoặc tham số index. Đây là phần mở rộng tự nhiên của bộ đánh giá AI đã có trong spec ([10 §10](../../02-BA-Specification/10-system-architecture-and-data-flow-spec.md)).

## 6. Nguồn

- pgvector: <https://github.com/pgvector/pgvector>
- Turso vector (so sánh): <https://docs.turso.tech/features/ai-and-embeddings> (xác minh 2026-09-11)
- Qdrant pricing: <https://qdrant.tech/pricing/>
- Pinecone — cập nhật free plan: <https://www.pinecone.io/blog/updated-free-plan/>
- BAAI/bge-m3: <https://huggingface.co/BAAI/bge-m3>
- intfloat/multilingual-e5-large: <https://huggingface.co/intfloat/multilingual-e5-large>
