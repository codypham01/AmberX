# 40 — Object storage (file CV/JD gốc)

**Khuyến nghị P0:** **Cloudflare R2**, file CV gốc được **mã hoá ở ứng dụng** bằng DEK của từng ứng viên trước khi upload.

Theo ước lượng ở [00 §4](00-amberx-data-requirements.md#4-ước-lượng-dung-lượng), object storage thường là phần **nặng nhất** của tầng dữ liệu — nặng hơn DB nhiều lần.

## 1. Yêu cầu từ spec

| Yêu cầu | Truy về |
|---|---|
| Private, không truy cập công khai | `K-5` |
| Mã hoá at rest | `K-1`; file gốc là C1 → khoá riêng (`K-2`) |
| File gốc bất biến, có checksum | [02 §3.4, §4.1](../../02-BA-Specification/02-data-model-spec.md) `file_ref`: "immutable" |
| Tải về bằng URL ký ngắn hạn, gắn phiên đã xác thực | `K-5` |
| Xoá theo retention, theo yêu cầu erasure | `RET-1`, `RET-2` |
| Tách theo tổ chức | Quy tắc T-9 ([01 §3](01-tenancy-and-user-models.md#3-thiết-kế-để-chạy-được-cả-bốn-ô)) |

## 2. So sánh

| Lựa chọn | Free | Giá lưu trữ | Egress | Trạng thái giá | Ghi chú |
|---|---|---|---|---|---|
| **Cloudflare R2** | 10 GB-tháng, 1 triệu Class A, 10 triệu Class B | $0.015/GB-tháng (Standard); $0.01 (Infrequent Access) | **Miễn phí** | Xác minh 2026-09-11 | Class A $4.50/triệu, Class B $0.36/triệu. IA: phí lấy dữ liệu $0.01/GB, lưu tối thiểu 30 ngày |
| **Supabase Storage** | 1 GB | Pro gồm 100 GB, sau đó $0.0213/GB | Theo quota egress của Supabase | Xác minh 2026-09-11 | Tiện nếu đã dùng Supabase |
| **AWS S3** | Theo credit tài khoản mới | ~$0.025/GB-tháng ở Singapore | ~$0.09–0.12/GB ra internet | Tham khảo | Object Lock (bất biến cưỡng chế), region cam kết rõ |
| **Backblaze B2** | 10 GB | ~$6/TB-tháng | Miễn phí tới ~3 lần dung lượng lưu | Tham khảo | Rẻ nhất cho lưu trữ lớn |
| **Garage / SeaweedFS** (tự host) | — | Theo ổ đĩa | Theo nhà cung cấp máy | — | S3-compatible; dùng khi dữ liệu phải ở Việt Nam |
| ~~MinIO Community~~ | — | — | — | — | **Đã archive 4/2026, không còn bản vá bảo mật — không dùng** |

### 2.1 Chi phí dự kiến cho AmberX trên R2

| Kịch bản | Dung lượng | ≈ /tháng |
|---|---:|---:|
| Single-user, retention 365 ngày | ~1.8 GB | **$0** (trong 10 GB free) |
| 20.000 CV | ~10 GB | $0 |
| 200.000 CV (multi-tenant) | ~100 GB | ~$1.35 (90 GB × $0.015) + phí thao tác |

Egress miễn phí nghĩa là tải file, export, backup đi chỗ khác không phát sinh hoá đơn bất ngờ.

## 3. Cấu trúc key

```text
<bucket>/
└── org/{organization_id}/
    ├── raw/{raw_candidate_id}/{sha256}.enc         ← CV gốc, đã mã hoá, không bao giờ ghi đè
    ├── text/{raw_candidate_id}/{sha256}.txt.enc    ← text đã trích xuất (C1: còn chứa PII)
    ├── jd/{jd_document_id}/v{version}/{sha256}.enc
    └── export/{export_id}.enc                      ← file export, có hạn xoá ngắn
```

- `organization_id` ở đầu: xoá hoặc chuyển cả một tenant = thao tác trên một prefix.
- `sha256` trong tên: cùng nội dung → cùng key, không ghi đè được bằng nội dung khác mà không đổi tên (hỗ trợ tính bất biến và dedup theo checksum — `duplicate_checksum` trong spec).
- Không đặt tên ứng viên, email hay bất kỳ PII nào vào key hoặc metadata của object.

## 4. Mã hoá file và signed URL — một mâu thuẫn cần biết

Hai yêu cầu của spec kéo về hai hướng:

| | Mã hoá ở app bằng DEK ứng viên | Chỉ dùng mã hoá của nhà cung cấp |
|---|---|---|
| Xoá bằng huỷ khoá (`K-2`) | **Có** — huỷ DEK là mọi bản sao file thành rác, kể cả bản trong backup của nhà cung cấp | Không — phải chờ xoá thật và chờ backup của nhà cung cấp hết hạn |
| Nhà cung cấp đọc được nội dung | Không | Có (về kỹ thuật) |
| Tải về bằng presigned URL (`K-5`) | **Không dùng được** — URL trả về ciphertext, trình duyệt không giải mã được | Dùng được |

**Khuyến nghị:** mã hoá ở app cho file C1 (CV gốc, text trích xuất) và **tải về qua server**:

```text
Người dùng bấm "Tải CV gốc"
  → server kiểm tra quyền (can_view_candidate_identity)
  → ghi audit_entry TRƯỚC khi trả dữ liệu            (AC-5)
  → lấy object từ R2, unwrap DEK qua KMS, giải mã
  → stream về trình duyệt, không lưu bản giải mã ở đâu cả
```

Luồng này thực chất chặt hơn presigned URL (không có URL nào tồn tại để bị chia sẻ), nhưng **khác câu chữ của `K-5`** ("downloads use short-lived signed URLs"). Cần làm rõ trong spec: "tải qua server trong phiên đã xác thực" được coi là đáp ứng `K-5`. Presigned URL vẫn dùng cho file không chứa danh tính (report đã ẩn danh).

## 5. Tích hợp R2

### 5.1 Tạo bucket và credential

- Tạo bucket `amberx-files` (và `amberx-backups` ở **tài khoản Cloudflare khác** cho backup DB).
- Location hint: **Asia-Pacific**. R2 có "jurisdiction" cứng cho EU và FedRAMP, còn APAC chỉ là gợi ý vị trí — không phải cam kết dữ liệu ở Singapore. Nếu khách cần cam kết region cụ thể: S3 ap-southeast-1 hoặc lưu trữ tại Việt Nam.
- API token phạm vi **một bucket**, quyền Object Read & Write; token riêng cho app và cho job backup.

### 5.2 Upload và đọc (TypeScript)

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

// encryptedBody: file gốc đã mã hoá AES-256-GCM bằng DEK của ứng viên
await r2.send(new PutObjectCommand({
  Bucket: "amberx-files",
  Key: `org/${orgId}/raw/${rawCandidateId}/${sha256}.enc`,
  Body: encryptedBody,
  ContentType: "application/octet-stream",
  IfNoneMatch: "*",            // từ chối nếu key đã tồn tại → không bao giờ ghi đè
}));

const obj = await r2.send(new GetObjectCommand({ Bucket: "amberx-files", Key: key }));
// → giải mã bằng DEK, stream về client (xem §4)
```

`IfNoneMatch: "*"` (ghi có điều kiện) được S3 hỗ trợ; kiểm tra R2 và phiên bản SDK trước khi dựa vào. Nếu không hỗ trợ: `HeadObject` trước khi ghi, và vì key chứa checksum nên ghi trùng cũng chỉ ghi lại đúng nội dung cũ.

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

### 5.4 Xoá theo retention

| Cách | Dùng cho |
|---|---|
| **Job erasure xoá theo key** (cùng transaction logic với DB — [04 §9.1](04-postgres-implementation-guide.md#91-job-retention-hằng-ngày)) | File CV, text — retention khác nhau theo tổ chức nên không dùng một lifecycle rule chung được |
| **Lifecycle rule theo prefix** | `org/*/export/` xoá sau vài ngày; bucket backup xoá sau N ngày |

Với file đã mã hoá bằng DEK, việc xoá vật lý có trễ vài giờ cũng không sao — DEK đã bị huỷ ở bước 1 của thủ tục erasure.

## 6. Lưu trữ tại Việt Nam

Khi khách yêu cầu dữ liệu nằm trong Việt Nam ([60](60-compliance-and-data-residency.md)), file gốc cũng phải ở đó:

| Cách | Ghi chú |
|---|---|
| Object storage S3-compatible của cloud Việt Nam | Hỏi nhà cung cấp theo danh sách ở [14 §6](14-other-managed-postgres.md#6-cloud-việt-nam-viettel-idc-vng-cloud-fpt-cloud) |
| **Garage** trên 3 máy tại Việt Nam | Nhẹ, sao chép dữ liệu giữa các node, hợp cụm nhỏ |
| **SeaweedFS** | Mạnh với rất nhiều file nhỏ |

Code không đổi — mọi lựa chọn đều nói giao thức S3; chỉ đổi `endpoint` và credential.

## 7. Checklist

- [ ] Bucket private, token phạm vi một bucket
- [ ] Mã hoá file C1 ở app bằng DEK ứng viên
- [ ] Key có `organization_id` + checksum; không có PII trong key/metadata
- [ ] Upload với `IfNoneMatch: "*"` — không ghi đè
- [ ] Tải CV gốc qua server, audit trước khi stream
- [ ] Job erasure xoá object; lifecycle cho export và backup
- [ ] Bucket backup ở tài khoản khác
- [ ] Làm rõ `K-5` trong spec (tải qua server được chấp nhận)

## 8. Nguồn

- Cloudflare R2 pricing: <https://developers.cloudflare.com/r2/pricing/> (xác minh 2026-09-11)
- Supabase pricing (Storage): <https://supabase.com/pricing> (xác minh 2026-09-11)
- MinIO CE bị archive: <https://dev.to/rosgluk/minio-ce-in-2026-retired-upstream-source-only-and-what-to-use-1k02> (xác minh 2026-09-11); gỡ admin UI 2025: <https://blocksandfiles.com/2025/06/19/minio-removes-management-features-from-basic-community-edition-object-storage-code/>
- Garage: <https://garagehq.deuxfleurs.fr/>
- SeaweedFS: <https://github.com/seaweedfs/seaweedfs>
