# Công cụ Chấm điểm & Phân tích Ứng viên TA

## Hướng dẫn sử dụng dành cho Nhà tuyển dụng

**Phiên bản 1.0 — MVP một người dùng** · Dành cho: bất kỳ ai đang trực tiếp sàng lọc hôm nay, dùng một tài khoản có toàn quyền

> **Lưu ý về MVP một người dùng:** bản này chạy trên một tài khoản duy nhất — không có "quản trị viên" riêng để bạn nhờ. Mọi thiết lập nhắc tới trong hướng dẫn này (quy tắc quyền riêng tư, mẫu chấm điểm, cấu hình AI) đều do **chính bạn** tự cấu hình, trên cùng tài khoản bạn dùng để sàng lọc. Phân quyền nhiều tài khoản và hiển thị theo team sẽ có ở giai đoạn sau, không phải tính năng bị thiếu.

---

# 1. Công cụ này làm gì

Bạn tải lên **một bản Mô tả công việc (JD)** và **bao nhiêu CV tùy ý**. Công cụ đọc từng CV, đối chiếu với các tiêu chí bạn thiết lập, rồi chấm cho mỗi ứng viên một điểm số mà bạn có thể giải thích được — kèm theo bằng chứng cụ thể.

Công cụ cũng lưu lại toàn bộ hoạt động sàng lọc, nên bạn có báo cáo hiệu suất mà không phải ngồi điền bảng tính.

**Hai điều cần hiểu trước khi bắt đầu:**

**Bạn luôn là người quyết định.** Công cụ chấm điểm và xếp hạng. Nó không bao giờ tự đưa ai vào shortlist, tự loại ai, hay tự ẩn ứng viên đi. Không có gì xảy ra với một ứng viên nếu bạn không bấm.

**AI không bao giờ biết ứng viên là ai.** Trước khi phân tích, công cụ gỡ bỏ tên, ảnh, thông tin liên hệ, địa chỉ, số giấy tờ và ngày sinh. AI chỉ đánh giá "Ứng viên CAND-000412" dựa trên kỹ năng và kinh nghiệm. Bạn vẫn thấy con người thật; AI thì không.

---

# 2. Bản rút gọn trong 5 phút

```text
1.  Tạo vị trí tuyển dụng và tải JD lên        (một lần cho mỗi vị trí)
2.  Kiểm tra tiêu chí và đặt trọng số          (tổng phải đúng 100%)
3.  Thêm CV - một file, nhiều file, cả thư mục, hoặc file ZIP
4.  Chạy phân tích
5.  Xem danh sách xếp hạng và ra quyết định
```

Sau đó, khi quy trình tiến triển, hãy ghi nhận kết quả — phỏng vấn, offer, nhận việc. Đây chính là thứ biến công việc hằng ngày của bạn thành các báo cáo ở mục 11.

---

# 3. Bước 1 — Tạo vị trí tuyển dụng và tải JD lên

| Bạn làm | Ghi chú |
|---|---|
| Bấm **Tạo vị trí tuyển dụng mới** | Điền chức danh, phòng ban, địa điểm, cấp bậc |
| Tải JD lên, **hoặc** dán nội dung JD | Mỗi vị trí một JD — PDF, DOC, DOCX, TXT hoặc XLSX |
| Chờ vài giây | Công cụ đọc JD và bóc tách các yêu cầu |

**Bạn chỉ làm việc này một lần cho mỗi vị trí.** Mọi CV bạn thêm vào sau đó — hôm nay hay tháng sau — đều được đối chiếu với chính JD này. Bạn không bao giờ phải tải JD lại.

Nếu bạn chọn nhiều hơn một file, công cụ sẽ hỏi file nào là JD. Nó không tự đoán.

### Kiểm tra JD (JD Check)

Ngay sau khi đọc xong JD, khung **Kiểm tra JD** liệt kê những điểm nên sửa trước khi đăng tuyển:

| Bạn có thể thấy | Nên làm gì |
|---|---|
| ⛔ **Từ ngữ có thể phân biệt đối xử**: giới hạn tuổi, ưu tiên giới tính, "ngoại hình ưa nhìn", tình trạng hôn nhân, quê quán / hộ khẩu | Xoá đi. Nếu đó thật sự là yêu cầu đặc thù của công việc thì giữ lại và ghi lý do; lý do sẽ được lưu |
| ⚠ Quá nhiều yêu cầu bắt buộc | Chuyển các yêu cầu "có thì tốt" sang mục "ưu tiên". Danh sách bắt buộc dài làm số người đạt chuẩn ít đi |
| ⚠ Chưa ghi hình thức làm việc hoặc địa điểm | Ghi rõ onsite / hybrid / remote và làm ở đâu. Ứng viên ở nơi khác không biết mình có ứng tuyển được không |
| ⚠ Cấu hình chấm điểm có luật bắt buộc mà JD không nhắc tới | Bổ sung vào JD để ứng viên biết |
| ℹ Chưa ghi mức lương | Cân nhắc ghi khoảng lương. Khi đã có dữ liệu, công cụ sẽ cho thấy các JD có ghi lương của bạn đạt kết quả ra sao |

Kiểm tra JD chỉ là gợi ý. Nó không bao giờ chặn bạn và không bao giờ tự sửa JD.

**Nhớ ghi thêm:** ngày đăng tuyển, đăng ở kênh nào, và các CV bạn sắp tải lên là **toàn bộ** ứng viên hay chỉ một nhóm đã lọc trước. Ba thông tin này là đầu vào cho báo cáo "Nguồn ứng viên" về sau, và không thể bổ sung ngược lại.

---

# 4. Bước 2 — Đặt tiêu chí và trọng số

Công cụ đề xuất tiêu chí từ JD. Việc của bạn là kiểm tra lại và quyết định điều gì quan trọng nhất.

| Bạn làm | Vì sao |
|---|---|
| Xem lại các tiêu chí được đề xuất | AI đọc JD; còn bạn hiểu vị trí này |
| Thêm, bớt hoặc đổi tên tiêu chí | Không có gì là cố định |
| Đánh dấu **Bắt buộc**, **Ưu tiên** hoặc **Tùy chọn** | Tiêu chí bắt buộc được xử lý riêng |
| Đặt trọng số | **Tổng phải đúng 100%** — chưa đủ thì chưa đi tiếp được |
| Chọn cách xử lý khi thiếu tiêu chí bắt buộc | Loại · Trừ điểm · Chỉ cảnh báo |

**Ví dụ**

```text
Kinh nghiệm liên quan   30%      Bắt buộc:  5+ năm SAP      -> Trừ 15%
Kỹ năng chuyên môn      25%      Bắt buộc:  S/4HANA         -> Loại
Kinh nghiệm ngành       15%      Bắt buộc:  Tiếng Anh       -> Chỉ cảnh báo
Học vấn                 10%
Chứng chỉ               10%
Địa điểm                 5%
Kỹ năng mềm              5%
                       ----
                       100%
```

**Mẹo:** Bạn có thể đổi trọng số bất cứ lúc nào. Công cụ tính lại toàn bộ ứng viên ngay lập tức — và **không tốn thêm chi phí**, vì nó dùng lại kết quả phân tích đã có.

---

# 5. Bước 3 — Thêm CV

Bốn cách, dùng được bất cứ lúc nào:

| Cách | Thao tác | Dùng khi |
|---|---|---|
| **Một file** | Chọn hoặc kéo thả một file | CV vừa gửi qua email |
| **Nhiều file** | Chọn nhiều file cùng lúc | Một loạt CV gom từ hộp thư |
| **Cả thư mục** | Chọn hoặc kéo thả nguyên thư mục | Thư mục bạn lưu theo vị trí hoặc theo khách hàng |
| **File ZIP** | Tải lên file `.zip` | Khách hàng gửi gói CV đã nén |

**Chấp nhận:** PDF (kể cả bản scan), DOCX, DOC, TXT, và ảnh chụp CV (JPG/PNG).
**Không chấp nhận:** file đặt mật khẩu, ZIP lồng trong ZIP, và file bảng tính — bảng tính là danh sách ứng viên, không phải CV.

### Bạn sẽ thấy gì trước khi tải lên

```text
Tìm thấy 312 file
Đưa vào xử lý 287 CV
Bỏ qua 25 file      18 định dạng không hỗ trợ
                     5 file hệ thống (.DS_Store, file khóa ~$)
                     2 file rỗng
```

Hãy xem bảng tóm tắt này rồi xác nhận. Không có gì được tải lên trước khi bạn xác nhận, và không file nào bị bỏ qua mà không báo cho bạn.

**Cần biết:**
- Thư mục con được tự động đưa vào.
- Cùng một CV hai lần (`CV.pdf` và `CV(1).pdf`) chỉ tính là một ứng viên.
- Bạn có thể đóng trình duyệt — file lớn vẫn tiếp tục tải và tự nối lại nếu rớt mạng.
- Bạn có thể thêm CV vào vị trí đã chấm điểm rồi. CV mới chỉ đơn giản là nhập vào bảng xếp hạng.

---

# 6. Bước 4 — Bước kiểm tra quyền riêng tư

Bước này diễn ra tự động. Bạn không phải làm gì — nhưng nên biết nó làm gì.

**Bị gỡ bỏ trước khi AI nhìn thấy bất cứ thứ gì:**

| Bị gỡ bỏ | Được giữ lại |
|---|---|
| Họ tên → thay bằng `CAND-000412` | Kỹ năng và kỹ năng chuyên môn |
| Email, số điện thoại, tài khoản nhắn tin | Kinh nghiệm và lịch sử làm việc |
| Địa chỉ nhà → chỉ giữ tỉnh/thành và quốc gia | Học vấn và chứng chỉ |
| LinkedIn, Facebook và các link mạng xã hội | Ngoại ngữ |
| Ảnh chân dung | Số năm kinh nghiệm |
| Ngày sinh và tuổi | Tỉnh/thành và quốc gia |
| Hộ chiếu, CCCD/CMND, mã số thuế, tài khoản ngân hàng | Thành tích nghề nghiệp |
| Giới tính, tình trạng hôn nhân, tôn giáo, sức khỏe | |

**Muốn xem tận mắt?** Mở **Xem trước quyền riêng tư** ở bất kỳ ứng viên nào. Bạn sẽ thấy bản gốc và bản sẽ gửi cho AI đặt cạnh nhau. Đây là bản thật sẽ được gửi đi, không phải bản minh họa.

### Nếu một ứng viên bị chặn

Đôi khi có CV không thể làm sạch hoàn toàn — thường là số giấy tờ ở định dạng lạ. Ứng viên đó được đánh dấu **Bị chặn vì quyền riêng tư** và không được phân tích. Những ứng viên còn lại trong lô vẫn chạy bình thường.

Bạn có thể loại ứng viên đó, sửa file gốc rồi tải lại, hoặc tự xem lại quy tắc nhận diện trong mục Cấu hình quyền riêng tư.

---

# 7. Bước 5 — Chạy phân tích

| Nếu bạn có | Bạn làm | Thời gian |
|---|---|---|
| Một ứng viên | Mở ứng viên, bấm **Phân tích** | Vài giây |
| Nhiều ứng viên | Bấm **Phân tích tất cả** | Vài phút — bạn sẽ thấy ước tính trước |

Với một lô lớn, bạn nhận được ước tính thời gian và chi phí trước khi xác nhận. Khi đã chạy, bạn có thể đóng trình duyệt; hệ thống sẽ báo khi xong.

**Khi hoàn tất:**

```text
Đã gửi 287 CV
    279 đã chấm điểm
      4 bị chặn vì quyền riêng tư
      3 không đọc được (PDF chỉ có ảnh)
      1 phân tích thất bại
```

Mọi trường hợp thất bại vẫn hiện ra kèm lý do và nút thử lại. Không có gì biến mất trong im lặng.

---

# 8. Bước 6 — Đọc kết quả

Mỗi ứng viên hiển thị **bốn con số đi cùng nhau**. Chỉ đọc con số đầu tiên là lỗi phổ biến nhất.

| Bạn thấy | Nghĩa là |
|---|---|
| **86 / 100 · Phù hợp cao** | Điểm có trọng số theo tiêu chí của bạn |
| **Độ tin cậy: Cao (84)** | Dữ liệu nền đầy đủ và đáng tin đến mức nào |
| **Mức độ bằng chứng: 83%** | Bao nhiêu phần đến từ chính CV, thay vì do suy luận |
| **⚠ Bắt buộc: cảnh báo** | Một yêu cầu bắt buộc chưa xác nhận được |

**Vì sao điều này quan trọng:** ứng viên 91 điểm với mức bằng chứng 60% thực ra *kém chắc chắn hơn* ứng viên 89 điểm với mức bằng chứng 96%. Người đầu tiên có CV mỏng thông tin, chứ không phải hồ sơ mạnh hơn.

### Bảng phân tích điểm

Bấm vào bất kỳ điểm số nào để xem nó được tạo ra như thế nào:

```text
Kinh nghiệm liên quan  93 x 30%  = 27.90   "7 năm triển khai SAP, 3 dự án"
Kỹ năng chuyên môn     92 x 25%  = 23.00   "Triển khai S/4HANA EAM 2021-2024"
Kinh nghiệm ngành      87 x 15%  = 13.05   "khách hàng sản xuất"
Học vấn                90 x 10%  =  9.00   "Cử nhân Hệ thống thông tin"
Chứng chỉ              70 x 10%  =  7.00   chỉ là suy luận - bị giới hạn
Địa điểm               80 x  5%  =  4.00   TP. Hồ Chí Minh
Kỹ năng mềm            50 x  5%  =  2.50   không nêu trong CV
                                  ------
                                   86.45
```

Mỗi dòng đều kèm trích dẫn nguồn. Nếu hiring manager hỏi "vì sao chọn người này?", câu trả lời đã có sẵn trên màn hình.

### Ba nhãn cần chú ý

| Nhãn | Nghĩa là | Nên xử lý thế nào |
|---|---|---|
| **Từ CV** | Ghi rõ trong chính hồ sơ của ứng viên | Chắc chắn |
| **AI suy luận** | AI tự kết luận; có nêu căn cứ | Xác minh lại khi sàng lọc qua điện thoại |
| **Không nêu** | Không có trong CV | Là câu cần hỏi thêm — **không phải** điểm trừ |

**Thông tin thiếu không bao giờ bị tính là điểm trừ.** Một chỗ trống là một câu hỏi, không phải một lỗi.

### "Vì sao KHÔNG nên chọn ứng viên này"

Ngay cạnh phần đánh giá tích cực là mục "Vì sao KHÔNG", được đặt ngang hàng về mức độ nổi bật. Hãy đọc trước khi quyết định — mục này tồn tại để bạn không bỏ qua rủi ro chỉ vì thấy điểm cao.

Mục này liệt kê hai loại:
- **Cần xác minh** — "Chưa nêu thời gian báo trước — xác nhận với ứng viên"
- **Điểm lo ngại** — "Không tìm thấy kinh nghiệm trong ngành có quản lý chặt"

---

# 9. Bước 7 — So sánh và quyết định

| Thao tác | Kết quả |
|---|---|
| **Sắp xếp và lọc** | Chỉ đổi thứ tự danh sách — không đổi điểm |
| **So sánh** | Đặt 2–5 ứng viên cạnh nhau |
| **Shortlist** | Ghi nhận quyết định của bạn |
| **Loại** | Yêu cầu nêu lý do — dữ liệu này vào báo cáo của bạn |
| **Ghi đè điểm** | Bạn tự đặt điểm; bắt buộc nêu lý do |
| **Thêm ghi chú** | Bạn thấy được; sẽ chia sẻ cho đồng nghiệp khi bật chế độ nhiều người dùng |

**Về ghi đè điểm:** con số của bạn thay thế điểm của AI trong bảng xếp hạng, nhưng điểm gốc vẫn hiển thị bên dưới. Không có gì bị xóa, và mọi lần ghi đè đều được ghi nhật ký.

**Thao tác hàng loạt** luôn cho bạn biết chính xác sẽ ảnh hưởng bao nhiêu ứng viên trước khi thực hiện.

### Khi bạn muốn đổi lại tiêu chí

Xem ứng viên thật thường là lúc bạn nhận ra một trọng số chưa hợp lý. Cứ đổi — công cụ đánh dấu các điểm bị ảnh hưởng là **chưa cập nhật** và tính lại khi bạn yêu cầu. Điểm số không bao giờ tự thay đổi sau lưng bạn.

---

# 10. Bước 8 — Ghi nhận kết quả thực tế

Đây là bước hay bị bỏ qua nhất, và cũng là bước làm cho báo cáo hoạt động được.

```text
Shortlist  ->  Phỏng vấn  ->  Offer  ->  Nhận offer  ->  Onboard
```

Công cụ tự ghi nhận "đã nhận CV" và "đã sàng lọc". **Phần còn lại là do bạn** — nhập trực tiếp tại đây hoặc đồng bộ từ hệ thống ATS.

**Nếu bỏ qua bước này, phễu tuyển dụng của bạn dừng ở "shortlist"** và bạn sẽ không có tỷ lệ chuyển đổi phỏng vấn, tỷ lệ nhận offer, tỷ lệ onboard hay thời gian tuyển dụng. Dữ liệu thiếu luôn hiển thị là "chưa ghi nhận" — công cụ không bao giờ đoán.

---

# 11. Bước 9 — Báo cáo của bạn

Cùng một nguồn dữ liệu, bốn khung thời gian:

| Báo cáo | Dành cho | Nội dung |
|---|---|---|
| **Ngày** | Ngày của bạn | Ai đang chờ xem, ứng viên phù hợp cao mới, trường hợp lỗi |
| **Tuần** | Tuần của bạn | Phễu, tỷ lệ shortlist, tỷ lệ chuyển đổi, thời gian sàng lọc, nút thắt ở đâu |
| **Tháng** | Tháng của bạn | Phễu đầy đủ, chất lượng, hiệu suất, thế mạnh chuyên môn, hiệu quả theo khu vực |
| **Năm** | Năm của bạn | Xu hướng cả năm, tháng và khu vực tốt nhất, nhóm vị trí hiệu quả nhất |

*(Khi có thêm đồng nghiệp, báo cáo Tuần sẽ có thêm góc nhìn đội nhóm, Tháng có góc nhìn quản lý/HR, Năm có góc nhìn ban lãnh đạo — nội dung báo cáo không đổi, chỉ thêm người xem.)*

Lọc theo thời gian, phòng ban, vị trí, nhóm ngành, khu vực, trạng thái ứng viên hoặc khoảng điểm. Ở bản MVP một người dùng này, bạn thấy toàn bộ dữ liệu mình đã sàng lọc — lọc theo vai trò sẽ kích hoạt khi có thêm đồng nghiệp.

**Đọc các tỷ lệ cho đúng:**
- Mỗi tỷ lệ đều ghi rõ mẫu số — "Tỷ lệ onboard (trên số offer được nhận): 80%".
- Mỗi tỷ lệ đều kèm số tuyệt đối. 82% của 11 offer khác hẳn 82% của 400 offer.
- Thay đổi giữa các kỳ tính bằng **điểm phần trăm** — từ 72% lên 80% là **+8 điểm**.
- Mẫu quá nhỏ sẽ được đánh dấu. Báo cáo ngày chỉ hiển thị số lượng, không hiển thị tỷ lệ — một ngày quá ít dữ liệu để tính tỷ lệ.

**Xuất báo cáo** ra PDF, Excel hoặc CSV. Mọi lần xuất đều được ghi nhật ký. (Giới hạn xuất theo vai trò sẽ áp dụng khi có thêm đồng nghiệp.)

### Nguồn ứng viên: ứng viên ở đâu, job khó tuyển cỡ nào

Khi bạn đã sàng lọc vài vị trí trong cùng một nhóm ngành, trang **Nguồn ứng viên** trả lời:

| Câu hỏi | Bạn thấy gì |
|---|---|
| Ứng viên cho job này sống ở đâu? | Số ứng viên và số ứng viên **đạt chuẩn** theo nước, vùng, thành phố, kèm số người ở nơi khác đã ghi trong CV là sẵn sàng chuyển nơi ở |
| Job này dễ hay khó tuyển? | Điểm độ khó (Dễ / Trung bình / Khó) **kèm lý do**: ít người đạt chuẩn trên mỗi vị trí, lâu mới có đủ 5 người đạt chuẩn, nhiều người trượt yêu cầu bắt buộc, hoặc bị từ chối offer |
| Nguồn ứng viên đang tăng hay giảm? | Số ứng viên trên mỗi vị trí đang mở mỗi tháng, so với 3 tháng trước đó |
| Cách viết JD của tôi hiệu quả ra sao? | Với các JD cùng nhóm ngành: số ứng viên và số ứng viên đạt chuẩn trong 14 ngày đầu, chia theo có ghi lương hay không, số yêu cầu bắt buộc, v.v. |

Đọc cho đúng:
- Đây là ứng viên **của tổ chức bạn**, không phải toàn thị trường. Số liệu thị trường từ các báo cáo công bố nằm ở một khung riêng, có ghi nguồn và kỳ báo cáo.
- Mục tiêu không phải nhiều CV, mà là nhiều CV **đạt chuẩn**. CV nào cũng tốn thời gian sàng lọc và chi phí AI.
- So sánh giữa các JD chỉ cho thấy mối liên hệ, chưa chứng minh nguyên nhân. Nhóm quá nhỏ sẽ hiện "chưa đủ dữ liệu".
- Thành phố được gộp theo đơn vị hành chính hiện hành (sau đợt sáp nhập tỉnh tháng 7/2025), nên "Bình Dương" được tính vào TP.HCM. Nhóm quá nhỏ sẽ bị ẩn để bảo vệ quyền riêng tư.

### Tín hiệu CV: CV kiểu nào đi kèm offer

Trang **Tín hiệu CV** cho thấy, trong một nhóm ngành, cách viết CV liên quan thế nào tới việc ai được phỏng vấn và ai nhận offer ở tổ chức bạn:

| Cột | Nghĩa |
|---|---|
| Có / Không có | Tỉ lệ offer (hoặc tỉ lệ phỏng vấn) của ứng viên có tín hiệu đó trong CV, và của ứng viên không có. Ví dụ: có ít nhất 3 kết quả kèm số liệu, kỹ năng được nêu trong mô tả dự án, chức danh khớp vị trí |
| Chênh lệch thô | Có ÷ Không có |
| **Cùng mức điểm** | Cùng phép so sánh đó nhưng chỉ giữa các ứng viên **cùng band điểm**. Đây là cột nên đọc |
| n | Số ứng viên trong mỗi nhóm |

Đọc cho đúng:
- Chênh lệch thô lớn nhưng biến mất ở cột "cùng mức điểm" nghĩa là điểm số đã giải thích điều đó: CV tốt đơn giản là của ứng viên mạnh hơn.
- Tín hiệu **nội dung** vẫn chênh ở cùng mức điểm (ví dụ thành tích có số liệu) gợi ý người phỏng vấn đang coi trọng điều mà tiêu chí chưa có. Bạn có thể tự thêm hoặc chỉnh trọng số tiêu chí; không có gì tự thay đổi.
- Tín hiệu **trình bày** vẫn chênh ở cùng mức điểm (ví dụ độ dài CV) gợi ý người đọc có thể đang phản ứng với hình thức CV thay vì nội dung.
- Offer không nhiều, nên vài tháng đầu sẽ thường thấy "chưa đủ dữ liệu".

**Tab công bằng** (admin) kiểm tra những tín hiệu lẽ ra không nên ảnh hưởng: khoảng trống nghề nghiệp, ảnh đã bị gỡ, công ty hoặc trường "nổi tiếng". Nếu ở cùng mức điểm, ứng viên có những tín hiệu này đi tiếp ít hơn rõ rệt, công cụ hiện một phát hiện để bạn xem lại cách phỏng vấn. Đây không bao giờ là lời khuyên trừ điểm ai.

Trang này không bao giờ thay đổi điểm của ứng viên và không bao giờ hiện "điểm chất lượng CV" cho từng người.

---

# 12. Các thông báo thường gặp

| Thông báo | Nghĩa là | Bạn nên làm |
|---|---|---|
| **Tổng trọng số phải bằng 100%** | Phần còn thiếu hiện ngay bên cạnh | Chỉnh lại rồi lưu |
| **Bị chặn vì quyền riêng tư** | Chưa gỡ được hết thông tin nhạy cảm | Loại, sửa file, hoặc tự xem lại quy tắc trong Cấu hình quyền riêng tư |
| **Cần kiểm tra lại** | Có trường dữ liệu đọc chưa chắc chắn | Đối chiếu với CV gốc |
| **Không đọc được file này** | PDF chỉ có ảnh, hoặc file hỏng | Lưu lại thành PDF khác hoặc nhập tay thông tin chính |
| **File có mật khẩu** | Công cụ không bao giờ mở file khóa | Bỏ mật khẩu rồi tải lại |
| **Điểm chưa cập nhật** | Bạn vừa đổi tiêu chí | Bấm tính lại |
| **Nhà cung cấp AI đang quá tải** | Dịch vụ AI đang bận | Không cần làm gì — hệ thống tự tiếp tục |
| **Đã bỏ qua 25 file** | File không hỗ trợ hoặc file hệ thống | Mở danh sách để chắc chắn không sót file quan trọng |

---

# 13. Những điều công cụ này không bao giờ làm

| Không bao giờ | Vì sao quan trọng |
|---|---|
| Tự loại hoặc tự ẩn ứng viên | Mọi quyết định là của bạn và đều được ghi nhận |
| Gửi tên, ảnh, số giấy tờ hay thông tin liên hệ cho AI | AI đánh giá năng lực, không đánh giá danh tính |
| Tìm kiếm ứng viên trên mạng xã hội hay internet | Nó chỉ đọc những gì bạn tải lên. Báo cáo nguồn ứng viên cũng chỉ tính từ CV bạn đã nhận |
| Dùng quê quán, hộ khẩu để chấm điểm hay thống kê | Chỉ thành phố đang sinh sống (đã khái quát hoá) được giữ lại |
| Chấm điểm CV theo cách viết, hay đánh giá "chất lượng CV" của từng người | Tín hiệu CV chỉ hiện dưới dạng thống kê nhóm và không bao giờ thay đổi điểm |
| Đăng bài hoặc nhắn tin thay bạn | Với bên ngoài, công cụ chỉ đọc, không ghi |
| Chấm điểm dựa trên tuổi, giới tính, hôn nhân, tôn giáo, dân tộc hay sức khỏe | Những yếu tố này thậm chí không thể thiết lập thành tiêu chí |
| Đưa ra điểm số mà không cho bạn xem cách tính | Mọi con số đều mở ra được bằng chứng phía sau |
| Trừ điểm ứng viên vì thông tin không có trong CV | Chỗ trống là câu hỏi, không phải lỗi |

---

# 14. Giải đáp nhanh

**Tôi có phải tải JD lên lại cho từng CV không?**
Không. Mỗi vị trí chỉ một lần. Mọi CV thêm vào đều được đối chiếu với JD đó.

**Tôi thêm CV sau khi đã chấm điểm một số ứng viên được không?**
Được, bất cứ lúc nào. CV mới được chấm theo cùng bộ tiêu chí và vào chung bảng xếp hạng.

**Đổi trọng số có tốn phí hay mất nhiều thời gian không?**
Không và không. Công cụ dùng lại kết quả phân tích sẵn có và tính lại trong vài giây.

**Tôi dùng lại một ứng viên cho vị trí khác được không?**
Hiện tại, hãy tải CV của họ lên vị trí kia. Tính năng dùng lại ứng viên mà không phải tải lại đang được lên kế hoạch.

**Vì sao hai ứng viên cùng điểm lại xếp hạng khác nhau?**
Khi bằng điểm, hệ thống ưu tiên mức độ bằng chứng, rồi đến độ tin cậy, rồi đến trạng thái tiêu chí bắt buộc.

**Có người không đạt tiêu chí bắt buộc nhưng vẫn nằm trong danh sách. Vì sao?**
Không có gì bị giấu khỏi bạn. Điểm của họ bị giới hạn và phần không đạt được hiển thị rõ — nếu sau này bạn nới yêu cầu đó, bạn vẫn thấy được họ mạnh đến đâu.

**Có ai khác nhìn thấy dữ liệu này không?**
Không, ở bản MVP một người dùng này chỉ có một tài khoản. Mỗi lần bạn xem danh tính thật của ứng viên, hệ thống đều ghi vào nhật ký kiểm toán của chính bạn. Khi có thêm đồng nghiệp, họ sẽ thấy điểm số và bằng chứng với ứng viên hiển thị là `CAND-000412`, trừ khi vai trò của họ cho phép xem danh tính — và mọi lần xem danh tính vẫn luôn được ghi nhật ký như hiện tại.

**Số liệu trong báo cáo lấy từ đâu?**
Từ chính hồ sơ sàng lọc của bạn — không phải một nguồn đếm riêng. Bấm vào bất kỳ con số nào cũng ra được danh sách ứng viên phía sau nó.

---

*Ở bản MVP một người dùng này, thiết lập quyền riêng tư, mẫu chấm điểm và cấu hình AI đều do chính bạn tự quản lý — không có quản trị viên riêng để liên hệ. Vào mục Cấu hình trong ứng dụng để chỉnh.*
