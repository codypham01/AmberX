# 02 — Infrastructure Cost: Database vs. AI API

> Bản tiếng Anh: [02-infrastructure-cost-and-database-choice_EN.md](02-infrastructure-cost-and-database-choice_EN.md). Hai bản có cùng nội dung; sửa bản này thì sửa bản kia trong cùng lần.

## 1. Câu hỏi xuất phát

Sau khi xác định cần một DB riêng để lưu dữ liệu đã trích xuất ([01](01-own-data-asset-and-vector-search.md)), câu hỏi thực dụng: DB đó có tốn phí không, và tốn bao nhiêu?

## 2. DB là loại chi phí khác hẳn về bản chất so với Claude API

| | Claude API | Database |
|---|---|---|
| Mô hình tính phí | Theo token, biến động mạnh theo khối lượng xử lý | Theo dung lượng lưu trữ + số request đọc/ghi — tuyến tính, dễ đoán |
| Rủi ro "cháy" bất ngờ | Có (xem `04-claude-integration-spec.md §8` và [00 §5.1](00-strategic-direction-decision-log.md)) | Gần như không — dữ liệu CV đã chuẩn hoá (JSON text) rất nhẹ |
| Có gói miễn phí khởi đầu? | Không (luôn trả tiền theo lượng gọi) | **Có**, nhiều lựa chọn |

Kết luận: chi phí AI là biến số cần theo dõi sát; chi phí DB gần như là hằng số, không phải điểm nghẽn của mô hình kinh doanh ở quy mô bước-đầu.

## 3. Lựa chọn theo từng giai đoạn

### 3.1 Giai đoạn MVP (khớp với lát cắt build đầu tiên ở [00 §6.1](00-strategic-direction-decision-log.md)) — có thể $0/tháng

| Dịch vụ | Gói free tier | Ghi chú |
|---|---|---|
| **Supabase** | 500MB DB, `pgvector` built-in, kèm Storage | Đủ cho vài nghìn hồ sơ ứng viên dạng JSON structured; vector search miễn phí ngay ở free tier. **Cảnh báo:** project free bị *pause* sau ~1 tuần không hoạt động, phải vào dashboard bấm khôi phục thủ công |
| **Neon** | Postgres serverless, free tier, auto scale-to-zero khi không dùng | Tương tự Supabase, khác ở mô hình serverless. Autosuspend **tự thức dậy** khi có query (cold start ~1s) — không phải "pause" cần thao tác tay như Supabase |

Cả hai đều là Postgres chuẩn — không khoá vendor, có thể tự host lại sau nếu cần.

**Ràng buộc bắt buộc — không chọn SQLite-based:** các lựa chọn "rẻ và nhẹ" kiểu SQLite (Turso/libSQL, Cloudflare D1) bị loại vì **không có Row-Level Security và role trong DB** — thứ AmberX cần khi đi tới multi-user/multi-tenant — và vì rời đi phải viết lại schema. *(Đính chính 2026-09-11: phiên bản trước ghi lý do là "không có tương đương pgvector" — sai với Turso, vốn có vector search native DiskANN. D1 thì đúng là không có, phải ghép Vectorize.)* Postgres là điều kiện cần, không phải sở thích. Phân tích và bảng điểm đầy đủ: [`06-Database-Reference`](../06-Database-Reference/README.md).

### 3.1.1 Object storage — dòng chi phí bị bỏ sót và thường nặng hơn cả DB

Bảng trên chỉ tính DB. Nhưng file CV/JD **gốc** (PDF, bản scan, tới 25MB/file theo [10 §7](../02-BA-Specification/10-system-architecture-and-data-flow-spec.md)) không nằm trong DB — chúng nằm ở object store, và đây thường mới là phần chiếm dung lượng lớn nhất.

| Lựa chọn | Free tier | Ghi chú |
|---|---|---|
| **Supabase Storage** | 1GB | Tiện vì cùng tài khoản với DB |
| **Cloudflare R2** | 10GB, **không phí egress** | Rộng rãi hơn nhiều; ghép được với Neon |
| **Garage / SeaweedFS** (tự host) | Không giới hạn (theo ổ đĩa) | Dùng khi tự host hoặc khi file phải nằm tại Việt Nam. *(Đính chính 2026-09-11: phiên bản trước khuyên MinIO — MinIO Community Edition đã bị archive tháng 4/2026, không còn bản vá bảo mật.)* |

### 3.1.2 Retention là đòn bẩy chi phí lớn nhất

Đặt `organization.retention_days_candidate` = **180–365 ngày** ([07 §5](../02-BA-Specification/07-security-compliance-and-data-governance-spec.md) `RET-1`) giúp giữ dung lượng gần như phẳng theo thời gian thay vì tăng vô hạn:

- Phần được xoá là phần nặng nhất: file gốc trong object store, `extracted_text`, `ai_cv.content`, `ai_analysis`.
- Phần **không** xoá: `audit_entry`, `privacy_processing_record` (`INV-AUDIT-01` — append-only, giữ theo compliance retention). Nhưng chúng nhẹ vì không chứa PII.
- **Lưu ý kỹ thuật:** ở quy mô P0, `DELETE` + autovacuum là đủ — bảng ngừng phình và đứng yên ở mức retention. Partition theo tháng rồi `DROP PARTITION` chỉ đúng khi mọi dòng trong partition hết hạn cùng lúc (DB silo một tổ chức); ở DB pool nhiều tổ chức với retention khác nhau thì không áp dụng trực tiếp được. Chi tiết: [`06-Database-Reference/vi/04` §9](../06-Database-Reference/vi/04-postgres-implementation-guide.md#9-retention-và-xoá-dữ-liệu). *(Đính chính 2026-09-11: phiên bản trước khuyên partition ngay từ đầu.)*
- **Luật mới (2026):** Luật BVDLCN 91/2025/QH15 có điều khoản riêng về tuyển dụng — dữ liệu ứng viên không được tuyển phải xoá trừ khi có thoả thuận. 180–365 ngày vì vậy là **giới hạn trên**; retention phải tính theo sự kiện kết thúc tuyển dụng và có consent. Xem [`06-Database-Reference/vi/60` §4](../06-Database-Reference/vi/60-compliance-and-data-residency.md#4-thay-đổi-đề-xuất-cho-data-model).

### 3.1.3 Nếu ưu tiên "không bao giờ bị pause, không phụ thuộc chính sách free tier"

**Oracle Cloud Always Free** tự host Postgres + `pgvector` + Garage. Hiện còn **2 OCPU / 12 GB RAM** (Oracle đã cắt đôi từ 4 OCPU / 24 GB trong 2026, gần như không thông báo) và có thể thu hồi instance bị coi là idle. Đổi lại việc tự lo patch/backup, bạn kiểm soát trực tiếp `organization.data_region`.

*(Đính chính 2026-09-11: phiên bản trước mô tả Oracle Always Free là "miễn phí vĩnh viễn theo hợp đồng" và "loại bỏ hoàn toàn rủi ro nhà cung cấp siết free tier" — sai; chính Oracle vừa siết. Không free tier nào loại bỏ được rủi ro này — chỉ có đường thoát bằng backup độc lập. Căn cứ pháp lý cũng đã đổi: Nghị định 13/2023 được thay bằng Luật 91/2025/QH15 + Nghị định 356/2025 — xem [`06-Database-Reference/vi/60`](../06-Database-Reference/vi/60-compliance-and-data-residency.md).)*

### 3.2 Giai đoạn có traffic thật, vài nghìn–chục nghìn hồ sơ

- Nâng cấp lên gói trả phí: Supabase Pro **$25/tháng**; Neon Launch tính theo dùng thật, **không phí tối thiểu** (vài USD tới vài chục USD/tháng ở quy mô này — ước tính cụ thể ở [`06-Database-Reference/vi/10` §2.1](../06-Database-Reference/vi/10-neon.md#21-ước-tính-chi-phí-cho-amberx-tự-tính-từ-đơn-giá-trên)). Đủ dùng cho một sản phẩm early-stage thật.
- Đây là chi phí **cố định, dự đoán được trước** — khác hẳn chi phí Claude API biến động theo lượng CV xử lý mỗi tháng.

### 3.3 Khi vector search cần tách riêng (DB lớn, hiệu năng)

- Qdrant Cloud / Pinecone: free tier khởi đầu, trả phí theo số vector lưu trữ khi vượt ngưỡng.
- Vẫn là chi phí tuyến tính theo dung lượng — không có kiểu "hết giữa chừng" như API AI theo lượng gọi biến động.

## 4. Bảng tổng hợp theo quy mô

| Quy mô | Số hồ sơ ước tính | Chi phí DB ước tính/tháng |
|---|---|---|
| MVP / bước đầu | Vài trăm – vài nghìn | $0 (free tier) |
| Sản phẩm sớm có khách hàng thật | Vài nghìn – chục nghìn | ~$25–30 |
| Scale, nhiều tenant | Hàng chục–trăm nghìn | Tăng tuyến tính theo dung lượng + tách vector store riêng nếu cần |

## 5. Kết luận

Với quy mô "bước đầu" đã chốt, DB **có thể bắt đầu hoàn toàn miễn phí**. Khi cần trả phí, đó là một dòng chi phí cố định vài chục đô/tháng — nhỏ hơn nhiều và ổn định hơn nhiều so với chi phí Claude API. Không nên để lo ngại về chi phí DB làm chậm quyết định build; biến số thật sự cần theo dõi sát vẫn là chi phí AI ([00 §5.1](00-strategic-direction-decision-log.md)).

**Đề xuất cụ thể cho P0 single-user** ([00 §8](00-strategic-direction-decision-log.md)): **Neon + Cloudflare R2**. Lý do: Neon là Postgres thật (giữ được `pgvector` và toàn bộ ràng buộc FK/invariant trong [02-data-model-spec](../02-BA-Specification/02-data-model-spec.md)), autosuspend tự thức dậy nên không dính vấn đề pause thủ công của Supabase, và R2 cho 10GB object storage không phí egress. Chọn Supabase nếu ưu tiên gộp một tài khoản và chấp nhận phải khôi phục project thủ công sau thời gian dài không dùng.

Vì P0 chỉ có **một người dùng**, các lo ngại về ghi đồng thời, nhiều instance app, và throughput cao đều chưa phát sinh — free tier dư sức, và giới hạn dung lượng (0.5–1GB) là ràng buộc thực tế duy nhất, đã được xử lý bằng retention ở §3.1.2.

## 6. Liên hệ

- [00-strategic-direction-decision-log.md](00-strategic-direction-decision-log.md) — chi phí và rủi ro Claude API để so sánh
- [01-own-data-asset-and-vector-search.md](01-own-data-asset-and-vector-search.md) — vì sao cần DB này và cách nó hoạt động không phụ thuộc Claude
- [`06-Database-Reference`](../06-Database-Reference/README.md) — tài liệu tham chiếu đầy đủ (VI + EN): 16 lựa chọn DB có chấm điểm, giá xác minh 2026-09-11, hướng dẫn dựng Postgres, object storage, pháp lý
