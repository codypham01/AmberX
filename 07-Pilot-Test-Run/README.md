# 07 · Pilot Test Run (dữ liệu giả lập)

Lần chạy thử đầu tiên của luồng AmberX: **JD + CV → ẩn danh hoá → Privacy Gate → đánh giá của Claude → Scoring Engine tất định → báo cáo**. Luồng bám theo `02-BA-Specification` (03 scoring, 04 Claude integration, 05 explainability, 06 privacy).

> Toàn bộ người, công ty, JD và output Claude ở đây đều là **giả lập**.

> Bản tiếng Anh: [README_EN.md](README_EN.md). Báo cáo chấm điểm do `score.py` sinh ra bằng tiếng Việt; bản tiếng Anh của phần phát hiện: [07-report/REQ-2026-001_findings_EN.md](07-report/REQ-2026-001_findings_EN.md).

## Kết quả
- Báo cáo: [07-report/REQ-2026-001_bao-cao-cham-diem.md](07-report/REQ-2026-001_bao-cao-cham-diem.md)
- Phát hiện cần quyết định: [07-report/REQ-2026-001_phat-hien-sau-chay-thu.md](07-report/REQ-2026-001_phat-hien-sau-chay-thu.md)

## Cấu trúc
| Thư mục | Nội dung | Ai tạo |
|---|---|---|
| `01-input/jd`, `01-input/cv-original` | JD và CV gốc (có PII giả) | Tay |
| `01-input/identity_vault.json` | Liên kết candidate_id với danh tính, tách khỏi luồng AI | `anonymize.py` |
| `02-anonymized/*.ai_cv.md` | Bản CV duy nhất được gửi cho Claude | `anonymize.py` |
| `02-anonymized/*.privacy_report.json` | Loại PII đã che, không lưu giá trị | `anonymize.py` |
| `02-anonymized/parsed_profiles.json` | Trường tất định từ parser (số năm, địa điểm…) | Tay (giả lập parser) |
| `03-config/requisition.json` | Tiêu chí, trọng số, luật bắt buộc, ngưỡng band | Tay |
| `04-ai-analysis/*.json` | Đánh giá theo schema spec 04 §4.1, không có điểm | Tay (giả lập Claude) |
| `05-engine/` | `anonymize.py`, `score.py` | Code |
| `06-output/` | Điểm từng ứng viên và bảng xếp hạng (JSON) | `score.py` |
| `07-report/` | Báo cáo tiếng Việt | `score.py` + tay |

## Chạy lại
```bash
cd 07-Pilot-Test-Run
python -I 05-engine/anonymize.py
python -I 05-engine/score.py
```
Muốn thử đổi trọng số hay luật, sửa `03-config/requisition.json` rồi chạy lại `score.py`; không cần gọi AI (spec 03 §8).

Muốn thêm ứng viên: thêm `01-input/cv-original/CAND-00X.md`, một mục trong `parsed_profiles.json`, và một file `04-ai-analysis/CAND-00X.json`.

## Giới hạn so với spec mới (2026-11-09)
Bản chạy thử này có trước [spec 14](../02-BA-Specification/14-talent-supply-and-jd-effectiveness-spec.md), nên `requisition.json` chưa có `posted_at`, `work_mode`, `posting_channels`, `intake_completeness`, và chưa chạy JD Check. 5 CV là quá ít để tính bản đồ nguồn ứng viên (ngưỡng ẩn là 5 người mỗi ô) hay xu hướng; phần đó cần dữ liệu tích luỹ thật, không làm bằng dữ liệu giả lập.
Tương tự, bản chạy thử chưa ghi `cv_signal_snapshot` ([spec 15](../02-BA-Specification/15-cv-signals-and-hiring-outcome-spec.md)) và chưa có kết quả phỏng vấn / offer, nên chưa thể thử báo cáo tín hiệu CV.
