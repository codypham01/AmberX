# 00 — Strategic Direction Decision Log

> Bản tiếng Anh: [00-strategic-direction-decision-log_EN.md](00-strategic-direction-decision-log_EN.md). Hai bản có cùng nội dung; sửa bản này thì sửa bản kia trong cùng lần.

## 1. Mục đích tài liệu

Ghi lại chuỗi lập luận đã dẫn đến việc chọn **AmberX** (không phải hướng sourcing kiểu JoSe) làm kim chỉ nam về scope, và chọn một lát cắt build đầu tiên nhỏ hơn cả P0 chính thức. Đây là bản ghi quyết định (decision log), không phải spec — spec nằm ở [`02-BA-Specification`](../02-BA-Specification).

## 2. Bối cảnh xuất phát

Trong thư mục dự án có sẵn hai bộ tài liệu mô tả cùng một ý tưởng lõi ở hai hình hài khác nhau:

| Bộ tài liệu | Hình hài | Trạng thái |
|---|---|---|
| `01-User-Requirements` + `02-BA-Specification` (AmberX) | Web platform / SaaS độc lập | Spec chính, đang phát triển |
| [`JoSe_TA_chrome_extension (Reference Only)`](../JoSe_TA_chrome_extension%20(Reference%20Only)) | Chrome extension | Tham khảo, không phải hướng đang theo |

Câu hỏi ban đầu: từ toàn bộ thông tin đã có, có hướng đi nào khai thác được — app, dịch vụ, extension, solution?

## 3. Ba hướng khai thác đã cân nhắc

| # | Hướng | Mô tả | Đánh giá |
|---|---|---|---|
| 1 | Chrome Extension (JoSe) | MVP nhẹ, upload JD/CV thủ công, không cần tích hợp platform, ra thị trường nhanh, phân phối qua Chrome Web Store | Tốt cho tốc độ GTM, nhưng tầm nhìn dài hạn của JoSe (5 core engine) có **Talent Discovery** + **Talent Market Intelligence** — tức là sourcing/tìm ứng viên — là trụ cột P1/P2 |
| 2 | SaaS Platform (AmberX) | Nền tảng đầy đủ: upload JD/CV, Privacy Gate, scoring engine, explainability, analytics tích lũy theo thời gian | Nặng hơn để build, nhưng **loại bỏ sourcing khỏi scope vĩnh viễn** ngay từ định nghĩa sản phẩm |
| 3 | API/Engine bán lại (white-label) | Đóng gói riêng Privacy Gate + Scoring/Explainability engine, bán cho các ATS có sẵn khách hàng | Effort thấp, nhưng cần đối tác ATS trước; để dành làm sau hoặc song song |

**Quyết định:** đi theo scope của hướng 2 (AmberX) làm kim chỉ nam; hướng 1 chỉ giữ lại **hình hài extension** (không giữ tầm nhìn sourcing của nó) như một kênh phân phối có thể cân nhắc sau; hướng 3 để dành.

## 4. Vì sao loại sourcing tự động (dù nó rất hấp dẫn về mặt sản phẩm)

Ba lý do độc lập, mỗi lý do đủ mạnh để tự nó loại bỏ hướng này:

### 4.1 Chi phí AI không có trần

- **Upload-first**: chi phí bị chặn trên bởi số CV recruiter chủ động đưa vào (vd 50–300 CV/batch) — biết trước, định giá theo CV/batch được, margin dự đoán được.
- **Sourcing tự động**: để tìm ra 10 ứng viên tốt, AI phải quét/lọc hàng trăm–hàng nghìn hồ sơ thô — phần lớn bị loại ngay ở bước đầu nhưng vẫn tốn token để đọc. Không có trần chi phí, không định giá theo gói cố định được mà không rủi ro lỗ.

### 4.2 Data moat của incumbent là trận thua trước

LinkedIn, các ATS lớn, các job board (VietnamWorks, TopCV...) có network effect tích lũy nhiều năm — JD và CV *tự chảy vào* hệ thống của họ qua đúng workflow tuyển dụng gốc, họ không phải "đi tìm". Cạnh tranh ở tầng "có dữ liệu" với người đã có sẵn database là trận không thể thắng cho một sản phẩm mới.

### 4.3 Rủi ro pháp lý / API bị khóa

- **Quyền sở hữu dữ liệu (data controller)**: khi ứng viên tự upload CV lên LinkedIn, LinkedIn là bên thu thập trực tiếp có cơ sở pháp lý riêng. Khi bên thứ ba dùng API "lấy lại" dữ liệu đó, họ trở thành bên xử lý dữ liệu không có quan hệ trực tiếp với ứng viên — vi phạm tinh thần GDPR và Nghị định 13/2023/NĐ-CP (VN) về xử lý PII không có cơ sở/consent trực tiếp.
- Ngược lại, khi **recruiter tự upload CV họ đã nhận** (ứng viên nộp trực tiếp, hoặc export từ ATS công ty họ), recruiter đã là data controller hợp pháp; sản phẩm chỉ là bộ xử lý (data processor) thay mặt họ — vị trí pháp lý an toàn hơn nhiều.
- **API của LinkedIn đóng với bên thứ ba độc lập**: Recruiter System Connect chỉ cấp cho đối tác ATS đã ký hợp đồng chính thức, không có self-serve signup. Scraping thì có tiền lệ pháp lý (vụ hiQ Labs vs LinkedIn) và ToS liên tục siết chặt (rate limit, phát hiện bot, khóa tài khoản) — không phải nền tảng ổn định để xây sản phẩm lâu dài.

**Kết luận:** sản phẩm nên đứng ở lớp "xử lý dữ liệu recruiter đã sở hữu hợp pháp", không phải "đi lấy dữ liệu hộ họ". Đây là ranh giới mà [`02-BA-Specification/00-product-vision-and-scope.md` §4.2](../02-BA-Specification/00-product-vision-and-scope.md) đã vẽ sẵn ("External candidate sourcing / web crawling of profiles" — loại khỏi scope, không chỉ ở P0 mà vĩnh viễn).

## 5. Kiến trúc Claude API — làm rõ hiểu nhầm ban đầu

Câu hỏi đặt ra: "nếu dùng thẳng Claude API, người dùng bắt buộc phải có Claude?"

**Trả lời:** Không. Phân biệt:

| | Claude.ai (consumer) | Claude API (Anthropic API) |
|---|---|---|
| Ai trả tiền | Người dùng cuối, tự có tài khoản | Chủ sản phẩm (bạn), một tài khoản duy nhất cho toàn bộ user |
| Người dùng cuối cần biết Claude là gì? | Có | Không — họ chỉ thấy app/extension của bạn |
| Nơi giữ API key | — | Chỉ ở backend, không bao giờ ở client/extension (đúng `CI-5` trong [`04-claude-integration-spec.md`](../02-BA-Specification/04-claude-integration-spec.md)) |

Kiến trúc đúng: `Extension/Web UI → Backend của bạn (giữ key, chạy Privacy Gate) → Anthropic API`.

### 5.1 Rủi ro "hết token" của tài khoản chủ sản phẩm

Câu hỏi tiếp theo: nếu tài khoản của mình hết token, user có dùng được không?

- API là **billing theo mức nạp** (prepaid credit / auto-recharge), không phải quota cố định kiểu subscription — nằm trong tầm kiểm soát nếu theo dõi chi tiêu.
- Đây vẫn là một single point of failure thật, và chính spec đã tính đến:
  - **Budget controls** (`ai_configuration.monthly_budget`, xem [`04-claude-integration-spec.md §8`](../02-BA-Specification/04-claude-integration-spec.md)): ngưỡng cảnh báo trước khi chạm giới hạn; hard stop **tạm dừng batch, không làm sập app**, job giữ trạng thái chờ, resume được.
  - **Rate limit / 429**: usage tier tăng theo mức chi tiêu ổn định; có retry với backoff + fallback model khi cần (§7).
  - **Prompt caching + Batch API** giảm ~50% chi phí, đã có sẵn trong spec (§5–6) — giảm rủi ro "cháy ngân sách" ở quy mô nhỏ.
- Đây là rủi ro vận hành bình thường của mọi SaaS bán lại AI (Notion AI, Perplexity...), không phải khiếm khuyết riêng của kiến trúc này — xử lý bằng cách định giá có margin trên chi phí API + cảnh báo billing sớm (50%/80%), không phải bằng cách tránh dùng API.

## 6. Quyết định về "bước đầu" (first build)

**Kết luận:** AmberX đúng làm kim chỉ nam scope/kiến trúc, nhưng "bước đầu" **không nên là build hết P0 chính thức** (đã bao gồm RBAC đầy đủ, batch orchestrator resumable, dashboard) — đó vẫn là cả một nền tảng. Cắt gọn thêm một bậc, chỉ giữ đúng vòng lặp lõi mà toàn bộ giá trị sản phẩm phụ thuộc vào.

### 6.1 Nên có ở bản build đầu tiên

| # | Hạng mục | Ghi chú |
|---|---|---|
| 1 | Upload 1 JD + nhiều CV | Single/multi-file trước; chưa cần ZIP/folder |
| 2 | Parse CV cơ bản | Chuẩn hoá thành candidate record |
| 3 | Anonymization tối thiểu | Ẩn tên, email, phone, địa chỉ, ảnh — chưa cần multi-country NER đầy đủ |
| 4 | **Privacy Gate như bước chặn cứng** | Không được bỏ dù ở bản nhỏ nhất — đây là lý do sản phẩm tồn tại (§4.3) |
| 5 | Gọi Claude đúng system prompt + schema đã đặc tả | Evidence + provenance, **không** để AI trả score (xem [`04-claude-integration-spec.md`](../02-BA-Specification/04-claude-integration-spec.md)) |
| 6 | Scoring Engine tự tính điểm từ evidence | Platform tính, không phải model (AD-1) |
| 7 | UI: danh sách ranked + breakdown giải thích | Đủ để chứng minh vòng lặp "JD vào → shortlist có giải thích ra" |

### 6.2 Nên hoãn lại

| # | Hạng mục | Lý do hoãn |
|---|---|---|
| 1 | RBAC nhiều vai trò (P4 HRBP, P5 Admin) | **Chốt lại ở §8**: đúng 1 account (`admin`) cho bản build đầu, không phải "1–2 role" — xem lý do |
| 2 | Batch Orchestrator resumable/queue phức tạp | Batch nhỏ, xử lý tuần tự được ở bản đầu |
| 3 | Analytics/dashboard TA performance (toàn bộ P1) | Chỉ đáng tin sau khi có dữ liệu screening thật (nguyên tắc trong [`01-User-Requirements/00-overview-and-personas.md` §3](../01-User-Requirements/00-overview-and-personas.md)) |
| 4 | Deduplication service, multi-JD matching (P2) | Ngoài phạm vi chứng minh core loop |
| 5 | Export PDF/Excel đầy đủ định dạng | CSV đơn giản là đủ để test |

### 6.3 Về hình hài giao diện (web app vs. extension)

Quyết định scope (§3–4) và quyết định hình hài giao diện là hai trục độc lập. Có thể giữ AmberX làm spec lõi (backend, Privacy Gate, Scoring Engine, Explainability) và vẫn cân nhắc một extension mỏng làm kênh phân phối sau này (recruiter làm việc trên trình duyệt cả ngày) — miễn là nó chỉ gọi vào cùng backend, không kế thừa tầm nhìn sourcing của JoSe. Quyết định này **chưa cần chốt ở giai đoạn build đầu tiên**.

## 7. Bước tiếp theo

Khi sẵn sàng code, chuyển §6.1 thành một plan kỹ thuật cụ thể: stack đề xuất, cấu trúc thư mục, thứ tự implement — bám theo [`02-BA-Specification`](../02-BA-Specification) và [`03-Workflows`](../03-Workflows) cho phần hành vi chi tiết.

## 8. Chốt: single-user, không phải "1–2 role" (2026-09-10)

Xuất phát từ một câu hỏi tưởng chừng không liên quan — chọn DB rẻ/free cho AmberX — cuộc trao đổi dẫn tới việc siết lại quyết định ở §6.2 item 1 cho chính xác hơn:

| Câu hỏi | Kết luận |
|---|---|
| DB nào rẻ/free phù hợp? | **Neon + Cloudflare R2** cho P0; chi tiết và các phương án khác ở [02 §3.1](02-infrastructure-cost-and-database-choice.md). Lưu ý: lựa chọn SQLite (Turso, Cloudflare D1) **bị loại** vì không có RLS/role trong DB và khó rời đi *(đính chính 2026-09-11: trước ghi "vì không có `pgvector`" — sai với Turso)*. Bảng điểm đầy đủ: [`06-Database-Reference`](../06-Database-Reference/README.md) |
| Retention 180–365 ngày có giúp nhẹ DB không? | Có, nhất là file CV gốc trong object storage; cần partition theo thời gian để xoá thật sự giải phóng dung lượng, không chỉ đánh dấu xoá |
| Multi-user hay single-user tốt hơn cho việc build? | **Single-user** — vì đây thực tế là cách sản phẩm đang được dùng (1 người), và schema đã hỗ trợ sẵn `organization_id`/`role` nên không tốn gì để giữ nguyên |
| Single-user có tốn effort để "sửa" không? | Không — ở giai đoạn chưa có code, single-user là *bớt việc* (không cần build RBAC enforcement, team-scoping, UI theo role), không phải sửa lại |

**Quyết định cuối:** P0 chạy đúng **một account** (`admin`), không phải "1–2 role" như câu chữ gốc ở §6.2. Schema, privacy controls, và audit trail giữ nguyên đầy đủ như spec gốc — chỉ phần enforcement/UI cho nhiều người dùng bị hoãn. Đã phản ánh vào [`02-BA-Specification/00-product-vision-and-scope.md` §8.1](../02-BA-Specification/00-product-vision-and-scope.md), cùng ghi chú tương ứng ở file [07](../02-BA-Specification/07-security-compliance-and-data-governance-spec.md), [01](../02-BA-Specification/01-functional-architecture-overview.md), [09](../02-BA-Specification/09-ux-ui-and-screen-spec.md), workflow [03-Workflows/04](../03-Workflows/04-timeframe-reporting-workflow.md), persona doc [01-User-Requirements/00](../01-User-Requirements/00-overview-and-personas.md), và cả hai bản [User Guide](../04-User-Guide).

Mốc chuyển sang multi-user (đặt tên **P1.5 — Multi-user**) là khi có người dùng thứ hai thật sự cần vào hệ thống — không phải một ngày định trước.

## 9. Nguồn ứng viên & hiệu quả JD: có vi phạm quyết định "không sourcing" không? (2026-11-09)

Câu hỏi: muốn biết job nào có nhiều/ít ứng viên ở thành phố, vùng, nước nào; job nào dễ/khó tuyển; nguồn ứng viên tăng hay giảm; và JD viết thế nào thì nhận được nhiều ứng viên. Nghe giống "Talent Market Intelligence" của JoSe, là thứ §4 đã loại.

| Câu hỏi | Kết luận |
|---|---|
| Có cần crawl job board / LinkedIn để trả lời không? | **Không.** Mọi con số tính từ CV mà tổ chức **đã nhận** (upload-first), nên chi phí vẫn bị chặn trên như §4.1 |
| Vậy số liệu "toàn thị trường" lấy ở đâu? | Bảng `market_benchmark` do admin **nhập tay** từ báo cáo công bố (TopDev, VietnamWorks/Navigos...), luôn ghi nguồn, kỳ và độ tin cậy; hiển thị tách riêng, **không** trộn vào công thức nội bộ |
| Có tốn thêm chi phí AI không? | Không. Phân tích nguồn ứng viên là SQL/aggregate thuần. JD Check là rule-based; gợi ý viết lại JD bằng Claude là tuỳ chọn, chỉ gửi JD (đã quét PII), không gửi dữ liệu ứng viên |
| Rủi ro pháp lý / quyền riêng tư? | Chỉ dùng thành phố đang sống (đã khái quát hoá); bỏ hẳn quê quán / hộ khẩu; ẩn nhóm < 5 người; số liệu nguồn ứng viên **không bao giờ** ảnh hưởng điểm của một ứng viên |
| Có cần dữ liệu lịch sử trước khi dùng được không? | Có, cho phần phân tích (P1). Vì vậy phải bắt đầu **ghi** ngày đăng, kênh đăng, hình thức làm việc và "toàn bộ hay đã lọc" từ P0, không bổ sung ngược được |

**Quyết định:** đưa tính năng vào dưới dạng **phân tích trên dữ liệu của chính tổ chức + benchmark tham khảo nhập tay**, không phải sourcing. Spec: [`02-BA-Specification/14`](../02-BA-Specification/14-talent-supply-and-jd-effectiveness-spec.md); yêu cầu FR-020 – FR-022; workflow [`03-Workflows/05`](../03-Workflows/05-talent-supply-and-jd-check-workflow.md); số liệu tham khảo và nguồn: [03](03-talent-supply-and-jd-market-reference.md). Phân pha: trường dữ liệu ở P0, JD Check ở P0.5, phân tích ở P1, mô hình thống kê ở P2.

## 10. CV viết thế nào thì có offer: có dùng để chấm điểm không? (2026-11-09)

Câu hỏi: muốn biết CV viết thế nào thì có offer, viết thế nào thì không. Rủi ro là tính năng này biến thành một "điểm chất lượng CV" ngầm, phạt người viết CV kém dù họ đủ năng lực, hoặc khuếch đại thiên kiến (khoảng trống nghề nghiệp, ảnh, tên công ty / trường).

| Câu hỏi | Kết luận |
|---|---|
| Có thêm chi phí AI không? | **Không.** Tín hiệu CV tính tất định từ dữ liệu đã có sau khi chấm điểm; báo cáo là SQL trên `cv_signal_snapshot` × `pipeline_event` |
| Có dùng tín hiệu CV để cộng / trừ điểm không? | **Không bao giờ** (`SPEC-CVS-007`, `SPEC-SCORE-010`). Nếu thấy một tín hiệu nội dung quan trọng, recruiter tự thêm tiêu chí qua luồng cấu hình có version và audit |
| Có hiện "điểm chất lượng CV" cho từng ứng viên không? | **Không** (`SPEC-CVS-008`): đó sẽ là một điểm ngầm nằm ngoài chuỗi giải thích |
| Làm sao tách "CV viết tốt" khỏi "ứng viên giỏi"? | Luôn so sánh **trong cùng band điểm** (score-adjusted lift) và hiện bên cạnh số thô cùng cỡ mẫu |
| Khoảng trống, ảnh, công ty / trường nổi tiếng dùng thế nào? | Là tín hiệu "proxy", chỉ dùng trong bảng kiểm tra thiên kiến cho admin; chênh ≤ 0,8× ở cùng mức điểm là phát hiện công bằng, được audit |
| Có gửi góp ý viết CV cho ứng viên không? | Không. Sản phẩm không gửi gì ra ngoài (§4) |
| Khi nào dùng được? | Ghi `cv_signal_snapshot` từ P0; báo cáo ở P1. Offer ít, nên với 1 người dùng thường cần 6–12 tháng dữ liệu cho mỗi nhóm ngành |

**Quyết định:** đưa vào như **phân tích nhóm trên dữ liệu của chính tổ chức + kiểm tra thiên kiến**, không phải công cụ chấm CV. Spec: [`02-BA-Specification/15`](../02-BA-Specification/15-cv-signals-and-hiring-outcome-spec.md); yêu cầu FR-023 – FR-024; workflow [`03-Workflows/06`](../03-Workflows/06-cv-signals-and-outcome-workflow.md); nghiên cứu tham khảo: [04](04-cv-signals-and-offer-reference.md).
