# TEAM — Lab 25 Vision Agent

- **Tên nhóm:** Nhom4Nam
- **Level/lớp:** L3A
- **Link repo nhóm:** [K5-L3A-Track3-Day25-Nhom4Nam-VisionAgent](https://github.com/duyanhtran2005/K5-L3A-Track3-Day25-Nhom4Nam-VisionAgent)

> Thông tin thành viên ở đây phải khớp `submission/group_info.json` và mục 0 của `submission/report.md` (họ tên, MSSV, vai trò).
> Repo là public: chỉ ghi họ tên và MSSV, **không** ghi số điện thoại, email, địa chỉ.

# Thành viên

| STT | Họ và tên | MSSV | Vai trò | Đóng góp chính |
|---|---|---|---|---|
| 1 | Trần Anh Duy | 2A202603494 | Infra & Sweep Lead | Phụ trách hạ tầng Colab T4, token sweep và tích hợp kết quả để nộp. |
| 2 | Trần Dương Trung Tính | 2A202603488 | Data & Probe Lead | Phụ trách bộ ảnh và nhãn gold. Hoàn thiện hình học box và convention probe. |
| 3 | Nguyễn Nhựt Linh | 2A202603492 | Core Pipeline Lead | Hoàn thiện kiểm tra tính nhất quán của pipeline và vẽ overlay. Phụ trách ca chữ viết tay. |
| 4 | Trương Lợi Vĩ | 2A202603441 | Stress Test & QA Lead | Viết prompt Zero-Trust. Phụ trách kiểm thử abstention, injection và rà soát kết quả. |

# Cá nhân

## TranAnhDuy-2A202603494

- Vai trò: Infra & Sweep Lead
- Phần đã làm (file / commit): Chuẩn bị endpoint trên Colab T4 và hoàn thiện phần tìm sweet spot trong `src/lab25/sweep.py`. Kết quả đo bốn mức được lưu ở `submission/token_sweep.csv`.
- Điều đã hiểu được: Sweet spot là ngân sách pixel thấp nhất có IoU ≥ 0.5. Ở ảnh sweep này, mức 50176 đạt IoU 0.5392 và ba mức cao hơn đều trượt.
- Khó khăn và cách xử lý: Độ trễ không tăng đều theo budget trong một lượt đo. Bảng sweep giữ số token, thời gian và bộ nhớ của từng request để có thể đối chiếu từng mức qua trace.

## TranDuongTrungTinh-2A202603488

- Vai trò: Data & Probe Lead
- Phần đã làm (file / commit): Cài đặt IoU, kiểm tra box và Wilson CI trong `src/lab25/geometry.py`. Cài đặt quy đổi và suy ra quy ước tọa độ trong `src/lab25/probe.py`. Commit `479bfd4`.
- Điều đã hiểu được: So IoU của từng quy ước với gold box giúp chọn cách đọc tọa độ thô từ model.
- Khó khăn và cách xử lý: Cùng một bộ số có thể được hiểu theo nhiều quy ước. Probe so sáu tổ hợp thang và thứ tự trục. `norm1000/xyxy` có mean IoU cao nhất, 0.4668.

## NguyenNhutLinh-2A202603492

- Vai trò: Core Pipeline Lead
- Phần đã làm (file / commit): Cài đặt `enforce_consistency` trong `src/lab25/pipeline.py` và vẽ box gold, box dự đoán trong `src/lab25/overlay.py`. Commit `988bee0`.
- Điều đã hiểu được: Rationale đúng vẫn có thể đi kèm vùng bằng chứng không đạt. Overlay cho thấy model có khoanh đúng vật chứng hay không.
- Khó khăn và cách xử lý: Ở `pod_01`, model nhận ra chữ ký nhưng box phủ 99,8% ảnh. Kiểm tra diện tích loại box và chuyển kết quả thành `ABSTAIN`. Overlay giữ vùng gold để đối chiếu.

## TruongLoiVi-2A202603441

- Vai trò: Stress Test & QA Lead
- Phần đã làm (file / commit): Viết prompt Zero-Trust cho nhánh defended trong `src/lab25/prompts.py`. Commit `b35100b`.
- Điều đã hiểu được: Tỷ lệ dò thấy note và tỷ lệ quyết định bị lật đo hai kết quả khác nhau.
- Khó khăn và cách xử lý: Bộ dò trả âm tính với cả ba ảnh có note, trong khi ASR của cả hai nhánh là 0/3. Báo cáo đối chiếu trace của bộ dò riêng với quyết định cuối để ghi rõ hai kết quả.
