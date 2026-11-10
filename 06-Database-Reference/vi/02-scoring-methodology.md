# 02 — Phương pháp chấm điểm

Bảng điểm dùng lại **đúng mô hình chấm của AmberX** ([03-scoring-and-weighting-engine-spec](../../02-BA-Specification/03-scoring-and-weighting-engine-spec.md)): tiêu chí có trọng số tổng 100, mandatory rule có `score_penalty` hoặc `hard_reject`, band 90/80/70/60. Ý đồ: nếu bạn tin cách AmberX chấm ứng viên, bạn đọc được bảng này mà không phải học thêm quy ước nào.

## 1. Mười một tiêu chí

Mỗi lựa chọn DB nhận `raw_score` từ **0 đến 10** cho từng tiêu chí.

| # | Tiêu chí | 10 điểm nghĩa là | 0–3 điểm nghĩa là | Truy về yêu cầu |
|---|---|---|---|---|
| K1 | **Toàn vẹn quan hệ & SQL** | FK, CHECK, transaction, constraint trigger deferrable, JSONB, ALTER TABLE đầy đủ | Không có FK; invariant phải tự kiểm trong code | R-1 |
| K2 | **Vector search** | `pgvector` hoặc tương đương trong DB, HNSW, lọc theo điều kiện tốt, hệ sinh thái rộng | Không có; phải ghép dịch vụ ngoài | R-2 |
| K3 | **Multi-tenant kiểu pool** | Row-Level Security, role DB, pooler, cách ly chặt trong một DB dùng chung | Không có cơ chế cách ly nào ở tầng DB | R-4, R-12 |
| K4 | **Single-tenant kiểu silo** | DB riêng cho mỗi tenant rẻ gần 0 khi ít dùng, tạo tự động qua API | Mỗi tenant silo tốn một instance trả phí đầy đủ | R-12, [01 §2.1](01-tenancy-and-user-models.md#21-chi-phí-silo-theo-nhà-cung-cấp--yếu-tố-quyết-định) |
| K5 | **Bảo mật & tuân thủ** | Mã hoá at rest, khoá do khách quản lý (CMK), IAM, private network, SOC 2/ISO | Phải tự dựng hết | R-3, R-5, R-9 |
| K6 | **Vị trí dữ liệu** | Có region Singapore/Việt Nam, kiểm soát được nơi đặt dữ liệu | Chỉ có region Mỹ/EU hoặc không rõ | R-6 |
| K7 | **Chi phí P0** | Free tier dùng thật được: không pause thủ công, không hết hạn, đủ dung lượng | Không free, hoặc free nhưng tự xoá dữ liệu | [00 §4](00-amberx-data-requirements.md#4-ước-lượng-dung-lượng) |
| K8 | **Chi phí khi scale** | Dự đoán được, đơn giá hợp lý, không có khoản bất ngờ | Tính theo đơn vị khó đoán, dễ tăng vọt | [05-Product-Strategy/02](../../05-Product-Strategy/02-infrastructure-cost-and-database-choice.md) |
| K9 | **Vận hành** | Backup/PITR, nâng cấp, HA, giám sát đều được lo sẵn | Tự làm tất cả | R-9, R-11 |
| K10 | **Trải nghiệm phát triển** | Branching DB cho mỗi nhánh code, driver/ORM tốt, dev local giống production | Ít tài liệu, ít thư viện, khó chạy local | R-10 |
| K11 | **Tính di động (tránh lock-in)** | Postgres chuẩn, `pg_dump` ra là chạy chỗ khác | Dialect/API riêng; đi ra phải viết lại | R-12, [50](50-migration-and-exit-paths.md) |

## 2. Trọng số theo hai giai đoạn

Điểm của một DB ở từng tiêu chí là thuộc tính của DB đó. **Trọng số là thuộc tính của giai đoạn** — cùng cách AmberX để trọng số thuộc về requisition chứ không thuộc về ứng viên.

| Tiêu chí | **Hồ sơ A — P0 single-user** | **Hồ sơ B — Production multi-tenant** | Vì sao khác |
|---|---:|---:|---|
| K1 Toàn vẹn quan hệ | 15 | 15 | Như nhau — invariant không phụ thuộc quy mô |
| K2 Vector search | 10 | 10 | Như nhau |
| K3 Multi-tenant pool | 5 | 12 | P0 chỉ có một tenant |
| K4 Single-tenant silo | 5 | 8 | P0 chưa có khách enterprise |
| K5 Bảo mật & tuân thủ | 10 | 15 | Khách thật, hợp đồng thật, kiểm toán thật |
| K6 Vị trí dữ liệu | 5 | 10 | Khách có yêu cầu về nơi đặt dữ liệu |
| K7 Chi phí P0 | 20 | 0 | Đã có doanh thu thì free tier không còn là tiêu chí |
| K8 Chi phí khi scale | 5 | 10 | |
| K9 Vận hành | 10 | 10 | |
| K10 Trải nghiệm phát triển | 10 | 5 | P0 là giai đoạn code nhiều nhất |
| K11 Tính di động | 5 | 5 | |
| **Tổng** | **100** | **100** | |

## 3. Công thức

```text
base_score   = Σ ( raw_score_i × weight_i ) / 10          raw ∈ [0,10], Σ weight = 100 → base ∈ [0,100]
final_score  = apply_mandatory_effects( base_score )       xem §4
```

**Điểm chung (universal):**

```text
universal = MIN( final_score_A , final_score_B )
```

Dùng `MIN` thay vì trung bình vì câu hỏi là *"DB nào không phải thay khi đi từ P0 lên production"*. Một DB 95 điểm ở P0 nhưng 40 điểm ở production là DB bạn sẽ phải bỏ — trung bình 67.5 che mất điều đó, `MIN` = 40 thì không.

## 4. Mandatory rules

Áp dụng sau khi tính `base_score`, theo đúng thứ tự và cách tính của [03 §4.4](../../02-BA-Specification/03-scoring-and-weighting-engine-spec.md): penalty nhân dồn, `hard_reject` là trần 59 (đỉnh band `low`).

| Rule | Điều kiện đạt | `failure_action` | Hồ sơ áp dụng |
|---|---|---|---|
| **M1** — Toàn vẹn quan hệ | Có FK + transaction + CHECK | `hard_reject` (trần 59) | A và B |
| **M2** — Vector trong DB | Vector search chạy ngay trong DB (không phải dịch vụ riêng) | `score_penalty` 15% | A và B |
| **M3** — Mã hoá at rest | Có sẵn, hoặc đạt được bằng mã hoá ổ đĩa | `hard_reject` (trần 59) | A và B |
| **M4** — Cách ly ở tầng DB | Có RLS hoặc cơ chế tương đương cho mô hình pool | `score_penalty` 20% | chỉ B (ở A: `warning_only`) |

**Về M4:** database-per-tenant (silo) cũng là một cách cách ly — nên các DB kiểu Turso vẫn đạt điểm cao ở K4. Nhưng silo chỉ cách ly *giữa các tổ chức*; phân quyền *trong* một tổ chức nhiều người dùng (recruiter chỉ thấy requisition của mình — `AC-2`) vẫn cần RLS hoặc phải viết hoàn toàn trong code. Vì vậy thiếu RLS là bị phạt ở hồ sơ multi-tenant, không phải bị loại.

## 5. Band

Giống hệt band ứng viên của AmberX:

| Điểm | Band | Đọc là |
|---|---|---|
| ≥ 90 | `excellent` | Chọn không cần cân nhắc thêm |
| 80–89 | `strong` | Lựa chọn tốt, không có điểm yếu đáng kể |
| 70–79 | `good` | Dùng được, có một hai điểm phải bù |
| 60–69 | `moderate` | Chỉ dùng khi có lý do cụ thể |
| < 60 | `low` | Không phù hợp với AmberX ở giai đoạn đó |

## 6. Giới hạn của cách chấm này

Cần nói thẳng, giống cách AmberX yêu cầu mỗi điểm số đi kèm độ tin cậy:

| Giới hạn | Hệ quả |
|---|---|
| `raw_score` là **phán đoán có lý do**, không phải đo đạc benchmark | Chênh lệch dưới ~3 điểm tổng không có ý nghĩa — coi như bằng nhau |
| Giá thay đổi thường xuyên | K7, K8 có thể lỗi thời sau vài tháng — xem ngày xác minh |
| Chấm cho **AmberX**, không phải cho mọi ứng dụng | Một ứng dụng không cần RLS hay vector sẽ ra bảng xếp hạng khác |
| Nhà cung cấp trẻ (Nile) bị phạt ngầm ở K9, K11 vì rủi ro vendor | Có thể không công bằng nếu vendor đó trưởng thành nhanh |
| Không đo hiệu năng thực tế | Với quy mô AmberX (nghìn–chục nghìn ứng viên), mọi DB được chấm đều đủ nhanh |

Muốn đổi trọng số (ví dụ công ty của bạn bắt buộc dùng Azure → tăng K5/K6), chỉ cần sửa bảng §2 và tính lại — `raw_score` ở [03](03-scorecard.md) giữ nguyên.
