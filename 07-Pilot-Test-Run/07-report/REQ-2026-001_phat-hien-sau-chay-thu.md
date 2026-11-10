# Phát hiện sau lần chạy thử REQ-2026-001 (dữ liệu giả lập)

> Bản tiếng Anh: [REQ-2026-001_findings_EN.md](REQ-2026-001_findings_EN.md). Hai bản có cùng nội dung.

Báo cáo chấm điểm: [REQ-2026-001_bao-cao-cham-diem.md](REQ-2026-001_bao-cao-cham-diem.md). Engine chạy đúng công thức trong `02-BA-Specification/03`, và cả 5 ứng viên đều qua các bất biến T-1, T-2, T-3, T-4, T-7. Các vấn đề dưới đây nằm ở **thiết kế công thức trong spec**, không phải lỗi code.

## Cần quyết định trước khi chạy dữ liệu thật

| # | Phát hiện | Ví dụ trong lần chạy | Gợi ý |
|---|---|---|---|
| 1 | **Độ phủ bằng chứng (Evidence Coverage) không phát hiện được CV mỏng.** Tiêu chí `unknown` bị loại khỏi mẫu số, nên CV càng thiếu thông tin thì coverage càng dễ đạt 100%. | CAND-004 (6/7 tiêu chí không có dữ liệu) vẫn có coverage **100%**. | Hiển thị thêm "x/7 tiêu chí có dữ liệu" bên cạnh coverage, hoặc tính coverage trên tổng số tiêu chí. |
| 2 | **Độ tin cậy (Confidence) quá cao với CV mỏng.** `evidence_directness` = 1/1 kéo điểm lên. | CAND-004 đạt 63, mức **Trung bình**, dù gần như trống. | Thêm luật sàn: nếu `field_completeness` < 0,5 thì level = Thấp. |
| 3 | **Giá trị trung tính 50 cho mục `unknown` cộng điểm "miễn phí".** | CAND-004 được 35/70 điểm từ các mục trống, tổng 65, gần bằng CAND-005 (67,39) là người có chuyên môn rất sát JD. | Giữ 50 nhưng tách riêng phần điểm "chưa xác minh" trên giao diện, hoặc dùng `exclude_and_renormalize` cho một số tiêu chí. |
| 4 | **Điểm bị bão hoà ở 100.** `matched` = 100 nên không phân biệt được 9 năm với 5 năm kinh nghiệm. Spec cũng tự mâu thuẫn: bảng §4.1 ghi `matched` = 100, nhưng ví dụ §7 lại dùng 93 và 92. | CAND-001 = **100/100**. Nếu có nhiều người cùng đạt 100 thì chỉ còn tie-break để phân biệt. | Định nghĩa thang 80–100 cho `matched` theo mức vượt ngưỡng, và sửa spec cho thống nhất. |
| 5 | **Spec chưa có công thức cho `partially_matched`.** Spec chỉ ghi "40–80, do stage tính". | Pilot tự đặt `40 + 40 × tỉ lệ` (tỉ lệ = số năm / ngưỡng, hoặc số kỹ năng khớp / tổng), mặc định 60 cho các tiêu chí còn lại. | Chốt công thức cho từng `metric_type` và ghi vào spec 03. |
| 6 | **Phạt cố định 15% quá nặng so với mức thiếu hụt.** | CAND-005 chỉ thiếu 0,6 năm SAP nhưng bị phạt 79,28 → 67,39, tụt xuống dưới CAND-002 (người chưa có full-cycle). Recruiter thật nhiều khả năng xếp CAND-005 cao hơn. | Phạt theo mức thiếu (ví dụ 3% cho mỗi 0,2 năm thiếu), hoặc đổi luật này thành `warning_only`. **Đây đúng là loại sai lệch mà bộ dữ liệu tham chiếu có xếp hạng tay sẽ bắt được.** |
| 7 | **Địa điểm chỉ chiếm 5% dù có thể là yếu tố loại.** | CAND-005 không chuyển vào TP.HCM chỉ mất 5 điểm. | Nếu JD bắt buộc lên văn phòng, nên là `mandatory_rule` thay vì chỉ là một tiêu chí có trọng số. |
| 8 | **Luật `hard_reject` chấp nhận lời tự khai một câu.** | CAND-004 được tính "Đạt S/4HANA" chỉ nhờ câu "Da lam S/4HANA". | Với luật `hard_reject`, yêu cầu bằng chứng có ngữ cảnh (dự án, năm); nếu không có thì coi là `unknown` → cảnh báo. |

## Quyền riêng tư

| # | Phát hiện | Gợi ý |
|---|---|---|
| 9 | **Năm tốt nghiệp vẫn còn trong bản gửi AI và suy ra được tuổi** (ví dụ "2012", "2017"). Spec che ngày sinh nhưng không che năm tốt nghiệp. | Thêm quy tắc khái quát hoá năm tốt nghiệp vào spec 06, hoặc bỏ năm và chỉ giữ bằng cấp. |
| 10 | Privacy Gate hiện chỉ dùng regex, chưa phát hiện được tên người xuất hiện ở dạng khác (không dấu, viết tắt) hay tên người tham chiếu. | Bổ sung NER khi chạy dữ liệu thật; tạm thời recruiter xem trước bản ẩn danh. |

## Những gì hoạt động đúng như spec

- **Grounding (V4):** bắt được một trích dẫn do "AI" bịa ở CAND-004. Trích dẫn bị loại, tiêu chí bị hạ xuống `unknown`, đúng SPEC-EXPL-004.
- **Loại cứng không ẩn ứng viên:** CAND-003 vẫn hiển thị đầy đủ, xếp cuối và có lý do (SPEC-SCORE-002).
- **Tách điểm khỏi AI:** output AI không chứa trường điểm; chạy lại cho kết quả giống hệt (T-3); đổi ngưỡng band không làm đổi điểm (T-7).
- **Quét PII cả output:** không có tên, email hay số điện thoại nào lọt ra các thư mục 02, 04, 06, 07.

## Giới hạn của lần chạy này

- Output Claude do người làm pilot tự viết theo schema, **chưa gọi Claude thật**. Bước tiếp theo là chạy cùng 5 CV này qua Claude API (hoặc Claude trong folder), rồi so với output giả lập.
- Dữ liệu parser (số năm, địa điểm) cũng được nhập tay.
- Chưa chạy kiểm thử cặp ứng viên giống hệt chuyên môn nhưng khác danh tính (T-6). Engine không đọc dữ liệu danh tính nên về nguyên tắc sẽ đạt, nhưng chưa đo.
