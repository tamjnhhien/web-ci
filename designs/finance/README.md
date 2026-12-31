# Mẫu thiết kế Sổ Kép
Mở `mau.html` bằng trình duyệt để bấm thử. Ảnh: `man-hinh-1360.jpg`, `man-hinh-390.jpg`, `man-hinh-lech.jpg`.

**Ý chính:** hai thanh tổng Nợ và Có. Khớp thì chạm nhau thành một dải liền. Lệch thì tách ra, khe ở giữa ghi đúng số tiền lệch. Đây là thứ người dùng phải nhớ sau khi đóng trang.

Phải giữ:
- Nền sổ `#dcebd6`, trang Nợ `#e9f3e2`, nhật ký `#f7fbf4`, mực `#12382e`, đỏ `#b3261e` chỉ dùng cho nút ghi và báo lệch.
- Tiêu đề là câu kể việc gì đang xảy ra ("An chuyển cho Bình"), IBM Plex Serif. Số tiền IBM Plex Sans 600, chữ số đều cột.
- Cạnh chữ Nợ và Có có câu giải thích bằng lời thường.
- Nhật ký luôn hiện cả hai vế. Fava giấu chúng sau các dấu chấm, người mới học không thấy được điều cốt lõi.
- Lệch thì không có nút ghi, thay bằng câu nói rõ thiếu hay thừa bao nhiêu và một nút sửa.

Được làm tốt hơn: chuyển động của khe, cách năm dấu tròn xuất hiện khi gửi 5 lần, nhật ký trên điện thoại (đang phải vuốt ngang).
Đoạn script cuối `mau.html` chỉ để mẫu tự chạy, không chép vào sản phẩm.
