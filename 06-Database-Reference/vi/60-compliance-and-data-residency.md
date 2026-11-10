# 60 — Tuân thủ pháp lý và vị trí dữ liệu

> **Đây không phải tư vấn pháp lý.** Tài liệu tóm tắt những gì các nguồn phân tích công khai (Tilleke & Gibbins, Rouse, EY…) nói về luật mới tính tới 2026-09-11, và hệ quả kỹ thuật cho tầng dữ liệu. Mọi quyết định về region, retention và chuyển dữ liệu xuyên biên giới phải được **luật sư xác nhận** trước khi đưa dữ liệu ứng viên thật vào hệ thống.

## 1. Căn cứ pháp lý đã thay đổi — spec đang lỗi thời

| | Spec AmberX đang trích dẫn | Thực tế từ 2026-01-01 |
|---|---|---|
| Văn bản chính | Nghị định 13/2023/NĐ-CP | **Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15** (Quốc hội thông qua 6/2025) |
| Văn bản hướng dẫn | — | **Nghị định 356/2025/NĐ-CP** (ban hành 31/12/2025), thay thế Nghị định 13 |
| Cấp độ | Nghị định | Luật — mức phạt và nghĩa vụ nặng hơn |

Các chỗ trong spec cần cập nhật: [`00-product-vision-and-scope.md`](../../02-BA-Specification/00-product-vision-and-scope.md) (`C-6`), [`07-security-compliance-and-data-governance-spec.md` §7.1](../../02-BA-Specification/07-security-compliance-and-data-governance-spec.md), và tài liệu yêu cầu gốc trong `01-User-Requirements`. Nhiều điều khoản của Nghị định 13 được giữ lại trong luật mới, nhưng không phải tất cả.

## 2. Những điểm tác động trực tiếp tới tầng dữ liệu

| Điểm | Theo nguồn | Hệ quả kỹ thuật |
|---|---|---|
| **Dữ liệu tuyển dụng** (Điều 25, theo Rouse) | Chỉ thu thập dữ liệu liên quan tới tuyển dụng; **cần sự đồng ý của ứng viên**; **dữ liệu phải xoá nếu người đó không được tuyển — trừ khi hai bên có thoả thuận khác** | Cần bảng consent; retention phải tính theo **sự kiện** (kết thúc tuyển dụng), không chỉ theo số ngày — [§4](#4-thay-đổi-đề-xuất-cho-data-model) |
| **Chuyển dữ liệu xuyên biên giới** | Phải lập hồ sơ đánh giá tác động chuyển dữ liệu (CTIA/TIA), nộp cho cơ quan bảo vệ dữ liệu trong **60 ngày** kể từ lần chuyển đầu; cập nhật khi có thay đổi | Mọi thành phần đặt ngoài Việt Nam (DB ở Singapore, Claude API) nằm trong phạm vi — [§3](#3-hệ-quả-cho-việc-chọn-region) |
| Phạm vi "chuyển xuyên biên giới" | Một số phân tích cho rằng việc xử lý dữ liệu công dân Việt Nam trên hệ thống đặt ngoài Việt Nam cũng bị tính; các nguồn khác không nêu rõ | Cần luật sư xác định; thiết kế theo giả định thận trọng (bị tính) |
| **Mức phạt** | Vi phạm về chuyển xuyên biên giới: từ 3 tỷ đồng tới **5% doanh thu năm trước**; mua bán trái phép: tới 10 lần khoản thu bất chính; vi phạm khác: tới 3 tỷ đồng | Chi phí tuân thủ nhỏ hơn nhiều so với rủi ro |
| Dữ liệu đã khử định danh | Không còn là dữ liệu cá nhân (Tilleke) | `AI_CV` của AmberX là **bí danh hoá** (còn bảng ánh xạ về người thật) — nhiều khả năng **vẫn là dữ liệu cá nhân**. Cần luật sư xác định vì nó quyết định việc gửi `AI_CV` cho Claude có phải là chuyển dữ liệu cá nhân ra nước ngoài không |
| **Miễn trừ 5 năm cho DN nhỏ/khởi nghiệp** | Được hoãn DPIA và việc chỉ định người phụ trách bảo vệ dữ liệu — **nhưng không áp dụng nếu xử lý dữ liệu nhạy cảm, khối lượng lớn, hoặc cung cấp dịch vụ xử lý dữ liệu** (Rouse) | AmberX dạng SaaS xử lý dữ liệu cho khách hàng là "dịch vụ xử lý dữ liệu" → **có thể không được hưởng miễn trừ** |
| Miễn trừ "lưu trữ đám mây dữ liệu nhân viên" | Có trong luật (Rouse) | Ứng viên **không phải nhân viên** — không nên giả định miễn trừ này áp dụng |
| Bắt buộc lưu dữ liệu tại Việt Nam | Không thấy trong các nguồn đã đọc | Không bắt buộc về luật chung — nhưng khách (ngân hàng, nhà nước) có thể yêu cầu trong hợp đồng |

## 3. Hệ quả cho việc chọn region

### 3.1 Điểm dễ bỏ sót: Claude nằm ngoài Việt Nam

AmberX gửi `AI_CV` tới Claude API — hạ tầng của Anthropic không đặt tại Việt Nam. Nếu `AI_CV` vẫn là dữ liệu cá nhân (§2), thì **nghĩa vụ đánh giá chuyển dữ liệu xuyên biên giới đã phát sinh bất kể DB đặt ở đâu**.

Nói cách khác: **đặt DB tại Việt Nam không tự nó xoá được nghĩa vụ TIA**. Nó chỉ thu hẹp phạm vi dữ liệu đi ra nước ngoài. Đừng trả thêm chi phí hosting tại Việt Nam với kỳ vọng tránh được hồ sơ này.

### 3.2 Ba phương án

| | A — Mọi thứ ở Singapore | B — Tách: C1 ở Việt Nam, phần còn lại ở Singapore | C — Mọi thứ ở Việt Nam |
|---|---|---|---|
| DB vận hành (C2/C3) | Neon Singapore | Neon Singapore | Cloud VN / tự host |
| Identity store (C1) + file gốc | Singapore | **Việt Nam** | Việt Nam |
| Dữ liệu ra nước ngoài | Toàn bộ | Chỉ dữ liệu đã bí danh hoá + `AI_CV` gửi Claude | Chỉ `AI_CV` gửi Claude |
| Vẫn cần TIA? | Có | Có (phạm vi hẹp hơn, rủi ro thấp hơn) | Có (vì Claude) — trừ khi `AI_CV` được xác định là đã khử định danh |
| Độ phức tạp kỹ thuật | Thấp nhất | Trung bình — hai DB, không có FK xuyên DB ([04 §5.4](04-postgres-implementation-guide.md#54-khi-nào-tách-identity-store-ra-instance-riêng)) | Cao — vận hành toàn bộ tại VN ([13](13-self-hosted-postgres.md)) |
| Hợp với | P0, khách thông thường | Khách nhạy cảm, muốn giảm rủi ro | Khách bắt buộc bằng hợp đồng |

**Khuyến nghị:** P0 dùng **A** + lập TIA. Thiết kế đã sẵn đường sang **B** (identity store tách schema, connection string riêng) mà không phải viết lại. Dùng **C** chỉ khi hợp đồng của khách bắt buộc.

### 3.3 `organization.data_region`

Trường này đã có trong spec (`ENV-5`: "deployment topology must be able to honor it"). Khi có hybrid tenancy, nó quyết định tenant được đặt vào DB nào trong `tenant_directory` ([01 §4.1](01-tenancy-and-user-models.md#41-định-tuyến-tenant-khi-đã-có-hybrid)) — và file của tenant đó nằm ở bucket nào ([40 §6](40-object-storage.md#6-lưu-trữ-tại-việt-nam)).

## 4. Thay đổi đề xuất cho data model

Điều khoản tuyển dụng (§2) làm lộ ra một khoảng trống: spec hiện **chưa có thực thể consent**, và retention chỉ tính theo số ngày.

### 4.1 Bảng consent

```sql
CREATE TABLE app.candidate_consent (
  organization_id uuid NOT NULL,
  consent_id      uuid NOT NULL DEFAULT gen_random_uuid(),
  candidate_id    uuid NOT NULL,
  purpose         text NOT NULL CHECK (purpose IN ('screening', 'talent_pool')),
  requisition_id  uuid,                  -- bắt buộc với 'screening'
  granted_at      timestamptz NOT NULL,
  expires_at      timestamptz,
  withdrawn_at    timestamptz,
  evidence_ref    text NOT NULL,         -- con trỏ tới bằng chứng (form, email đã lưu) — không chứa PII
  PRIMARY KEY (organization_id, consent_id),
  FOREIGN KEY (organization_id, candidate_id) REFERENCES app.candidate (organization_id, candidate_id),
  CHECK (purpose <> 'screening' OR requisition_id IS NOT NULL)
);
```

Mọi lần cấp/rút consent ghi thêm một `audit_entry` (không có PII) — để vẫn chứng minh được sau khi ứng viên bị xoá.

### 4.2 Retention theo sự kiện, không chỉ theo ngày

| Tình huống | Hành động đề xuất (cần luật sư xác nhận thời hạn) |
|---|---|
| Requisition đóng, ứng viên **không được tuyển**, **không có** consent `talent_pool` còn hiệu lực | Chạy thủ tục erasure ([04 §9.1](04-postgres-implementation-guide.md#91-job-retention-hằng-ngày)) sau một khoảng ngắn do tổ chức cấu hình |
| Không được tuyển, **có** consent `talent_pool` | Giữ tới `expires_at` của consent hoặc khi ứng viên rút consent — và không quá `retention_days_candidate` |
| Ứng viên rút consent | Erasure ngay (trong thời hạn luật định) |
| Ứng viên được tuyển | Dữ liệu chuyển sang hệ thống HR của khách; AmberX giữ theo chính sách tổ chức |

`retention_days_candidate` (180–365 ngày như đã bàn) trở thành **giới hạn trên**, không phải thời hạn mặc định cho mọi người.

**Ảnh hưởng tới talent pool (P2):** tái sử dụng CV của người không được tuyển cho JD khác ([`05-Product-Strategy/01`](../../05-Product-Strategy/01-own-data-asset-and-vector-search.md)) chỉ hợp lệ với ứng viên có consent `talent_pool`. Tài liệu chiến lược đã khuyên "nên có cơ chế consent rõ ràng thay vì ngầm định" — theo luật mới, đó là điều bắt buộc.

## 5. Việc cần làm

- [ ] Luật sư xác định: `AI_CV` (bí danh hoá) có còn là dữ liệu cá nhân không
- [ ] Luật sư xác định: lưu/xử lý trên hạ tầng ở Singapore có tính là chuyển xuyên biên giới không
- [ ] Luật sư xác định: AmberX (SaaS xử lý dữ liệu cho khách) có được hưởng miễn trừ 5 năm không
- [ ] Luật sư xác nhận thời hạn xoá dữ liệu ứng viên không được tuyển, và hình thức consent hợp lệ
- [ ] Lập hồ sơ đánh giá chuyển dữ liệu xuyên biên giới (Neon Singapore, R2, Anthropic) — nộp trong 60 ngày từ lần chuyển đầu
- [ ] Xác nhận điều khoản xử lý dữ liệu với từng nhà cung cấp (Neon, Cloudflare, Anthropic, KMS) — `P-2`
- [ ] Cập nhật spec: căn cứ pháp lý (Luật 91/2025, Nghị định 356/2025), thực thể consent, retention theo sự kiện
- [ ] Trước đó: chỉ dùng dữ liệu synthetic

## 6. Nguồn

- Luật BVDLCN số 91/2025/QH15 (bản tiếng Anh): <https://english.luatvietnam.vn/dan-su/law-on-personal-data-protection-law-no-91-2025-qh15-405135-d1.html>
- Tilleke & Gibbins — Vietnam's New Personal Data Protection Law: A Closer Look: <https://www.tilleke.com/insights/vietnams-new-personal-data-protection-law-a-closer-look/> (xác minh 2026-09-11)
- Rouse — Vietnam's New Personal Data Protection Law: What Businesses Need to Know: <https://rouse.com/insights/news/2025/vietnam-s-new-personal-data-protection-law-what-businesses-need-to-know> (xác minh 2026-09-11)
- EY Vietnam — Legal Alert July 2025: <https://www.ey.com/en_vn/technical/tax/tax-and-law-updates/legal-alert-july-2025-personal-data-protection-law>
- ITIF — Vietnam's Cross-Border Data Transfer Regulation: <https://itif.org/publications/2025/06/09/vietnam-cross-border-data-transfer-regulation/>
