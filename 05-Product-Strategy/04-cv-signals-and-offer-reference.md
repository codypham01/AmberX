# 04 — Tham chiếu: CV viết thế nào thì có / không có offer

> Bản tiếng Anh: [04-cv-signals-and-offer-reference_EN.md](04-cv-signals-and-offer-reference_EN.md). Hai bản có cùng nội dung; sửa bản này thì sửa bản kia trong cùng lần.

## 1. Mục đích

Tổng hợp nghiên cứu bên ngoài làm **bối cảnh** cho tính năng phân tích "tín hiệu CV ↔ kết quả tuyển" trong [`02-BA-Specification/15`](../02-BA-Specification/15-cv-signals-and-hiring-outcome-spec.md). Tài liệu trả lời ba câu hỏi:

1. CV viết thế nào thì dễ được mời phỏng vấn và nhận offer hơn?
2. CV viết thế nào thì dễ bị loại?
3. Trong những yếu tố đó, cái nào **phản ánh năng lực thật**, cái nào chỉ là **cách người đọc phản ứng** (và có thể là thiên kiến)?

> **Nguyên tắc dùng tài liệu này:** offer là quyết định của con người sau phỏng vấn. CV viết tốt thường đi kèm ứng viên giỏi, nên "CV kiểu X được nhiều offer hơn" phần lớn đang đo năng lực, không phải cách viết. Vì vậy spec 15 luôn so sánh **trong cùng một mức điểm** (score-adjusted lift). Mọi kết quả chỉ là mối liên hệ, không phải quan hệ nhân quả. AmberX **không** dùng các tín hiệu này để tự động cộng hay trừ điểm.

Ngày tổng hợp: 2026-11-09. Mức tin cậy dùng chung với [03](03-talent-supply-and-jd-market-reference.md): 🟢 dữ liệu nền tảng · 🟡 nghiên cứu có bình duyệt / khảo sát · 🔴 thứ cấp, phải kiểm tra bản gốc.

## 2. Bằng chứng bên ngoài

### 2.1 Những gì làm tăng cơ hội

| Yếu tố CV | Tác động | Nguồn | Tin cậy |
|---|---|---|---|
| **Không lỗi chính tả** | Lỗi nhiều khiến xác suất được mời phỏng vấn giảm 18,5 điểm %, chỉ vài lỗi cũng giảm 7,3 điểm %. Khoảng một nửa mức phạt đến từ việc nhà tuyển dụng suy ra ứng viên kém cẩn thận, kém năng lực | Sterkens và cộng sự, "Costly Mistakes" ([IZA DP 14614](https://iza.org/publications/dp/14614/imprint)), thí nghiệm với 445 nhà tuyển dụng thật | 🟡 (thí nghiệm kịch bản, không phải tuyển thật) |
| **Bố cục rõ, dễ quét** | Lần đọc đầu trung bình ~7,4 giây, tập trung vào chức danh và tiêu đề mục. Bố cục rối, nhiều cột, câu dài bị đọc kém hơn | Ladders eye-tracking 2018, qua [HR Dive](https://www.hrdive.com/news/eye-tracking-study-shows-recruiters-look-at-resumes-for-7-seconds/) | 🔴 (phương pháp công bố sơ sài) |
| **Viết theo đúng vị trí** (chức danh, kỹ năng khớp JD) | Nhiều blog báo tỉ lệ phản hồi cao hơn khi CV được "may đo" cho từng JD, nhưng con số dao động rất rộng | Tổng hợp blog, ví dụ [scale.jobs](https://blog.scale.jobs/resume-changes-that-improve-callback-rates-fast), [Mirrai Careers](https://mirrai-career.pages.dev/insights/how-to-make-a-resume) | 🔴 không dùng làm benchmark |
| **Thành tích có số liệu** | Được nhắc nhất quán là yếu tố tích cực ("giảm 18% downtime" thay vì "phụ trách bảo trì"). Chưa tìm thấy nghiên cứu có đối chứng | Như trên; bài tư vấn trên [VnExpress](https://vnexpress.net/loi-thuong-gap-trong-cv-xin-viec-4270845.html) | 🔴 |
| **Giải thích khoảng trống** | Có giải thích nhận nhiều phản hồi hơn không giải thích (ví dụ 25,6% so với 23,3% trong một thí nghiệm). Ghi số năm làm việc thay cho ngày tháng giúp người quay lại làm việc sau thời gian chăm con được gọi nhiều hơn | Namingit ([ASHEcon 2018](https://ashecon.confex.com/ashecon/2018/webprogram/Paper5280.html)); Kristal và cộng sự, thực nghiệm thực địa N = 9.022 ([Exeter](https://news-archive.exeter.ac.uk/2022/december/articles/modifiedcvscanhelpworking.html)) | 🟡 |

### 2.2 Những gì làm giảm cơ hội, nhưng KHÔNG nên quan trọng

| Yếu tố | Bằng chứng | Nguồn | AmberX xử lý thế nào |
|---|---|---|---|
| **Tên ứng viên** | CV có tên "da trắng" nhận nhiều hơn 50% cuộc gọi so với cùng CV mang tên "người Mỹ gốc Phi" | Bertrand & Mullainathan (2004), *American Economic Review* ([NBER w9873](https://nber.org/system/files/working_papers/w9873/w9873.pdf)) | Tên bị thay bằng mã `CAND-…` trước khi AI đọc |
| **Ảnh** | Hiệu ứng ngoại hình nhỏ (~6 điểm %) nhưng ảnh làm lộ dân tộc, tôn giáo (ví dụ khăn trùm đầu) và gây chênh lệch lớn | Nghiên cứu Đức, Hà Lan, Tây Ban Nha ([UPF 2024](https://repositori.upf.edu/server/api/core/bitstreams/8fa06109-a998-46fd-890d-2afa1cb02bcc/content)); lưu ý phương pháp: [Rich](https://researchportal.port.ac.uk/en/publications/do-photos-help-or-hinder-field-experiments-of-discrimination/) | Ảnh bị gỡ ở Privacy Gate; chỉ ghi nhận "có ảnh" để kiểm tra công bằng |
| **Khoảng trống dài** | Khả năng được gọi giảm mạnh trong 8 tháng thất nghiệp đầu tiên | Kroft, Lange & Notowidigdo (2013), *Quarterly Journal of Economics*; chưa mở bản gốc trong lần tổng hợp này 🟡 | Chỉ dùng trong bảng kiểm tra thiên kiến; không bao giờ là lời khuyên trừ điểm |
| **Tên công ty / trường nổi tiếng** | Được người đọc đánh giá cao dù không phản ánh trực tiếp năng lực (blog, nghiên cứu nhỏ của interviewing.io) | qua [Mirrai Careers](https://mirrai-career.pages.dev/insights/how-to-make-a-resume) | Là tín hiệu "proxy", chỉ hiện trong bảng kiểm tra thiên kiến |

**Bài học chính:** nhiều yếu tố khiến CV "không được gọi" thật ra là **thiên kiến của người đọc**, không phải năng lực. Đó là lý do spec 15 tách riêng nhóm tín hiệu "proxy" và chỉ dùng chúng để phát hiện thiên kiến (§7), không bao giờ để khuyên ứng viên hay chấm điểm.

### 2.3 Bối cảnh Việt Nam

Không tìm thấy khảo sát nhà tuyển dụng Việt Nam nào có số liệu cụ thể về CV. Các bài tư vấn của [TopCV](https://www.topcv.vn/bang-kiem-tra-loi-cv), [VietnamWorks](https://www.vietnamworks.com/hrinsider/vi-sao-nha-tuyen-dung-khong-chon-ban.html), [VnExpress](https://vnexpress.net/bon-loi-khi-viet-cv-4437822.html) lặp lại các điểm giống nghiên cứu quốc tế: dùng một CV cho mọi vị trí, mục tiêu nghề nghiệp chung chung, chỉ liệt kê đầu việc mà không nêu kết quả, mẫu CV quá cầu kỳ. Riêng **ảnh đại diện** còn tranh cãi; VietnamWorks cho rằng ảnh tạo thiện cảm. 🔴 (tư vấn, không có số liệu)

## 3. Với AmberX: CV viết thế nào thì được chấm điểm đúng năng lực

Phần này không phải nghiên cứu bên ngoài mà là **cách AmberX chấm điểm** ([spec 03](../02-BA-Specification/03-scoring-and-weighting-engine-spec.md)). Nó giải thích vì sao cùng một năng lực mà hai CV có thể nhận điểm khác nhau:

| Cách CV ghi | AmberX hiểu là | Điểm tiêu chí |
|---|---|---|
| "7 năm triển khai SAP EAM, 3 dự án S/4HANA" | `cv_explicit`, khớp | 100 |
| Chỉ ghi chức danh "SAP Consultant", không nói module | `ai_inferred`, suy luận | Tối đa 70 |
| Không nhắc tới | `unknown` | 50 (trung tính, không tính vào evidence coverage) |
| Có ghi, nhưng thấp hơn yêu cầu | `partially_matched` | 40–80 |

Vì vậy, với người tuyển: một ứng viên giỏi nhưng viết CV mơ hồ sẽ có **evidence coverage thấp** và **confidence thấp**, chứ không bị điểm 0. Màn hình Why NOT ghi rõ "cần xác minh", không ghi "không đạt". Nên hỏi lại ứng viên thay vì loại.

## 4. Tổng hợp: CV kiểu nào có / không có offer

| Thường đi kèm **có offer** | Thường đi kèm **không có offer** | Không nên ảnh hưởng (nhưng hay ảnh hưởng) |
|---|---|---|
| Ghi rõ số năm, công cụ, module, chứng chỉ (bằng chứng trực tiếp) | Chỉ liệt kê kỹ năng, không gắn với dự án nào | Tên, ảnh, tuổi, giới tính, quê quán |
| Thành tích có số liệu | Mô tả đầu việc chung chung | Khoảng trống nghề nghiệp (chăm con, ốm, nghĩa vụ) |
| Chức danh và kinh nghiệm gần đây khớp vị trí | CV dùng chung cho mọi vị trí | Tên công ty / trường "nổi tiếng" |
| Bố cục chuẩn, ngày tháng nhất quán | Nhiều lỗi chính tả, ngày tháng chồng chéo | Ngôn ngữ CV khác JD (nếu job không yêu cầu ngôn ngữ đó) |

Cột thứ ba là việc của **người tuyển**, không phải của ứng viên. Spec 15 §7 kiểm tra xem, với cùng mức điểm, những yếu tố này có làm thay đổi tỉ lệ phỏng vấn hoặc offer trong chính tổ chức bạn không.

## 5. Những gì chưa chắc chắn

| # | Mục | Việc cần làm |
|---|---|---|
| 1 | Các con số "may đo CV tăng X lần phản hồi" chỉ có nguồn blog | Không nhập vào `market_benchmark` |
| 2 | Ladders 7,4 giây công bố phương pháp sơ sài | Chỉ dùng làm minh hoạ |
| 3 | Nghiên cứu lỗi chính tả là thí nghiệm kịch bản ở Bỉ, tiếng Hà Lan | Không suy ra cho CV tiếng Việt; spec 15 hoãn chỉ số lỗi chính tả sang P2 |
| 4 | Gần như không có nghiên cứu nào đo đến **offer**; hầu hết đo **lời mời phỏng vấn** | Dữ liệu nội bộ (spec 15 §5) là nguồn duy nhất cho offer |
| 5 | Chưa có khảo sát Việt Nam có số liệu | Tìm báo cáo TopCV / VietnamWorks có phần thống kê CV |

## 6. Liên hệ

- [`02-BA-Specification/15-cv-signals-and-hiring-outcome-spec.md`](../02-BA-Specification/15-cv-signals-and-hiring-outcome-spec.md): định nghĩa tín hiệu, công thức, luật hiển thị
- [`03-Workflows/06-cv-signals-and-outcome-workflow.md`](../03-Workflows/06-cv-signals-and-outcome-workflow.md): luồng thao tác
- [03-talent-supply-and-jd-market-reference.md](03-talent-supply-and-jd-market-reference.md): phía JD và nguồn ứng viên theo vùng
- [00-strategic-direction-decision-log.md](00-strategic-direction-decision-log.md) §10: vì sao tính năng này không dùng để chấm điểm
