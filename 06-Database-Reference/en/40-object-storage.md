# 40 — Object storage (original CV/JD files)

**P0 recommendation:** **Cloudflare R2**, with original CV files **encrypted in the application** using each candidate's DEK before upload.

Per the estimates in [00 §4](00-amberx-data-requirements.md#4-size-estimates), object storage is usually the **heaviest** part of the data layer — many times larger than the database.

## 1. Requirements from the spec

| Requirement | Traces to |
|---|---|
| Private, no public access | `K-5` |
| Encryption at rest | `K-1`; original files are C1 → a separate key (`K-2`) |
| Immutable originals with checksums | [02 §3.4, §4.1](../../02-BA-Specification/02-data-model-spec.md) `file_ref`: "immutable" |
| Downloads via short-lived signed URLs tied to an authenticated session | `K-5` |
| Deletion by retention and on erasure requests | `RET-1`, `RET-2` |
| Separated by organisation | Rule T-9 ([01 §3](01-tenancy-and-user-models.md#3-designing-to-run-in-all-four-cells)) |

## 2. Comparison

| Option | Free | Storage price | Egress | Price status | Notes |
|---|---|---|---|---|---|
| **Cloudflare R2** | 10 GB-month, 1M Class A, 10M Class B | $0.015/GB-month (Standard); $0.01 (Infrequent Access) | **Free** | Verified 2026-09-11 | Class A $4.50/million, Class B $0.36/million. IA: $0.01/GB retrieval, 30-day minimum |
| **Supabase Storage** | 1 GB | Pro includes 100 GB, then $0.0213/GB | Supabase egress quota | Verified 2026-09-11 | Convenient if already on Supabase |
| **AWS S3** | New-account credits | ~$0.025/GB-month in Singapore | ~$0.09–0.12/GB to the internet | Reference only | Object Lock (enforced immutability), clear region commitment |
| **Backblaze B2** | 10 GB | ~$6/TB-month | Free up to ~3× stored volume | Reference only | Cheapest for large archives |
| **Garage / SeaweedFS** (self-hosted) | — | Disk cost | Your server provider's | — | S3-compatible; for when data must stay in Vietnam |
| ~~MinIO Community~~ | — | — | — | — | **Archived April 2026, no more security patches — don't use** |

### 2.1 Expected cost for AmberX on R2

| Scenario | Volume | ≈ / month |
|---|---:|---:|
| Single-user, 365-day retention | ~1.8 GB | **$0** (within the 10 GB free) |
| 20,000 CVs | ~10 GB | $0 |
| 200,000 CVs (multi-tenant) | ~100 GB | ~$1.35 (90 GB × $0.015) + operations |

Free egress means downloads, exports and backups to elsewhere never produce a surprise bill.

## 3. Key layout

```text
<bucket>/
└── org/{organization_id}/
    ├── raw/{raw_candidate_id}/{sha256}.enc         ← original CV, encrypted, never overwritten
    ├── text/{raw_candidate_id}/{sha256}.txt.enc    ← extracted text (C1: still contains PII)
    ├── jd/{jd_document_id}/v{version}/{sha256}.enc
    └── export/{export_id}.enc                      ← export files, short expiry
```

- `organization_id` first: deleting or moving a whole tenant = one prefix operation.
- `sha256` in the name: same content → same key; different content can't overwrite without a new name (supports immutability and checksum dedup — `duplicate_checksum` in the spec).
- Never put candidate names, emails or any PII into object keys or metadata.

## 4. File encryption vs signed URLs — a tension to know about

Two spec requirements pull in different directions:

| | App-side encryption with the candidate's DEK | Provider-side encryption only |
|---|---|---|
| Erasure by key destruction (`K-2`) | **Yes** — destroying the DEK turns every copy into noise, including copies in the provider's backups | No — you wait for actual deletion and for the provider's backups to expire |
| Provider can read the content | No | Yes (technically) |
| Download via presigned URL (`K-5`) | **Not usable** — the URL returns ciphertext the browser can't decrypt | Usable |

**Recommendation:** app-side encryption for C1 files (original CVs, extracted text) and **download through the server**:

```text
User clicks "Download original CV"
  → server checks permission (can_view_candidate_identity)
  → writes audit_entry BEFORE returning data          (AC-5)
  → fetches the object from R2, unwraps the DEK via KMS, decrypts
  → streams to the browser; the decrypted copy is never stored anywhere
```

This flow is actually stricter than a presigned URL (there is no URL to share), but it **differs from the wording of `K-5`** ("downloads use short-lived signed URLs"). The spec should clarify that "download through the server within an authenticated session" satisfies `K-5`. Presigned URLs remain fine for files without identity (anonymised reports).

## 5. Integrating R2

### 5.1 Buckets and credentials

- Create bucket `amberx-files` (and `amberx-backups` in a **different Cloudflare account** for database backups).
- Location hint: **Asia-Pacific**. R2 offers hard "jurisdictions" for the EU and FedRAMP; APAC is only a location hint — not a commitment that data stays in Singapore. If a customer needs a specific region commitment: S3 ap-southeast-1 or storage inside Vietnam.
- API tokens scoped to **one bucket**, Object Read & Write; separate tokens for the app and the backup job.

### 5.2 Upload and read (TypeScript)

```ts
import { S3Client, PutObjectCommand, GetObjectCommand } from "@aws-sdk/client-s3";

const r2 = new S3Client({
  region: "auto",
  endpoint: `https://${process.env.R2_ACCOUNT_ID}.r2.cloudflarestorage.com`,
  credentials: {
    accessKeyId: process.env.R2_ACCESS_KEY_ID!,
    secretAccessKey: process.env.R2_SECRET_ACCESS_KEY!,
  },
});

// encryptedBody: the original file, AES-256-GCM encrypted with the candidate's DEK
await r2.send(new PutObjectCommand({
  Bucket: "amberx-files",
  Key: `org/${orgId}/raw/${rawCandidateId}/${sha256}.enc`,
  Body: encryptedBody,
  ContentType: "application/octet-stream",
  IfNoneMatch: "*",            // refuse if the key already exists → never overwrite
}));

const obj = await r2.send(new GetObjectCommand({ Bucket: "amberx-files", Key: key }));
// → decrypt with the DEK, stream to the client (see §4)
```

`IfNoneMatch: "*"` (conditional write) is supported by S3; check R2 and your SDK version before relying on it. If unsupported: `HeadObject` before writing — and since the key contains the checksum, a duplicate write only rewrites identical content.

### 5.3 Python

```python
import boto3

r2 = boto3.client(
    "s3",
    endpoint_url=f"https://{R2_ACCOUNT_ID}.r2.cloudflarestorage.com",
    aws_access_key_id=R2_ACCESS_KEY_ID,
    aws_secret_access_key=R2_SECRET_ACCESS_KEY,
    region_name="auto",
)
r2.put_object(Bucket="amberx-files", Key=key, Body=encrypted_body, IfNoneMatch="*")
```

### 5.4 Deletion by retention

| Approach | For |
|---|---|
| **The erasure job deletes by key** (same logical transaction as the database — [04 §9.1](04-postgres-implementation-guide.md#91-daily-retention-job)) | CV files, text — retention differs by organisation, so one shared lifecycle rule can't be used |
| **Prefix lifecycle rules** | `org/*/export/` deleted after a few days; the backup bucket deleted after N days |

For files encrypted with a DEK, a physical deletion delayed by a few hours doesn't matter — the DEK was destroyed in step 1 of the erasure procedure.

## 6. Storage inside Vietnam

When a customer requires data inside Vietnam ([60](60-compliance-and-data-residency.md)), the original files must be there too:

| Approach | Notes |
|---|---|
| A Vietnamese cloud's S3-compatible object storage | Ask the provider using the list in [14 §6](14-other-managed-postgres.md#6-vietnamese-clouds-viettel-idc-vng-cloud-fpt-cloud) |
| **Garage** on 3 machines in Vietnam | Lightweight, replicates across nodes, suits small clusters |
| **SeaweedFS** | Strong with very many small files |

No code changes — every option speaks S3; only the `endpoint` and credentials change.

## 7. Checklist

- [ ] Private bucket, tokens scoped to one bucket
- [ ] C1 files encrypted in the app with the candidate's DEK
- [ ] Keys carry `organization_id` + checksum; no PII in keys/metadata
- [ ] Uploads use `IfNoneMatch: "*"` — no overwrites
- [ ] Original CVs downloaded through the server, audited before streaming
- [ ] Erasure job deletes objects; lifecycle rules for exports and backups
- [ ] Backup bucket in a different account
- [ ] Clarify `K-5` in the spec (server download accepted)

## 8. Sources

- Cloudflare R2 pricing: <https://developers.cloudflare.com/r2/pricing/> (verified 2026-09-11)
- Supabase pricing (Storage): <https://supabase.com/pricing> (verified 2026-09-11)
- MinIO CE archived: <https://dev.to/rosgluk/minio-ce-in-2026-retired-upstream-source-only-and-what-to-use-1k02> (verified 2026-09-11); admin UI removed 2025: <https://blocksandfiles.com/2025/06/19/minio-removes-management-features-from-basic-community-edition-object-storage-code/>
- Garage: <https://garagehq.deuxfleurs.fr/>
- SeaweedFS: <https://github.com/seaweedfs/seaweedfs>
