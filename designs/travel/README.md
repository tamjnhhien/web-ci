# Mẫu thiết kế Cung Đường
Mở `mau.html` bằng trình duyệt để kéo thử. Ảnh: `man-hinh-1360.jpg`, `man-hinh-390.jpg`.

**Ý chính:** mỗi đoạn đường mang màu bầu trời lúc xe chạy qua đó. Kéo giờ xuất phát là thấy bóng tối bò dần lên đèo. Bản đồ, mặt cắt độ cao và lời kết luận cùng kể một chuyện.

Phải giữ:
- Nền địa hình `dia-hinh.jpg` tràn màn hình, tuyến đường viền `#22302b`, ruột là màu trời.
- Mặt cắt độ cao nằm trên nền trời, có mặt trời đúng chỗ xe gặp hoàng hôn.
- Lời kết luận viết thành câu ("Tới nơi lúc 17:54. 10 km cuối chạy sau khi mặt trời lặn"), không làm thẻ số.
- Đúng hai thanh kéo và một nút "Kịp nắng". Không thêm sidebar hay bảng chọn.
- Chữ lớn Barlow Condensed 700, chữ thường Barlow.

Được làm tốt hơn: chạm vào mặt cắt thì sáng đúng chỗ trên bản đồ (komoot làm rất hay), chuyển màu mượt khi kéo, bản điện thoại.

Dữ liệu: `route.json` (toạ độ, km, độ cao). Độ cao và ảnh nền dựng từ AWS Terrain Tiles; chép phần ghi nguồn của họ vào `docs/sources.md` trước khi deploy.
Đoạn script cuối `mau.html` chỉ để mẫu tự chạy, không chép vào sản phẩm.
