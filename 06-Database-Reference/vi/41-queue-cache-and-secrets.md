# 41 — Queue, cache và secrets/KMS

Ba store còn lại trong [10 §6](../../02-BA-Specification/10-system-architecture-and-data-flow-spec.md). Nguyên tắc cho P0: **không thêm dịch vụ nào nếu Postgres làm được** — queue nằm trong Postgres, cache chưa cần, chỉ KMS là thứ bắt buộc phải lấy từ bên ngoài.

| Store | P0 | Khi nào đổi |
|---|---|---|
| Queue / job store | Bảng job trong Postgres (`FOR UPDATE SKIP LOCKED`) | Hàng nghìn job/giây, hoặc nhiều service khác nhau cùng nghe một hàng đợi |
| Cache | Không có | Dashboard chậm dù đã có index và bảng aggregate |
| Secret store | Biến môi trường từ secret manager của nền tảng deploy | Nhiều môi trường, nhiều người vận hành |
| KMS | **Bắt buộc**: một KEK trên AWS KMS / GCP KMS / Azure Key Vault | Khách enterprise mang khoá riêng (BYOK/CMK) |

---

## 1. Queue trong Postgres

### 1.1 Vì sao không dùng Redis/SQS ngay

| Lợi ích | Truy về |
|---|---|
| **Tạo batch và xếp job trong cùng một transaction** — không bao giờ có batch mà thiếu job, hay job trỏ tới batch không tồn tại | `REL-1`, `REL-4` |
| Khoá idempotency là ràng buộc `UNIQUE` của DB — retry không tạo phân tích trùng, không tính tiền Claude hai lần | `REL-3` |
| Không thêm dịch vụ, không thêm hoá đơn, không thêm chỗ phải backup | P0 |
| Tiến độ batch đếm thẳng từ trạng thái job | [01 §5.2](../../02-BA-Specification/01-functional-architecture-overview.md): "aggregate progress is derived from candidate states, never tracked separately" |

### 1.2 Bảng job

Đặt trong schema riêng `queue`, **không có RLS**: worker phải thấy job của mọi tổ chức để nhận việc. Đổi lại, bảng này **không bao giờ chứa PII** — chỉ ID.

```sql
CREATE SCHEMA queue AUTHORIZATION amberx_migrator;
GRANT USAGE ON SCHEMA queue TO amberx_app;

CREATE TABLE queue.job (
  job_id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  organization_id uuid NOT NULL,
  job_type        text NOT NULL,          -- 'parse_cv' | 'anonymize' | 'ai_analyze' | 'score' | 'embed' …
  subject_id      uuid NOT NULL,          -- vd raw_candidate_id — CHỈ ID, không bao giờ nội dung
  batch_id        uuid,
  idempotency_key text NOT NULL,
  status          text NOT NULL DEFAULT 'queued'
                  CHECK (status IN ('queued','running','succeeded','failed','cancelled')),
  priority        smallint NOT NULL DEFAULT 100,
  attempts        smallint NOT NULL DEFAULT 0,
  max_attempts    smallint NOT NULL DEFAULT 3,
  run_after       timestamptz NOT NULL DEFAULT now(),
  locked_at       timestamptz,
  last_error_code text,                   -- mã lỗi, KHÔNG phải thông điệp lỗi (có thể chứa PII — X-3)
  created_at      timestamptz NOT NULL DEFAULT now(),
  UNIQUE (organization_id, idempotency_key)
);

CREATE INDEX job_ready ON queue.job (priority, run_after) WHERE status = 'queued';
GRANT SELECT, INSERT, UPDATE ON queue.job TO amberx_app;
```

### 1.3 Nhận việc

```sql
WITH next AS (
  SELECT job_id
  FROM queue.job
  WHERE status = 'queued' AND run_after <= now()
  ORDER BY priority, run_after
  FOR UPDATE SKIP LOCKED
  LIMIT 10
)
UPDATE queue.job j
SET status = 'running', locked_at = now(), attempts = j.attempts + 1
FROM next
WHERE j.job_id = next.job_id
RETURNING j.job_id, j.organization_id, j.job_type, j.subject_id;
```

- `SKIP LOCKED`: nhiều worker chạy song song không giành cùng một job.
- Mỗi job nhận được → xử lý bên trong `withTenant(job.organization_id, …)` ([04 §12.3](04-postgres-implementation-guide.md#123-helper-tenant--typescript-pg)) — từ đây RLS lại có hiệu lực.
- Job `running` quá lâu (worker chết) → một job dọn dẹp đưa về `queued` khi `locked_at < now() - interval '15 minutes'`.
- Thất bại: `attempts < max_attempts` → `run_after = now() + backoff`; hết lượt → `failed`, candidate chuyển sang `ai_failed`/`parse_failed` và vẫn hiện trong danh sách (`SPEC-DATA-001`).

### 1.4 Idempotency với Claude

`idempotency_key` = khoá của work item (vd `ai_analyze:{ai_cv_id}:{criteria_version}:{prompt_version}`). Dùng chính khoá này làm `custom_id` khi gửi Claude Message Batches ([04-claude-integration-spec](../../02-BA-Specification/04-claude-integration-spec.md) §6) — kết quả trả về ghép đúng job, retry không tạo request thứ hai.

### 1.5 Thư viện sẵn có

| Ngôn ngữ | Thư viện |
|---|---|
| Node/TypeScript | `pg-boss`, `graphile-worker` |
| Python | `procrastinate` |
| Go | `river` |

Dùng thư viện nếu hợp stack; nhưng vẫn giữ quy tắc: payload chỉ chứa ID, không có PII.

## 2. Cache

**P0: không có.** Khi cần:

| Quy tắc | Truy về |
|---|---|
| **Không bao giờ cache dữ liệu danh tính** | [10 §6](../../02-BA-Specification/10-system-architecture-and-data-flow-spec.md): "Never caches identity data" |
| Key có tiền tố tổ chức: `org:{organization_id}:dashboard:…` | Quy tắc T-9 |
| Vô hiệu hoá khi `criteria_version` đổi | Tránh hiện điểm cũ (`SPEC-SCORE-008`) |
| TTL ngắn, cache chỉ là bản sao — DB là nguồn sự thật | [08](../../02-BA-Specification/08-analytics-and-reporting-spec.md): analytics không được thành nguồn sự thật thứ hai |

Lựa chọn khi cần: Upstash Redis (serverless, có free tier), Valkey tự host, Redis Cloud. Thử bảng aggregate trong Postgres trước ([04 §10](04-postgres-implementation-guide.md#10-analytics-store)).

## 3. Secrets

| Secret | Nơi lưu | Ai đọc |
|---|---|---|
| Claude API key | Secret manager của nền tảng deploy | Chỉ Claude Connector (`P-3`, `SPEC-ARCH-006`) |
| Năm connection string DB theo role | Secret manager | Mỗi service chỉ nhận chuỗi của role nó cần |
| Credential R2 (app, backup) | Secret manager | App / job backup — tách riêng |
| Neon API key (tạo tenant silo) | Secret manager | Chỉ service provisioning |
| Khoá giải mã backup (`age` private key) | **Offline** hoặc vault chỉ người vận hành truy cập | Người, không phải máy |

Quy tắc: không commit `.env` (chỉ `.env.example` không có giá trị); xoay vòng Claude key và mật khẩu DB theo lịch; secret không bao giờ xuất hiện trong log, kể cả log lỗi.

## 4. KMS — cho envelope encryption của C1

### 4.1 Vì sao bắt buộc

`K-3`: "Keys are managed in a KMS; application code never handles raw key material." Tự sinh khoá chủ rồi để trong biến môi trường **không đạt** yêu cầu này. Chi phí KMS rất nhỏ nên không có lý do bỏ qua.

| KMS | Giá tham khảo | Region gần |
|---|---|---|
| **AWS KMS** | ~$1/khoá/tháng + ~$0.03 mỗi 10.000 request (tham khảo) | ap-southeast-1 (Singapore) |
| GCP Cloud KMS | Tương tự, theo phiên bản khoá + thao tác (tham khảo) | asia-southeast1 |
| Azure Key Vault | Theo thao tác; khoá HSM tính riêng (tham khảo) | Southeast Asia |

P0: **một KEK trên AWS KMS ở Singapore** ≈ $1/tháng. Chọn cloud nào bạn đã có tài khoản; KEK nên cùng khu vực với DB.

### 4.2 Luồng mã hoá (TypeScript)

```ts
import { KMSClient, GenerateDataKeyCommand, DecryptCommand } from "@aws-sdk/client-kms";
import { randomBytes, createCipheriv, createDecipheriv } from "node:crypto";

const kms = new KMSClient({ region: "ap-southeast-1" });

// Tạo DEK cho một ứng viên mới. EncryptionContext được ghi vào CloudTrail và bắt buộc khớp khi giải mã.
export async function newDataKey(organizationId: string, candidateId: string) {
  const out = await kms.send(new GenerateDataKeyCommand({
    KeyId: process.env.KMS_KEK_ARN!,
    KeySpec: "AES_256",
    EncryptionContext: { organization_id: organizationId, candidate_id: candidateId },
  }));
  return { dek: Buffer.from(out.Plaintext!), wrappedDek: Buffer.from(out.CiphertextBlob!) };
}

export async function unwrapDataKey(wrappedDek: Buffer, organizationId: string, candidateId: string) {
  const out = await kms.send(new DecryptCommand({
    CiphertextBlob: wrappedDek,
    EncryptionContext: { organization_id: organizationId, candidate_id: candidateId },
  }));
  return Buffer.from(out.Plaintext!);
}

// AAD gắn bản mã với đúng tổ chức/ứng viên/trường — không thể tráo bản mã sang dòng khác
export function seal(dek: Buffer, plaintext: Buffer, aad: string): Buffer {
  const iv = randomBytes(12);
  const cipher = createCipheriv("aes-256-gcm", dek, iv);
  cipher.setAAD(Buffer.from(aad));
  const body = Buffer.concat([cipher.update(plaintext), cipher.final()]);
  return Buffer.concat([iv, cipher.getAuthTag(), body]);      // 12 byte IV + 16 byte tag + dữ liệu
}

export function open(dek: Buffer, sealed: Buffer, aad: string): Buffer {
  const decipher = createDecipheriv("aes-256-gcm", dek, sealed.subarray(0, 12));
  decipher.setAAD(Buffer.from(aad));
  decipher.setAuthTag(sealed.subarray(12, 28));
  return Buffer.concat([decipher.update(sealed.subarray(28)), decipher.final()]);
}

// Ví dụ: seal(dek, Buffer.from(fullName), `${orgId}:${candidateId}:full_name`)
```

### 4.3 Python (tương đương)

```python
import os, boto3
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

kms = boto3.client("kms", region_name="ap-southeast-1")

def new_data_key(org_id: str, candidate_id: str) -> tuple[bytes, bytes]:
    out = kms.generate_data_key(
        KeyId=os.environ["KMS_KEK_ARN"], KeySpec="AES_256",
        EncryptionContext={"organization_id": org_id, "candidate_id": candidate_id},
    )
    return out["Plaintext"], out["CiphertextBlob"]

def seal(dek: bytes, plaintext: bytes, aad: str) -> bytes:
    iv = os.urandom(12)
    return iv + AESGCM(dek).encrypt(iv, plaintext, aad.encode())   # tag nằm cuối bản mã
```

(Định dạng byte của bản Python khác bản TypeScript — chọn một ngôn ngữ cho service danh tính, đừng trộn.)

### 4.4 Quy tắc vận hành

| Quy tắc | Lý do |
|---|---|
| DEK dạng rõ chỉ nằm trong bộ nhớ, tối đa vài phút | Không bao giờ ghi ra đĩa, log, cache, Redis |
| Bật xoay vòng tự động KEK | `K-4`; KMS giữ các phiên bản cũ để giải mã — không phải mã hoá lại dữ liệu |
| Quyền IAM `kms:Decrypt` chỉ cấp cho service danh tính và job retention | Claude Connector không có quyền này — thêm một lớp chặn cho `SPEC-PRIV-001` |
| Khách enterprise mang khoá riêng: `identity.data_key.kms_key_ref` trỏ tới KEK của họ | Cột đã có sẵn trong [04 §5.2](04-postgres-implementation-guide.md#52-bảng) |

## 5. Nguồn

- PostgreSQL — `SELECT … FOR UPDATE SKIP LOCKED`: <https://www.postgresql.org/docs/current/sql-select.html#SQL-FOR-UPDATE-SHARE>
- pg-boss: <https://github.com/timgit/pg-boss> · graphile-worker: <https://github.com/graphile/worker> · Procrastinate: <https://github.com/procrastinate-org/procrastinate> · River: <https://github.com/riverqueue/river>
- AWS KMS — envelope encryption: <https://docs.aws.amazon.com/kms/latest/developerguide/kms-cryptography.html#enveloping>
