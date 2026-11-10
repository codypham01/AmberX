# 04 — Hướng dẫn dựng Postgres cho AmberX (dùng chung mọi nhà cung cấp)

Mọi thứ trong file này chạy giống nhau trên Neon, Supabase, RDS, Aurora, Azure, PlanetScale, cloud Việt Nam hay máy tự host. Phần khác nhau giữa các nhà cung cấp (tạo project, connection string, pooler, backup) nằm trong file riêng của từng nhà cung cấp.

**Nguyên tắc xuyên suốt:** invariant nào spec gọi là "must" thì DB tự chặn, không trông vào code ứng dụng nhớ kiểm tra.

> Các đoạn SQL dưới đây là **mẫu tham chiếu**, viết bám [02-data-model-spec](../../02-BA-Specification/02-data-model-spec.md) — chưa phải migration chạy thật. Khi code, chuyển thành file migration và chạy thử trên DB dev trước.

---

## 1. Phiên bản và extension

| Hạng mục | Khuyến nghị | Ghi chú |
|---|---|---|
| Phiên bản Postgres | **17** (hoặc 18 nếu mọi môi trường đều có) | Giữ dev, staging, production cùng major version. PG 18 có sẵn `uuidv7()` — ID theo thời gian, index gọn hơn `gen_random_uuid()` |
| `vector` (pgvector) | Bắt buộc | Semantic search — [§8](#8-vector-search-với-pgvector) |
| `pgcrypto` | Tuỳ chọn | Chỉ dùng cho `digest()`/checksum. **Không** dùng để mã hoá PII — xem [§5](#5-identity-store-c1-và-mã-hoá) |
| `pg_stat_statements` | Nên có | Tìm truy vấn chậm. Hầu hết nhà cung cấp bật sẵn |
| `pg_partman` | Để sau | Chỉ khi cần partition — [§9](#9-retention-và-xoá-dữ-liệu) |

```sql
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;
```

## 2. Schema và role

### 2.1 Bốn schema tương ứng các lớp dữ liệu

| Schema | Chứa | Lớp | Ai được vào |
|---|---|---|---|
| `app` | Requisition, criteria, candidate (hồ sơ nghề nghiệp), AI analysis, score, decision, pipeline, job queue | C2, C3 | `amberx_app`, `amberx_ai_worker` (hạn chế) |
| `identity` | Danh tính ứng viên đã mã hoá, khoá dữ liệu | **C1** | **Chỉ** `amberx_identity` |
| `audit` | `audit_entry`, `privacy_processing_record` | C4 | `amberx_app` chỉ INSERT + SELECT |
| `public` | Không dùng | — | Thu hồi quyền mặc định |

### 2.2 Role — mỗi đường truy cập một role

```sql
-- Chạy một lần bằng tài khoản quản trị của nhà cung cấp (vd neondb_owner, postgres).
-- Đặt mật khẩu qua console / secret manager — KHÔNG ghi mật khẩu vào file migration.

CREATE ROLE amberx_migrator  LOGIN;   -- sở hữu mọi object; chỉ CI migration dùng
CREATE ROLE amberx_app       LOGIN;   -- API + worker thường; luôn chịu RLS
CREATE ROLE amberx_ai_worker LOGIN;   -- đường xử lý AI; không bao giờ đọc được identity (SPEC-PRIV-001)
CREATE ROLE amberx_identity  LOGIN;   -- service danh tính; role duy nhất vào được schema identity
CREATE ROLE amberx_retention LOGIN;   -- job retention/erasure

CREATE SCHEMA app      AUTHORIZATION amberx_migrator;
CREATE SCHEMA identity AUTHORIZATION amberx_migrator;
CREATE SCHEMA audit    AUTHORIZATION amberx_migrator;

REVOKE ALL ON SCHEMA public FROM PUBLIC;

GRANT USAGE ON SCHEMA app   TO amberx_app, amberx_ai_worker, amberx_retention;
GRANT USAGE ON SCHEMA audit TO amberx_app, amberx_ai_worker, amberx_retention;
GRANT USAGE ON SCHEMA identity TO amberx_identity, amberx_retention;
-- amberx_app và amberx_ai_worker KHÔNG có USAGE trên identity:
-- một câu SELECT nhầm vào identity sẽ lỗi quyền, không phải trả về dữ liệu.
```

**Không dùng `ALTER DEFAULT PRIVILEGES` để cấp `UPDATE`/`DELETE` tràn lan.** Mỗi migration tạo bảng thì cấp quyền cho bảng đó một cách tường minh — nhiều bảng của AmberX có quy tắc riêng (append-only, cột bất biến), cấp mặc định sẽ vô hiệu hoá chúng.

### 2.3 Map role vào kiến trúc

| Thành phần ([01 §2](../../02-BA-Specification/01-functional-architecture-overview.md)) | Role DB |
|---|---|
| API, Document Intake, Scoring Engine, Decision & Audit, Batch Orchestrator | `amberx_app` |
| Claude Connector, AI Response Validator | `amberx_ai_worker` — chỉ `SELECT` trên `ai_cv`, `requisition`, `criterion`; `INSERT` trên `ai_analysis` |
| Re-identification khi hiển thị, erasure | `amberx_identity` |
| Job retention hằng ngày | `amberx_retention` |
| CI migration | `amberx_migrator` |

## 3. Bảng thuộc tenant

Mẫu áp dụng cho **mọi** bảng chứa dữ liệu khách hàng (quy tắc T-1 → T-7 ở [01 §3](01-tenancy-and-user-models.md#3-thiết-kế-để-chạy-được-cả-bốn-ô)):
- có `organization_id uuid NOT NULL`
- khoá chính `(organization_id, <id>)`
- khoá ngoại luôn kèm `organization_id`
- enum lưu bằng `text` + `CHECK` (thêm/bớt giá trị dễ hơn kiểu `ENUM` của Postgres)

```sql
CREATE TABLE app.organization (
  organization_id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  name                     text NOT NULL,
  default_locale           text NOT NULL DEFAULT 'vi' CHECK (default_locale IN ('en','vi')),
  data_region              text NOT NULL,
  retention_days_candidate integer NOT NULL DEFAULT 365
                           CHECK (retention_days_candidate BETWEEN 30 AND 3650),
  created_at               timestamptz NOT NULL DEFAULT now()
);

-- "user" là từ khoá của SQL nên đặt tên app_user
CREATE TABLE app.app_user (
  organization_id uuid NOT NULL REFERENCES app.organization,
  user_id         uuid NOT NULL DEFAULT gen_random_uuid(),
  display_name    text NOT NULL,
  email           text NOT NULL,
  role            text NOT NULL CHECK (role IN ('recruiter','ta','hr','head_ta','admin')),
  status          text NOT NULL DEFAULT 'active' CHECK (status IN ('active','suspended','disabled')),
  last_login_at   timestamptz,
  PRIMARY KEY (organization_id, user_id),
  UNIQUE (organization_id, email)
);

CREATE TABLE app.location_reference (   -- dữ liệu tham chiếu dùng chung, không thuộc tenant: không RLS, amberx_app chỉ đọc
  location_id    text PRIMARY KEY,         -- 'VN-HCM'
  country_code   char(2) NOT NULL,
  admin_unit     text NOT NULL,            -- đơn vị cấp tỉnh hiện hành (Việt Nam sau 01/07/2025: 34 đơn vị)
  city_label_vi  text NOT NULL,
  city_label_en  text NOT NULL,
  macro_region   text,                     -- 'north' / 'central' / 'south'
  market         text,
  aliases        text[] NOT NULL DEFAULT '{}',
  legacy_units   jsonb NOT NULL DEFAULT '[]',   -- [{"name":"Bình Dương","valid_to":"2025-06-30"}]
  effective_from date,
  effective_to   date
);

CREATE TABLE app.requisition (
  organization_id  uuid NOT NULL REFERENCES app.organization,
  requisition_id   uuid NOT NULL DEFAULT gen_random_uuid(),
  owner_user_id    uuid NOT NULL,
  title            text NOT NULL,
  status           text NOT NULL DEFAULT 'draft'
                   CHECK (status IN ('draft','active','on_hold','closed')),
  criteria_version integer NOT NULL DEFAULT 1 CHECK (criteria_version >= 1),
  -- metadata đăng tuyển (spec 14 §4.3): ghi từ P0, không bổ sung ngược được
  location_id      text REFERENCES app.location_reference,   -- góc nhìn địa điểm job
  work_mode        text NOT NULL DEFAULT 'not_stated'
                   CHECK (work_mode IN ('onsite','hybrid','remote','not_stated')),
  posted_at        timestamptz,                               -- khác opened_at
  posting_channels text[] NOT NULL DEFAULT '{}',
  intake_completeness text NOT NULL DEFAULT 'unknown'
                   CHECK (intake_completeness IN ('all_applicants','pre_screened','unknown')),
  opened_at        timestamptz,
  closed_at        timestamptz,
  created_at       timestamptz NOT NULL DEFAULT now(),
  updated_at       timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (organization_id, requisition_id),
  FOREIGN KEY (organization_id, owner_user_id)
    REFERENCES app.app_user (organization_id, user_id)
);

CREATE TABLE app.criterion (
  organization_id   uuid NOT NULL,
  criterion_id      uuid NOT NULL DEFAULT gen_random_uuid(),
  requisition_id    uuid NOT NULL,
  criteria_version  integer NOT NULL,
  name              text NOT NULL,
  metric_type       text NOT NULL CHECK (metric_type IN ('experience','technical_skills','industry',
                      'education','certification','location','language','soft_skills','custom')),
  classification    text NOT NULL CHECK (classification IN ('mandatory','preferred','optional')),
  weight_pct        numeric(5,2) NOT NULL CHECK (weight_pct BETWEEN 0 AND 100),
  expected_value    jsonb,
  evidence_required boolean NOT NULL DEFAULT false,
  display_order     integer NOT NULL,
  PRIMARY KEY (organization_id, criterion_id),
  FOREIGN KEY (organization_id, requisition_id)
    REFERENCES app.requisition (organization_id, requisition_id)
);
CREATE INDEX criterion_by_version ON app.criterion (organization_id, requisition_id, criteria_version);

CREATE TABLE app.candidate (
  organization_id      uuid NOT NULL REFERENCES app.organization,
  candidate_id         uuid NOT NULL DEFAULT gen_random_uuid(),
  candidate_code       text NOT NULL,        -- 'CAND-000123' để hiển thị, duy nhất trong tổ chức
  professional_profile jsonb NOT NULL,
  location_id          text REFERENCES app.location_reference,  -- góc nhìn nơi ở ứng viên; chỉ cấp thành phố, không bao giờ là quê quán
  relocation_willingness text NOT NULL DEFAULT 'not_stated'
                       CHECK (relocation_willingness IN ('yes','no','conditional','not_stated')),  -- chỉ cv_explicit, không suy luận
  field_conflicts      jsonb NOT NULL DEFAULT '[]',
  dedup_status         text NOT NULL DEFAULT 'unreviewed'
                       CHECK (dedup_status IN ('unreviewed','merged','kept_separate')),
  last_activity_at     timestamptz NOT NULL DEFAULT now(),   -- mốc tính retention
  created_at           timestamptz NOT NULL DEFAULT now(),
  updated_at           timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (organization_id, candidate_id),
  UNIQUE (organization_id, candidate_code)
);
```

**Khác biệt có chủ đích so với spec:** `candidate` **không** giữ `identity_ref`. Danh tính được tra theo `(organization_id, candidate_id)` từ phía schema `identity`. Như vậy schema `app` không chứa bất kỳ con trỏ nào vào C1 — role `amberx_app` không có gì để lần theo.

### 3.1 Mã hiển thị `CAND-000123` theo từng tổ chức

```sql
CREATE TABLE app.org_counter (
  organization_id uuid NOT NULL REFERENCES app.organization,
  counter_name    text NOT NULL,
  value           bigint NOT NULL DEFAULT 0,
  PRIMARY KEY (organization_id, counter_name)
);

-- Lấy số tiếp theo — UPDATE khoá dòng nên an toàn khi nhiều worker chạy song song
UPDATE app.org_counter
SET value = value + 1
WHERE organization_id = app.current_org() AND counter_name = 'candidate'
RETURNING 'CAND-' || lpad(value::text, 6, '0') AS candidate_code;
```

Không dùng `SEQUENCE` toàn cục: nó làm lộ tổng số ứng viên của mọi khách qua dãy số, và không tách được khi chuyển tenant sang silo.

## 4. Invariant do DB tự chặn

### 4.1 `INV-CRIT-01` — tổng trọng số của một version = 100

Constraint trigger **deferrable**: kiểm ở cuối transaction, nên có thể sửa nhiều criterion trong cùng một lần lưu mà không bị chặn giữa chừng.

```sql
CREATE FUNCTION app.enforce_weight_sum() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
  r     app.criterion;
  total numeric;
BEGIN
  IF TG_OP = 'DELETE' THEN r := OLD; ELSE r := NEW; END IF;

  SELECT COALESCE(SUM(weight_pct), 0) INTO total
  FROM app.criterion
  WHERE organization_id  = r.organization_id
    AND requisition_id   = r.requisition_id
    AND criteria_version = r.criteria_version;

  -- total = 0 nghĩa là cả version đã bị xoá; còn lại phải đúng 100
  IF total <> 0 AND total <> 100 THEN
    RAISE EXCEPTION 'INV-CRIT-01: criteria_version % of requisition % sums to %',
      r.criteria_version, r.requisition_id, total
      USING ERRCODE = 'check_violation';
  END IF;
  RETURN NULL;
END $$;

CREATE CONSTRAINT TRIGGER criterion_weight_sum
  AFTER INSERT OR UPDATE OR DELETE ON app.criterion
  DEFERRABLE INITIALLY DEFERRED
  FOR EACH ROW EXECUTE FUNCTION app.enforce_weight_sum();
```

Hai lưu ý:
- **Version là bất biến.** Đổi cấu hình = `INSERT` bộ criterion mới với `criteria_version + 1`, không `UPDATE` version cũ (spec §8 của [03](../../02-BA-Specification/03-scoring-and-weighting-engine-spec.md)). Không cấp `UPDATE (criteria_version, requisition_id)` cho app.
- **Hai người sửa cùng lúc** (P1.5): mở transaction bằng `SELECT … FROM app.requisition WHERE … FOR UPDATE` để xếp hàng các lần lưu cấu hình của cùng requisition.

### 4.2 `INV-SCORE-01` — `overall_score` không bao giờ bị ghi đè

Dùng quyền theo cột: app chỉ được sửa `override` và `is_stale`, không có quyền sửa điểm.

```sql
CREATE TABLE app.match_score (
  organization_id           uuid NOT NULL,
  match_score_id            uuid NOT NULL DEFAULT gen_random_uuid(),
  requisition_id            uuid NOT NULL,
  candidate_id              uuid NOT NULL,
  criteria_version          integer NOT NULL,
  scoring_template_snapshot jsonb NOT NULL,
  overall_score             numeric(5,2) NOT NULL CHECK (overall_score BETWEEN 0 AND 100),
  band                      text NOT NULL CHECK (band IN ('excellent','strong','good','moderate','low')),
  mandatory_status          text NOT NULL CHECK (mandatory_status IN
                              ('passed','failed_hard','failed_penalty','warning','unknown')),
  confidence_score          numeric(5,2) NOT NULL CHECK (confidence_score BETWEEN 0 AND 100),
  evidence_coverage_pct     numeric(5,2) NOT NULL CHECK (evidence_coverage_pct BETWEEN 0 AND 100),
  is_stale                  boolean NOT NULL DEFAULT false,
  ai_analysis_id            uuid NOT NULL,
  engine_version            text NOT NULL,
  override                  jsonb,       -- {value, reason, user_id, timestamp}
  computed_at               timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (organization_id, match_score_id),
  UNIQUE (organization_id, requisition_id, candidate_id, criteria_version),
  FOREIGN KEY (organization_id, requisition_id) REFERENCES app.requisition (organization_id, requisition_id),
  FOREIGN KEY (organization_id, candidate_id)   REFERENCES app.candidate   (organization_id, candidate_id)
);

GRANT SELECT, INSERT              ON app.match_score TO amberx_app;
GRANT UPDATE (override, is_stale) ON app.match_score TO amberx_app;
```

Tính lại điểm theo version mới = dòng mới (khoá duy nhất có `criteria_version`), nên không có lý do hợp lệ nào để `UPDATE overall_score`.

### 4.3 Bảng append-only: `pipeline_event`

`INV-PIPE-01`: chỉ thêm, sửa sai = event mới có `metadata.corrects_event_id`. Ngoại lệ duy nhất do spec cho phép: job retention thay `candidate_id` bằng mã thay thế không đảo ngược được ([02 §10](../../02-BA-Specification/02-data-model-spec.md)).

```sql
CREATE TABLE app.pipeline_event (
  organization_id     uuid NOT NULL,
  pipeline_event_id   uuid NOT NULL DEFAULT gen_random_uuid(),
  requisition_id      uuid NOT NULL,
  candidate_id        uuid NOT NULL,   -- cố ý KHÔNG có FK tới candidate: phải sống sót sau erasure
  stage               text NOT NULL CHECK (stage IN ('cv_received','screened','shortlisted',
                        'interviewed','offered','accepted','onboarded','rejected','withdrawn')),
  occurred_at         timestamptz NOT NULL,
  recorded_at         timestamptz NOT NULL DEFAULT now(),
  recorded_by_user_id uuid,
  source              text NOT NULL CHECK (source IN ('system','manual','ats_import')),
  external_ref        text,
  metadata            jsonb,
  PRIMARY KEY (organization_id, pipeline_event_id),
  FOREIGN KEY (organization_id, requisition_id) REFERENCES app.requisition (organization_id, requisition_id)
);

GRANT SELECT, INSERT ON app.pipeline_event TO amberx_app;
GRANT UPDATE (candidate_id) ON app.pipeline_event TO amberx_retention;  -- chỉ để ẩn danh hoá
```

## 5. Identity store (C1) và mã hoá

### 5.1 Mã hoá ở ứng dụng, không mã hoá bằng SQL

`pgp_sym_encrypt(data, key)` của pgcrypto nhận khoá **trong câu SQL** — khoá sẽ lọt vào log truy vấn, `pg_stat_statements` và công cụ "query insights" của nhà cung cấp. Vi phạm `K-3` ("application code never handles raw key material" ở mức hạ tầng log) và `PRO-5`.

Dùng **envelope encryption** ở tầng ứng dụng:

```text
KMS (AWS KMS / GCP KMS / Azure Key Vault)
  └── KEK — khoá chủ, không bao giờ rời KMS
        │  wrap / unwrap
        ▼
      DEK — một khoá riêng cho MỖI ứng viên (AES-256-GCM)
        │  lưu ở dạng đã wrap trong identity.data_key
        ▼
      Mã hoá: các trường C1 trong identity.candidate_identity
              + file CV gốc trước khi upload lên object storage
```

**Vì sao mỗi ứng viên một DEK:** erasure một ứng viên = huỷ DEK của họ → mọi bản sao dữ liệu đã mã hoá bằng DEK đó (trong DB, trong object storage, trong file export đã lỡ ra ngoài) đều không đọc được nữa. Đây chính là "cryptographic erasure" mà `K-2` và [02 §10](../../02-BA-Specification/02-data-model-spec.md) yêu cầu.

### 5.2 Bảng

```sql
CREATE TABLE identity.data_key (
  organization_id uuid NOT NULL,
  key_id          uuid NOT NULL DEFAULT gen_random_uuid(),
  candidate_id    uuid NOT NULL,
  wrapped_dek     bytea,               -- NULL sau khi huỷ khoá
  kms_key_ref     text NOT NULL,       -- ID/ARN của KEK
  created_at      timestamptz NOT NULL DEFAULT now(),
  destroyed_at    timestamptz,
  PRIMARY KEY (organization_id, key_id),
  UNIQUE (organization_id, candidate_id),
  CHECK ((wrapped_dek IS NULL) = (destroyed_at IS NOT NULL))
);

CREATE TABLE identity.candidate_identity (
  organization_id    uuid NOT NULL,
  identity_id        uuid NOT NULL DEFAULT gen_random_uuid(),
  candidate_id       uuid NOT NULL,
  key_id             uuid NOT NULL,
  full_name_enc      bytea NOT NULL,
  contact_enc        bytea,
  address_enc        bytea,
  social_urls_enc    bytea,
  dob_enc            bytea,
  government_ids_enc bytea,
  photo_ref          jsonb,
  created_at         timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (organization_id, identity_id),
  UNIQUE (organization_id, candidate_id),
  FOREIGN KEY (organization_id, key_id)       REFERENCES identity.data_key (organization_id, key_id),
  FOREIGN KEY (organization_id, candidate_id) REFERENCES app.candidate (organization_id, candidate_id)
);

GRANT SELECT, INSERT, DELETE ON identity.candidate_identity TO amberx_identity, amberx_retention;
GRANT SELECT, INSERT         ON identity.data_key           TO amberx_identity;
GRANT SELECT, UPDATE (wrapped_dek, destroyed_at) ON identity.data_key TO amberx_retention;
```

### 5.3 Hạn chế cần biết: backup vẫn giữ DEK đã wrap

Backup của DB chứa cả `wrapped_dek`. Nếu khôi phục một backup cũ trong khi KEK còn sống, dữ liệu đã xoá đọc lại được. Hai cách xử lý, chọn một và **ghi vào chính sách backup** (`RET-2` yêu cầu erasure "including backups per the documented backup-expiry policy"):

| Cách | Làm gì | Đánh đổi |
|---|---|---|
| **Giới hạn thời gian giữ backup** (khuyến nghị P0) | Backup/PITR giữ tối đa N ngày (vd 7–30). Erasure được coi là hoàn tất khi backup cuối cùng chứa dữ liệu đó hết hạn | Đơn giản; phải công bố N ngày trong completion record |
| **Tách kho khoá khỏi DB** | `data_key` nằm ở một store riêng có chính sách backup ngắn hơn hẳn DB | Phức tạp hơn; đáng làm khi có khách enterprise yêu cầu |

### 5.4 Khi nào tách identity store ra instance riêng

Ở P0: **cùng DB, khác schema, khác role** là đủ đáp ứng `K-2` (khoá riêng là DEK/KEK, không phải instance riêng). Tách instance khi:
- khách yêu cầu dữ liệu danh tính nằm ở Việt Nam trong khi phần còn lại ở Singapore ([60](60-compliance-and-data-residency.md)), hoặc
- cần chứng minh cách ly vật lý trong hợp đồng.

Vì code chỉ truy cập identity qua `amberx_identity` với connection string riêng (`IDENTITY_DATABASE_URL`), tách ra instance khác chỉ là đổi biến môi trường. Riêng khoá ngoại `identity.candidate_identity → app.candidate` sẽ phải bỏ khi tách (không có FK xuyên DB) — thay bằng kiểm tra trong service.

## 6. Audit append-only

`INV-AUDIT-01`: không bao giờ sửa, không bao giờ xoá. Chặn bằng **cả quyền lẫn trigger** — quyền chặn app, trigger chặn cả người có quyền cao hơn lỡ tay.

```sql
CREATE TABLE audit.audit_entry (
  organization_id uuid NOT NULL,
  audit_id        uuid NOT NULL DEFAULT gen_random_uuid(),
  actor_user_id   uuid,
  actor_system    text,
  event_type      text NOT NULL,
  subject_type    text NOT NULL,
  subject_id      text NOT NULL,
  before_value    jsonb,        -- chỉ dạng không có PII (AU-3)
  after_value     jsonb,
  context         jsonb NOT NULL DEFAULT '{}',
  occurred_at     timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (organization_id, audit_id),
  CHECK (actor_user_id IS NOT NULL OR actor_system IS NOT NULL)
);

GRANT SELECT, INSERT ON audit.audit_entry TO amberx_app, amberx_ai_worker, amberx_retention;

CREATE FUNCTION audit.reject_mutation() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION 'INV-AUDIT-01: % on %.% is not allowed (append-only)',
    TG_OP, TG_TABLE_SCHEMA, TG_TABLE_NAME;
END $$;

CREATE TRIGGER audit_entry_no_update_delete
  BEFORE UPDATE OR DELETE ON audit.audit_entry
  FOR EACH ROW EXECUTE FUNCTION audit.reject_mutation();

-- TRUNCATE không kích hoạt trigger theo dòng — cần trigger theo câu lệnh
CREATE TRIGGER audit_entry_no_truncate
  BEFORE TRUNCATE ON audit.audit_entry
  FOR EACH STATEMENT EXECUTE FUNCTION audit.reject_mutation();
```

Áp dụng y hệt cho `audit.privacy_processing_record`.

**Lưu trữ dài hạn:** khi audit cũ cần chuyển sang kho rẻ hơn, xuất ra object storage (Parquet/JSONL, có checksum) rồi mới gỡ khỏi DB bằng một thao tác bảo trì có ghi audit — không phải `DELETE` từ app. Khi bảng audit đủ lớn để cần việc này, partition theo tháng rồi `DETACH PARTITION` là cách sạch nhất.

**Tuỳ chọn (P1+): chống giả mạo bằng chuỗi hash** — mỗi dòng lưu `hash(dòng trước ‖ nội dung dòng này)`, sửa một dòng cũ sẽ làm gãy chuỗi. Hữu ích khi khách yêu cầu chứng minh audit không bị sửa.

## 7. Row-Level Security

### 7.1 Tenant context

```sql
-- Không truyền missing_ok: nếu quên set context, truy vấn LỖI thay vì trả về rỗng.
-- Lỗi thì phát hiện ngay; rỗng thì trông như "không có dữ liệu".
CREATE FUNCTION app.current_org() RETURNS uuid
LANGUAGE sql STABLE AS $$
  SELECT current_setting('app.current_org_id')::uuid
$$;
```

Mỗi transaction của app:

```sql
BEGIN;
SELECT set_config('app.current_org_id', '6f1c…-org-uuid', true);  -- true = chỉ trong transaction này
-- … các truy vấn …
COMMIT;
```

Tham số `true` quan trọng: context chết cùng transaction, nên connection trả về pool không mang theo tenant của request trước. Đây là điều kiện để dùng được pooler kiểu transaction (Neon, Supabase Supavisor, PgBouncer).

### 7.2 Policy

```sql
ALTER TABLE app.requisition ENABLE ROW LEVEL SECURITY;
ALTER TABLE app.requisition FORCE  ROW LEVEL SECURITY;   -- áp dụng cả cho owner

CREATE POLICY tenant_isolation ON app.requisition
  USING      (organization_id = (SELECT app.current_org()))
  WITH CHECK (organization_id = (SELECT app.current_org()));
```

- Lặp lại cho **mọi** bảng trong `app`, `identity`, `audit`. Viết một migration kiểm tra: bảng nào có cột `organization_id` mà chưa bật RLS thì fail CI.
- `(SELECT app.current_org())` thay vì gọi thẳng: planner tính một lần cho cả truy vấn thay vì từng dòng.
- `WITH CHECK` chặn ghi dữ liệu mang `organization_id` của tổ chức khác.

### 7.3 Phân quyền trong tổ chức (P1.5 — chưa cần ở P0)

Khi có nhiều người dùng, thêm policy **RESTRICTIVE** (kết hợp bằng AND với policy tenant) cho `AC-2`:

```sql
CREATE POLICY recruiter_sees_own ON app.requisition AS RESTRICTIVE
  USING (
    current_setting('app.current_role') <> 'recruiter'
    OR owner_user_id = current_setting('app.current_user_id')::uuid
  );
```

App set thêm `app.current_role`, `app.current_user_id` cùng lúc với `app.current_org_id`. Ở P0 không tạo policy này — một tài khoản `admin` không cần. Thêm sau không đụng tới schema.

### 7.4 Những chỗ RLS bị vượt qua mà không báo

| Chỗ | Vì sao | Cách xử lý |
|---|---|---|
| **View thường** | View chạy với quyền của owner → bỏ qua RLS của người gọi | `CREATE VIEW … WITH (security_invoker = true)` (PG 15+) |
| **Materialized view** | Không hỗ trợ RLS; refresh bằng quyền owner → chứa dữ liệu mọi tenant | Không dùng cho dữ liệu theo tenant; dùng bảng aggregate có `organization_id` + RLS ([§10](#10-analytics-store)) |
| **Hàm `SECURITY DEFINER`** | Chạy với quyền owner | Tránh; nếu bắt buộc, tự lọc `organization_id` bên trong và `SET search_path` cố định |
| **Role có `BYPASSRLS` hoặc superuser** | Bỏ qua mọi policy | App không bao giờ kết nối bằng các role này |
| **Kiểm tra khoá ngoại** | FK check bỏ qua RLS (theo thiết kế của Postgres) | Không phải lỗ hổng rò đọc, nhưng là lý do FK phải có `organization_id` (quy tắc T-2) |

### 7.5 Test cách ly — chạy trong CI

```sql
-- Chuẩn bị: hai tổ chức A, B, mỗi bên có requisition
SET ROLE amberx_app;

BEGIN;
SELECT set_config('app.current_org_id', :'org_a', true);
SELECT count(*) FROM app.requisition WHERE organization_id = :'org_b';   -- mong đợi: 0
INSERT INTO app.requisition (organization_id, owner_user_id, title)
VALUES (:'org_b', :'user_b', 'cross-tenant write');                      -- mong đợi: LỖI (WITH CHECK)
ROLLBACK;

BEGIN;
SELECT count(*) FROM app.requisition;                                    -- mong đợi: LỖI (chưa set context)
ROLLBACK;
```

## 8. Vector search với pgvector

### 8.1 Đặt embedding ở đâu

Trên `app.ai_cv` — **không** trên `candidate`:
- embedding phải được tính từ **bản đã ẩn danh** (`ai_cv.content`), không phải CV gốc, nếu không vector sẽ mã hoá cả PII;
- xoá `ai_cv` theo retention/erasure thì embedding đi theo, không phải nhớ xoá riêng.

```sql
ALTER TABLE app.ai_cv ADD COLUMN embedding vector(1024);   -- số chiều = số chiều của model embedding

CREATE INDEX ai_cv_embedding_hnsw ON app.ai_cv
  USING hnsw (embedding vector_cosine_ops);
```

### 8.2 Truy vấn trong một tenant

```sql
BEGIN;
SELECT set_config('app.current_org_id', :'org_id', true);
SET LOCAL hnsw.ef_search = 100;
SET LOCAL hnsw.iterative_scan = relaxed_order;   -- pgvector ≥ 0.8

SELECT candidate_id, embedding <=> :'jd_embedding' AS distance
FROM app.ai_cv
ORDER BY embedding <=> :'jd_embedding'
LIMIT 20;
COMMIT;
```

- RLS tự thêm điều kiện `organization_id` — tìm kiếm tương tự **không bao giờ** trả về ứng viên của tổ chức khác. Đây là cách đáp ứng mặc định "DB cô lập theo tenant" ở [`05-Product-Strategy/01` §5](../../05-Product-Strategy/01-own-data-asset-and-vector-search.md).
- Index HNSW là chung cho mọi tenant; khi có điều kiện lọc, HNSW có thể trả thiếu kết quả. `iterative_scan` (pgvector 0.8+) quét tiếp cho tới khi đủ `LIMIT`. Kiểm tra phiên bản pgvector của nhà cung cấp: `SELECT extversion FROM pg_extension WHERE extname = 'vector';`
- Dùng `SET LOCAL` (không phải `SET`) để an toàn với pooler kiểu transaction.

### 8.3 Giới hạn cần biết

| Giới hạn | Giá trị |
|---|---|
| Số chiều tối đa có index HNSW với kiểu `vector` | 2.000 |
| Với kiểu `halfvec` (float16) | 4.000 |
| Toán tử | `<=>` cosine · `<->` L2 · `<#>` inner product (âm) |

Chọn model embedding và giữ nó đi qua Privacy Gate: [30-vector-search-options.md](30-vector-search-options.md).

## 9. Retention và xoá dữ liệu

### 9.1 Job retention hằng ngày

Chạy bằng `amberx_retention`, **lặp qua từng tổ chức và set tenant context cho mỗi tổ chức** — RLS vẫn áp dụng, không cần role bỏ qua RLS.

> **Quan trọng — luật mới:** theo điều khoản tuyển dụng của Luật BVDLCN 2025, dữ liệu ứng viên **không được tuyển** phải xoá trừ khi có thoả thuận. Vì vậy điều kiện "hết hạn" bên dưới phải kết hợp **sự kiện** (requisition đóng, ứng viên bị loại, consent bị rút) với bảng `candidate_consent` — `retention_days_candidate` chỉ là giới hạn trên. Chi tiết và SQL: [60 §4](60-compliance-and-data-residency.md#4-thay-đổi-đề-xuất-cho-data-model).

```text
cho mỗi organization:
  set_config('app.current_org_id', org.organization_id, true)
  ứng viên hết hạn = candidate có last_activity_at < now() - org.retention_days_candidate
  cho mỗi ứng viên hết hạn → chạy thủ tục erasure (dưới đây)
```

Thủ tục erasure (dùng chung cho retention và yêu cầu xoá của ứng viên — `RET-2`), trong **một transaction** cho mỗi ứng viên:

| Bước | Thao tác | Dữ liệu |
|---|---|---|
| 1 | `UPDATE identity.data_key SET wrapped_dek = NULL, destroyed_at = now()` | Huỷ DEK → mọi bản mã hoá của ứng viên này thành rác |
| 2 | `DELETE FROM identity.candidate_identity` | C1 |
| 3 | `DELETE` `score_breakdown_item`, `match_score`, `ai_analysis`, `ai_cv`, `raw_candidate`, `candidate_decision` | C2, C3 |
| 4 | `UPDATE app.pipeline_event SET candidate_id = <một UUID mới cho ứng viên này>` | Giữ số liệu phễu, cắt liên kết với người |
| 5 | Xoá (hoặc giữ ở dạng aggregate) `candidate` | C2 |
| 6 | Xếp lịch xoá file ở object storage (lifecycle hoặc job) | File gốc (đã vô dụng từ bước 1) |
| 7 | `INSERT audit.audit_entry` event `candidate_deleted` | C4 — không chứa giá trị PII |

Bước 4 dùng **cùng một** UUID thay thế cho mọi event của ứng viên đó, để phễu vẫn đếm đúng "một người đi qua N giai đoạn".

### 9.2 Có cần partition không

**Ở P0: không.** `DELETE` rồi để autovacuum thu hồi chỗ trống là đủ — bảng sẽ không phình tiếp, dung lượng đứng yên ở mức retention (xem ước lượng ở [00 §4.3](00-amberx-data-requirements.md#43-với-cách-dùng-single-user)).

**Cách nói trước đây cần sửa lại:** "partition theo tháng rồi `DROP PARTITION` khi hết hạn" chỉ đúng khi *mọi dòng trong một partition hết hạn cùng lúc*. Điều đó đúng ở DB silo (một tổ chức, một mức retention), nhưng **sai ở DB pool** khi tổ chức A giữ 180 ngày còn tổ chức B giữ 365 ngày — partition tháng 3 vẫn còn dữ liệu của B chưa được xoá.

Khi nào và làm thế nào:

| Tình huống | Cách |
|---|---|
| Bảng < vài triệu dòng | Không partition. `DELETE` + autovacuum |
| DB silo (một tổ chức), bảng lớn | Partition `RANGE (created_at)` theo tháng, `DROP PARTITION` khi hết hạn |
| DB pool, bảng lớn | Gom retention thành vài lớp cố định (vd 180 / 365 ngày) rồi partition `LIST (retention_class)` + `RANGE (created_at)`; hoặc tiếp tục `DELETE` theo lô nhỏ |
| Muốn trả dung lượng về cho nhà cung cấp sau đợt xoá lớn | `pg_repack` nếu nhà cung cấp hỗ trợ; tránh `VACUUM FULL` trên bảng đang dùng (khoá bảng) |

Chuẩn bị ngay từ đầu (rẻ): mọi bảng lớn có `created_at timestamptz NOT NULL`; bảng lớn tránh bị bảng khác trỏ khoá ngoại vào (partition làm FK trỏ vào phức tạp hơn).

## 10. Analytics store

Ở P0 **không tách** kho analytics. Dùng trong cùng DB:

| Nhu cầu | Cách | Lưu ý tenant |
|---|---|---|
| Truy vấn funnel, conversion trên dữ liệu nhỏ | View thường `WITH (security_invoker = true)` | RLS áp dụng qua view |
| Dashboard cần nhanh | Bảng aggregate `app.metric_daily (organization_id, day, metric, value)` do job cập nhật | Bảng có `organization_id` + RLS như mọi bảng khác |
| **Không dùng** | Materialized view cho dữ liệu theo tenant | Không có RLS ([§7.4](#74-những-chỗ-rls-bị-vượt-qua-mà-không-báo)) |

Tách sang kho riêng (ClickHouse, BigQuery, DuckDB trên file Parquet…) chỉ khi truy vấn analytics bắt đầu làm chậm luồng screening. Khi tách, `INV-IDENT-01` vẫn áp dụng: không cột nào của `identity` được đi sang.

### 10.1 Bảng cho nguồn ứng viên, hiệu quả JD & tín hiệu CV (spec 14, 15)

Không thêm kho mới: thêm ba bảng tenant và các dòng aggregate trong `app.metric_daily`. Chỉ số nguồn ứng viên và tín hiệu CV là SQL thuần trên `candidate.location_id`, `cv_signal_snapshot`, `match_score` và `pipeline_event`, không gọi AI.

```sql
CREATE TABLE app.jd_feature_snapshot (
  organization_id   uuid NOT NULL,
  jd_feature_snapshot_id uuid NOT NULL DEFAULT gen_random_uuid(),
  jd_document_id    uuid NOT NULL,
  version           integer NOT NULL,
  feature_extractor_version text NOT NULL,
  features          jsonb NOT NULL,      -- word_count, mandatory_requirement_count, salary_disclosed, ...
  jd_check_results  jsonb NOT NULL DEFAULT '[]',  -- [{check_id, severity, acknowledged, acknowledged_reason}]
  computed_at       timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (organization_id, jd_feature_snapshot_id),
  UNIQUE (organization_id, jd_document_id, version)
);

CREATE TABLE app.market_benchmark (    -- admin nhập tay, không crawl, không join vào chỉ số nội bộ
  organization_id uuid NOT NULL REFERENCES app.organization,
  benchmark_id    uuid NOT NULL DEFAULT gen_random_uuid(),
  metric          text NOT NULL,
  dimensions      jsonb NOT NULL DEFAULT '{}',
  value           numeric NOT NULL,
  unit            text,
  period          text NOT NULL,
  source_name     text NOT NULL,
  source_url      text,
  reliability     text NOT NULL CHECK (reliability IN ('platform_data','survey','secondary')),
  retrieved_at    date NOT NULL,
  curated_by      uuid NOT NULL,
  PRIMARY KEY (organization_id, benchmark_id)
);

CREATE TABLE app.cv_signal_snapshot (  -- spec 15 §4.1; ghi lúc chấm điểm; code chấm điểm không bao giờ đọc
  organization_id  uuid NOT NULL,
  cv_signal_snapshot_id uuid NOT NULL DEFAULT gen_random_uuid(),
  candidate_id     uuid NOT NULL,
  requisition_id   uuid NOT NULL,
  match_score_id   uuid NOT NULL,
  signal_extractor_version text NOT NULL,
  signals          jsonb NOT NULL,      -- tín hiệu nội dung + trình bày
  proxy_signals    jsonb NOT NULL DEFAULT '{}',  -- khoảng trống, có ảnh, hạng công ty/trường
  computed_at      timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (organization_id, cv_signal_snapshot_id),
  UNIQUE (organization_id, match_score_id),
  FOREIGN KEY (organization_id, candidate_id) REFERENCES app.candidate (organization_id, candidate_id) ON DELETE CASCADE
);
REVOKE SELECT (proxy_signals) ON app.cv_signal_snapshot FROM amberx_app;  -- view công bằng đọc qua role riêng
```

`cv_signal_snapshot` (spec 15) theo cùng mẫu: mỗi `match_score` một dòng, xoá theo ứng viên (`ON DELETE CASCADE`). Cột `proxy_signals` không cho role ứng dụng thường đọc: chỉ cấp `SELECT` theo cột cho role của view công bằng. Lưu ý `REVOKE` theo cột chỉ có tác dụng khi quyền `SELECT` cấp bảng cho `amberx_app` được thay bằng quyền theo cột.

Cả ba có `organization_id` + RLS như mọi bảng tenant. Ở P0, `supply_configuration` chỉ cần một cột `jsonb` trên `app.organization`. Ô dưới `min_cell_size` (mặc định 5) bị ẩn ở tầng truy vấn, không chỉ ở UI.

## 11. Migration

| Khuyến nghị | Lý do |
|---|---|
| **Migration bằng file SQL thuần**, đánh số thứ tự | RLS policy, trigger, quyền theo cột, constraint trigger — ORM mô tả kém hoặc không mô tả được |
| Công cụ gọn: `dbmate`, `sqitch`, `Flyway`, `Atlas` | Chạy được với mọi Postgres, không gắn với ngôn ngữ |
| Dùng ORM (Drizzle, Prisma, SQLAlchemy) cho **truy vấn**, không cho **schema** | Nếu dùng ORM migrate, vẫn cần file SQL tay cho policy/trigger/grant |
| Chạy bằng `amberx_migrator` qua **kết nối trực tiếp**, không qua pooler | DDL và pooler kiểu transaction không hợp nhau |
| **Expand → migrate → contract** | `ENV-4`: thêm cột mới → deploy code đọc/ghi cả hai → backfill → bỏ cột cũ. Không đổi tên/xoá cột trong một bước |
| Mỗi migration kèm kiểm tra RLS (xem [§7.2](#72-policy)) | Bảng mới quên bật RLS là lỗi dễ mắc nhất khi thêm tính năng |

Khi có nhiều DB silo: migration runner đọc `tenant_directory` ([01 §4.1](01-tenancy-and-user-models.md#41-định-tuyến-tenant-khi-đã-có-hybrid)) và chạy lần lượt, ghi `schema_version` cho từng DB. Code phải chạy được với cả schema version N và N+1 trong lúc runner đang đi qua các DB.

## 12. Kết nối và connection pool

### 12.1 Biến môi trường

| Biến | Role | Đi qua pooler? | Dùng cho |
|---|---|---|---|
| `DATABASE_URL` | `amberx_app` | Có | API, worker thường |
| `AI_WORKER_DATABASE_URL` | `amberx_ai_worker` | Có | Claude Connector |
| `IDENTITY_DATABASE_URL` | `amberx_identity` | Có | Service danh tính |
| `RETENTION_DATABASE_URL` | `amberx_retention` | Không | Job retention (chạy lâu) |
| `MIGRATION_DATABASE_URL` | `amberx_migrator` | **Không** | CI migration |

Tách connection string theo role nghĩa là một bug trong Claude Connector **không thể** đọc identity, dù code có cố — nó không có credential. Đây là cách hiện thực `SPEC-PRIV-001` ("enforced by service boundary and data access policy, not by convention") ở tầng DB.

### 12.2 Pooler kiểu transaction — những gì không dùng được

| Không dùng được | Dùng thay |
|---|---|
| `SET` ở mức session | `SET LOCAL` / `set_config(…, true)` trong transaction |
| Advisory lock mức session | `pg_advisory_xact_lock()` (tự nhả khi transaction kết thúc) |
| `LISTEN` / `NOTIFY` lâu dài | Kết nối trực tiếp riêng cho listener |
| Temp table sống qua nhiều transaction | Bảng thường, hoặc làm trong một transaction |

Prepared statement: PgBouncer ≥ 1.21 hỗ trợ ở chế độ transaction; driver thường tự xử lý. Nếu gặp lỗi "prepared statement does not exist", tắt prepared statement ở driver cho kết nối qua pooler.

### 12.3 Helper tenant — TypeScript (`pg`)

```ts
import { Pool, type PoolClient } from "pg";

const pool = new Pool({ connectionString: process.env.DATABASE_URL });

export async function withTenant<T>(
  organizationId: string,
  fn: (client: PoolClient) => Promise<T>,
): Promise<T> {
  const client = await pool.connect();
  try {
    await client.query("BEGIN");
    await client.query("SELECT set_config('app.current_org_id', $1, true)", [organizationId]);
    const result = await fn(client);
    await client.query("COMMIT");
    return result;
  } catch (err) {
    await client.query("ROLLBACK");
    throw err;
  } finally {
    client.release();
  }
}
```

### 12.4 Helper tenant — Python (`psycopg` 3)

```python
import os
from contextlib import contextmanager
from psycopg_pool import ConnectionPool

pool = ConnectionPool(os.environ["DATABASE_URL"], open=True)

@contextmanager
def tenant_tx(organization_id: str):
    with pool.connection() as conn:
        with conn.transaction():
            conn.execute(
                "SELECT set_config('app.current_org_id', %s, true)", (organization_id,)
            )
            yield conn
```

Mọi truy vấn dữ liệu khách hàng đi qua `withTenant` / `tenant_tx`. Không export `pool` ra ngoài module — không có cách "tiện tay" để truy vấn không có tenant.

### 12.5 TLS

| Nhà cung cấp | Tham số |
|---|---|
| Neon | `sslmode=require&channel_binding=require` |
| Supabase | `sslmode=require` |
| RDS / Aurora / Azure / tự host có CA riêng | `sslmode=verify-full` + file CA của nhà cung cấp |

## 13. Backup và kiểm tra khôi phục

| Lớp | Làm gì | Vì sao |
|---|---|---|
| 1. PITR của nhà cung cấp | Bật và biết cửa sổ khôi phục (Neon free chỉ 6 giờ) | Khôi phục nhanh sau lỗi thao tác |
| 2. Logical backup độc lập | `pg_dump` hằng ngày, mã hoá, đẩy lên object storage ở **tài khoản khác** | Sống sót nếu mất tài khoản nhà cung cấp; cũng là đường thoát ([50](50-migration-and-exit-paths.md)) |
| 3. Diễn tập khôi phục | Mỗi tháng restore bản mới nhất vào DB tạm, chạy bộ test RLS + invariant | `OP-5`: "restore procedures … are tested". Backup chưa từng restore thử là backup chưa chắc dùng được |

```bash
pg_dump "$MIGRATION_DATABASE_URL" --format=custom --no-owner --file="amberx-$(date +%F).dump"
```

`pg_dump` phía client phải có major version ≥ server. Thời gian giữ backup phải khớp chính sách erasure ở [§5.3](#53-hạn-chế-cần-biết-backup-vẫn-giữ-dek-đã-wrap).

## 14. Checklist P0

- [ ] Postgres 17, region Singapore, extension `vector` đã bật
- [ ] Năm role, bốn schema, `public` đã thu hồi quyền
- [ ] Mọi bảng tenant có `organization_id`, khoá chính và khoá ngoại có tenant
- [ ] RLS bật + `FORCE` trên mọi bảng tenant; CI fail nếu thiếu
- [ ] Test cách ly tenant chạy trong CI (dù P0 chỉ có một tổ chức)
- [ ] `INV-CRIT-01` bằng constraint trigger; `overall_score` không có quyền UPDATE
- [ ] `audit_entry`, `privacy_processing_record` chặn UPDATE/DELETE/TRUNCATE
- [ ] Identity: schema riêng, role riêng, mã hoá ở app bằng DEK theo ứng viên, KEK trong KMS
- [ ] Embedding tính từ `ai_cv` (đã ẩn danh), lưu trên `ai_cv`
- [ ] Năm connection string theo role; migration qua kết nối trực tiếp
- [ ] Job retention đọc `retention_days_candidate` theo tổ chức
- [ ] `pg_dump` hằng ngày sang tài khoản khác + diễn tập restore hằng tháng
- [ ] Thời gian giữ backup ghi vào chính sách erasure

## 15. Nguồn

- PostgreSQL — Row Security Policies: <https://www.postgresql.org/docs/current/ddl-rowsecurity.html>
- PostgreSQL — `CREATE TRIGGER` (constraint trigger): <https://www.postgresql.org/docs/current/sql-createtrigger.html>
- PostgreSQL — `CREATE VIEW` (`security_invoker`): <https://www.postgresql.org/docs/current/sql-createview.html>
- pgvector — README (HNSW, iterative scan, giới hạn số chiều): <https://github.com/pgvector/pgvector>
- AWS Database Blog — Multi-tenant data isolation with PostgreSQL RLS: <https://aws.amazon.com/blogs/database/multi-tenant-data-isolation-with-postgresql-row-level-security>
