# 03 — Tham chiếu thị trường: Cung ứng viên theo khu vực & Cách viết JD

> Bản tiếng Anh: [03-talent-supply-and-jd-market-reference_EN.md](03-talent-supply-and-jd-market-reference_EN.md). Hai bản có cùng nội dung; sửa bản này thì sửa bản kia trong cùng lần.

## 1. Mục đích

Tổng hợp nghiên cứu bên ngoài làm **bối cảnh** cho tính năng phân tích nguồn ứng viên và hiệu quả JD trong [`02-BA-Specification/14`](../02-BA-Specification/14-talent-supply-and-jd-effectiveness-spec.md). Tài liệu này trả lời bốn câu hỏi:

1. Ứng viên cho từng loại job thường tập trung ở khu vực, thành phố, nước nào?
2. Job nào dễ tuyển, job nào khó tuyển?
3. Nguồn ứng viên đang tăng hay giảm?
4. Viết JD như thế nào thì nhận được nhiều (hoặc ít) ứng viên?

> **Nguyên tắc dùng tài liệu này:** số liệu bên ngoài chỉ để định hướng, không thay cho dữ liệu của chính tổ chức. Trong sản phẩm, các số liệu này nằm ở khối "Thị trường bên ngoài", luôn ghi nguồn và kỳ báo cáo, và không trộn vào công thức tính trên dữ liệu nội bộ (spec 14 §10). AmberX **không** crawl job board để lấy số này. Đây là ranh giới đã chốt ở [00 §4](00-strategic-direction-decision-log.md).

Ngày tổng hợp: 2026-11-09. Mức tin cậy của từng nguồn:

| Mức | Nghĩa |
|---|---|
| 🟢 Dữ liệu nền tảng | Báo cáo của chính job board hoặc nền tảng, dựa trên tin đăng của họ. Đáng tin trong phạm vi nền tảng đó, không phải toàn thị trường |
| 🟡 Nghiên cứu / khảo sát | Nghiên cứu học thuật có bình duyệt, hoặc khảo sát người tìm việc (người được hỏi tự khai) |
| 🔴 Thứ cấp | Blog hoặc trang tổng hợp trích lại nguồn khác. **Phải kiểm tra bản gốc** trước khi đưa vào `market_benchmark` |

## 2. Ứng viên ở đâu — theo khu vực / thành phố / nước

### 2.1 Việt Nam: mức tập trung theo thành phố

| Chỉ số | Giá trị | Kỳ | Nguồn | Tin cậy |
|---|---|---|---|---|
| Tỉ lệ developer IT theo thành phố | TP.HCM ~59%, Hà Nội ~35%, Đà Nẵng ~4% | 2024–2025 | [TopDev Vietnam IT Market Report 2024–2025](https://shiftasia.com/wp-content/uploads/2024/12/TopDev_VietnamITMarketReport2024_2025_VietnamITTechTalentLandscape.pdf) | 🟢 (bản PDF trích xuất bị lỗi một phần, cần đối chiếu lại) |
| Như trên, kỳ trước | TP.HCM ~56,7%, Hà Nội ~33,8%; hơn 90% ở 2 thành phố lớn | 2023 | [TopDev Vietnam Tech Talents Report 2023](https://topdev.vn/TopDev_VietnamITMarketReport2023_VietnamTechTalentsReport.pdf) | 🟢 |
| Chỉ số nhu cầu tuyển dụng: Hà Nội vượt TP.HCM | Hà Nội 130,8 điểm; toàn quốc 125,5 | Q2/2026 | [VietnamWorks — Báo cáo Q2/2026](https://www.vietnamworks.com/hrinsider/bao-cao-thi-truong-tuyen-dung-q2-2026-vietnamworks.html) | 🟢 |
| Hà Nội dẫn đầu về số tin đăng, TP.HCM phục hồi nhanh hơn | Toàn quốc 122,3 điểm (+5,4% so với Q1/2025) | Q1/2026 | [VietnamWorks — Báo cáo Q1/2026](https://www.vietnamworks.com/hrinsider/bao-cao-thi-truong-tuyen-dung-viet-nam-quy-1-2026.html) | 🟢 (dựa trên tin đăng của hơn 19.000 doanh nghiệp) |
| Đà Nẵng | Chưa tìm thấy chỉ số riêng trong các báo cáo trên | — | — | — |

**Đọc số liệu thế nào:**
- Với **job công nghệ, chuyên môn cao** (SAP, IT): ứng viên tập trung rất mạnh ở TP.HCM và Hà Nội. Tuyển ở Đà Nẵng hoặc tỉnh khác thường phải dựa vào **ứng viên sẵn sàng chuyển nơi ở** hoặc **remote**. Đây là lý do spec 14 tách riêng chỉ số "Relocatable supply".
- **Nhu cầu** (tin đăng) và **nguồn cung** (ứng viên) là hai thứ khác nhau: Hà Nội có nhiều tin đăng nhất không có nghĩa là có nhiều ứng viên nhất cho job của bạn.

### 2.2 Bẫy dữ liệu: sáp nhập tỉnh năm 2025

Từ 1/7/2025, Việt Nam còn 34 đơn vị cấp tỉnh (Nghị quyết 202/2025/QH15) và bỏ cấp huyện. TP.HCM nhập thêm Bình Dương và Bà Rịa–Vũng Tàu; Đà Nẵng nhập Quảng Nam ([Vietnam Briefing](https://www.vietnam-briefing.com/news/vietnams-government-introduces-official-plan-for-provincial-mergers.html), [Tuổi Trẻ News](https://news.tuoitre.vn/legislature-approves-mergers-to-reduce-vietnams-cities-provinces-to-34-103250612173225559.htm)).

Hệ quả cho phân tích:
- Nếu so "nguồn ứng viên TP.HCM" trước và sau 7/2025 mà không quy đổi, sẽ thấy một bước nhảy giả do phần Bình Dương được cộng vào.
- CV vẫn sẽ ghi "Bình Dương", "Quảng Nam", "Quận 1" trong nhiều năm nữa.
- Vì vậy spec 14 §4.1 yêu cầu bảng `location_reference` có `legacy_units` và luật LOC-2 (cùng một taxonomy cho cả hai kỳ so sánh).

### 2.3 Ngoài Việt Nam

Chưa có nguồn đối chiếu đáng tin cho các thị trường khác (Singapore, Thái Lan, Malaysia) trong lần nghiên cứu này. Khi tổ chức tuyển ở các nước đó, admin nhập benchmark vào `market_benchmark` kèm nguồn.

## 3. Job nào dễ tuyển, job nào khó tuyển, đang tăng hay giảm

### 3.1 Tín hiệu thị trường Việt Nam 2026

| Nhóm ngành | Tín hiệu | Kỳ | Nguồn | Tin cậy |
|---|---|---|---|---|
| Kế toán / Kiểm toán | Nhu cầu +56,7% so với cùng kỳ (mức tăng mạnh nhất) | Q2/2026 | [Navigos — VietnamWorks Q2/2026](https://www.navigosgroup.com/news/vietnamworks-releases-the-q2-2026-hiring-market-report/) | 🟢 |
| Kiến trúc / Xây dựng | ~+42% so với cùng kỳ; dẫn đầu tăng trưởng Q1 (+28,7%) | Q1–Q2/2026 | Navigos Q2/2026; VietnamWorks Q1/2026 | 🟢 |
| Kinh doanh / Bán hàng | Một trong ba nhóm dẫn dắt nhu cầu toàn quốc | Q2/2026 | Navigos Q2/2026 | 🟢 |
| Marketing / Quảng cáo / Truyền thông | Nhu cầu giảm mạnh nhất, nhưng **cạnh tranh giữa ứng viên khốc liệt nhất**: nhiều người tìm việc, ít tin đăng | Q1–Q2/2026 | Navigos Q2/2026 | 🟢 |
| CNTT / Viễn thông | Nhu cầu giảm so với cùng kỳ ở Q1/2026; đứng thứ 4 tại Hà Nội ở Q2 | Q1–Q2/2026 | [Navigos Q1/2026](https://www.navigosgroup.com/news/vietnamworks-releases-the-q1-2026-hiring-market-report/), VietnamWorks Q2/2026 | 🟢 |
| Sản xuất / Kỹ thuật (FDI) | Đơn tuyển +~70% so với cùng kỳ trong H1/2026 | H1/2026 | [InvestVietnam blog](https://blog.investvietnam.co/vietnam-recruitment-trends-h1-2026-market-outlook/); bối cảnh FDI: [The Investor](https://theinvestor.vn/fdi-shaping-vietnams-labor-market-in-2026-expert-d18570.html) | 🔴 |
| Ứng viên chủ động tìm việc | 42% ứng viên đang chủ động tìm việc mới | 2026 | Khảo sát Navigos | 🟡 |

### 3.2 Cách hiểu "dễ / khó tuyển"

Từ góc nhìn người tuyển, "dễ tuyển" là **nhiều ứng viên đạt chuẩn trên mỗi vị trí**, không chỉ là nhiều CV. Từ các tín hiệu trên có thể rút ra:

| Kiểu thị trường | Ví dụ 2026 | Hệ quả cho recruiter |
|---|---|---|
| Cầu thấp, cung nhiều | Marketing / truyền thông | Dễ có nhiều CV; khó ở khâu **lọc** → AmberX tiết kiệm nhiều thời gian nhưng chi phí AI theo CV cao. Nên viết JD chặt hơn |
| Cầu tăng nhanh | Kế toán, xây dựng, sản xuất FDI | Cạnh tranh giành ứng viên → time-to-hire và tỉ lệ từ chối offer tăng. JD nên rõ lương, rõ hình thức làm việc |
| Chuyên môn hẹp, cung tập trung ở 2 thành phố | SAP / IT chuyên sâu | Khó tuyển theo nghĩa thiếu nguồn; tuyển ngoài TP.HCM/Hà Nội gần như phải dựa vào ứng viên chuyển nơi ở hoặc remote |

Spec 14 §6 biến cách hiểu này thành **Hiring Difficulty Index**, tính trên dữ liệu của chính tổ chức. Chỉ số này tách thành 4 thành phần để thấy *vì sao* khó: ít nguồn, yêu cầu quá chặt, chậm, hay bị từ chối offer.

## 4. Viết JD thế nào thì nhiều / ít ứng viên

### 4.1 Bằng chứng bên ngoài

| Yếu tố JD | Tác động lên số ứng viên | Nguồn | Tin cậy |
|---|---|---|---|
| **Nêu mức lương** | 91% người được hỏi (Mỹ) nói khoảng lương trong tin ảnh hưởng đến quyết định ứng tuyển | Khảo sát LinkedIn, qua [Search Engine Journal](https://www.searchenginejournal.com/linkedin-data-91-of-applicants-want-salary-range-in-job-posting/479267/) | 🟡 (tự khai) |
| Nêu mức lương | Tỉ lệ tin đăng có lương trên Indeed tăng gấp đôi trong vài năm, kể cả ở nơi không bắt buộc | [Money.com về Indeed Hiring Lab](https://money.com/job-posts-include-salary-ranges-indeed) | 🟢 |
| Nêu mức lương | "Tin có lương nhận thêm 40–75% đơn" | Blog trích lại Indeed, chưa tìm được bản gốc | 🔴 không dùng làm benchmark |
| **Remote / linh hoạt** | Ở Mỹ năm 2022, job remote chiếm ~20% tin đăng nhưng nhận ~50% số đơn | LinkedIn Global Talent Trends, qua [CNBC](https://www.cnbc.com/2022/11/02/is-the-era-of-flexible-working-over-linkedin-data-shows-it-might-be-.html), [Fortune](https://fortune.com/2024/01/29/remote-jobs-scarce-many-applications-labor-market-linkedin-report/) | 🟢 (thị trường Mỹ) |
| **Độ dài JD** | JD ngắn có tỉ lệ ứng tuyển cao hơn JD dài, nhưng mức chênh nhỏ | Nghiên cứu LinkedIn 2018, qua [HeroHunt](https://www.herohunt.ai/job-posting-checker/) | 🔴 |
| **Từ ngữ mang màu giới tính** | JD dùng nhiều từ "nam tính" (cạnh tranh, quyết liệt, thống trị…) làm phụ nữ thấy job kém hấp dẫn, do cảm giác "không thuộc về" | Gaucher, Friesen & Kay (2011), *Journal of Personality and Social Psychology* 101(1) — [Duke Fuqua](https://www.fuqua.duke.edu/duke-fuqua-insights/employment-ad-gender-roles) | 🟡 (có bình duyệt) |
| **Danh sách yêu cầu dài** | Có thể khiến một bộ phận ứng viên không nộp đơn khi chưa đáp ứng đủ 100% | Tara Mohr (HBR, 2014), chỉ tìm thấy qua trích dẫn thứ cấp | 🔴 cần đọc bản gốc |

### 4.2 Pháp lý Việt Nam: những gì KHÔNG được viết

- Bộ luật Lao động 2019 nghiêm cấm phân biệt đối xử trong lao động (Điều 8; định nghĩa tại khoản 8 Điều 3). Tin tuyển dụng ghi kiểu "chỉ tuyển nam dưới 30 tuổi" cho vị trí không có yêu cầu đặc thù là có dấu hiệu vi phạm ([Thư viện Pháp luật](https://thuvienphapluat.vn/lao-dong-tien-luong/phan-biet-doi-xu-trong-lao-dong-co-bi-cam-trong-cong-ty-khong-20243.html), [Luật Minh Khuê](https://luatminhkhue.vn/muc-phat-khi-phan-biet-tuyen-dung-lao-dong.aspx)).
- **Mức phạt chưa chốt được:** các nguồn trích hoặc Nghị định 12/2022/NĐ-CP, hoặc Nghị định 125/2021/NĐ-CP (bình đẳng giới). Cần Legal đối chiếu văn bản gốc trước khi đưa con số phạt vào sản phẩm. Vì vậy spec 14 JC-1 chỉ trích Điều 8 BLLĐ, không ghi mức phạt.
- Đây là lý do spec 14 coi các cụm từ về tuổi, giới tính, ngoại hình, hôn nhân, quê quán là **lỗi tuân thủ cần sửa**, không phải "đòn bẩy để tăng số ứng viên".

### 4.3 Hướng dẫn viết JD (rút ra cho recruiter)

| Muốn | Nên | Tránh |
|---|---|---|
| **Nhiều ứng viên đạt chuẩn hơn** | Nêu khoảng lương; nêu rõ hình thức làm việc (onsite / hybrid / remote) và địa điểm; giữ yêu cầu *bắt buộc* ở mức thật sự cần (khoảng ≤5), phần còn lại để *ưu tiên*; tiêu đề ngắn, đúng tên vị trí thị trường hay dùng; mô tả công việc cụ thể (dự án, trách nhiệm) | Ghi "lương thoả thuận"; liệt kê 10–15 yêu cầu bắt buộc; đòi số năm kinh nghiệm không khớp cấp bậc (Junior mà đòi 5 năm) |
| **Ít CV không liên quan hơn** (giảm chi phí lọc) | Ghi rõ 2–3 yêu cầu loại thật sự (ví dụ "bắt buộc S/4HANA"); nói rõ địa điểm và việc có hỗ trợ chuyển nơi ở hay không; mô tả mức độ seniority bằng trách nhiệm cụ thể | Tiêu đề chung chung ("Chuyên viên IT"); JD quá ngắn, không nói công việc làm gì |
| **Hợp pháp và công bằng** | Mô tả năng lực cần cho công việc | Giới hạn tuổi, giới tính, ngoại hình, hôn nhân, quê quán / hộ khẩu, sức khoẻ không gắn với nhiệm vụ |

**Lưu ý quan trọng với AmberX:** nhiều ứng viên không phải lúc nào cũng tốt. Chi phí chấm điểm của AmberX tăng theo số CV, nên mục tiêu của JD là **nhiều ứng viên đạt chuẩn**, không phải nhiều CV. Vì thế spec 14 (JE-4) hiển thị số ứng viên đạt chuẩn trong 14 ngày đầu (Q14) với độ nổi bật ngang số CV nhận được (A14).

## 5. Những gì chưa chắc chắn, cần kiểm tra trước khi dùng

| # | Mục | Việc cần làm |
|---|---|---|
| 1 | Số liệu TopDev 2024–2025 (59/35/4) lấy từ bản PDF trích xuất lỗi | Tải PDF gốc của TopDev và đối chiếu |
| 2 | Chưa có số liệu riêng cho Đà Nẵng và các thị trường ngoài Việt Nam | Tìm báo cáo khu vực, hoặc chờ dữ liệu nội bộ |
| 3 | "40–75% thêm đơn khi có lương" và "100% qualified" (Mohr) mới chỉ có nguồn thứ cấp | Không nhập vào `market_benchmark` cho đến khi đọc được bản gốc |
| 4 | Nghị định xử phạt áp dụng cho phân biệt tuyển dụng (12/2022 hay 125/2021) | Legal xác nhận |
| 5 | Phần lớn bằng chứng về cách viết JD đến từ thị trường Mỹ | Kiểm chứng bằng dữ liệu nội bộ (spec 14 §8) khi đủ số requisition |

## 6. Liên hệ

- [`02-BA-Specification/14-talent-supply-and-jd-effectiveness-spec.md`](../02-BA-Specification/14-talent-supply-and-jd-effectiveness-spec.md): công thức, dữ liệu, luật hiển thị
- [`03-Workflows/05-talent-supply-and-jd-check-workflow.md`](../03-Workflows/05-talent-supply-and-jd-check-workflow.md): luồng thao tác
- [00-strategic-direction-decision-log.md](00-strategic-direction-decision-log.md) §9: vì sao tính năng này không vi phạm quyết định "không sourcing"
- Phía CV (CV kiểu nào đi kèm offer): [04-cv-signals-and-offer-reference.md](04-cv-signals-and-offer-reference.md)
