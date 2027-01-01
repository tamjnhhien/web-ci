# Mẫu thiết kế Phòng Tranh Tối
Mở `mau.html` bằng trình duyệt: di đèn, lăn chuột, bấm hết nút. Ảnh: `man-hinh-1360.jpg`, `man-hinh-ao.jpg` (lại gần), `man-hinh-xien.jpg` (rọi xiên), `man-hinh-den-phong.jpg`, `man-hinh-390.jpg`.
**Đừng mở `anh-mau.js` bằng công cụ đọc file:** đó là 2,6 MB base64, chỉ để mẫu chạy được từ `file://`.

**Ý chính:** các trang bảo tàng đưa cả bức tranh ra một lần. Ở đây bạn phải tự tìm, và chỉ chỗ đang rọi mới có lời kể. Bức tranh được chọn vì có nhiều thứ giấu trong đó, gồm cả chữ ký chìm trong góc tối.

Phải giữ:
- Phòng tối thật. Đèn có quầng mềm, ấm, đi chậm hơn tay một chút. Tường và khung tranh cũng nhận đèn.
- Chỗ đã soi còn lại một vệt rất mờ, như mắt quen dần với bóng tối.
- Lời kể có hai tầng: đứng xa chỉ thấy câu gợi (`far`), lại gần đủ `near` mới hiện câu kể (`text`).
- Dải sàn dưới luôn có nền đặc. Không đặt chữ đè lên tranh.
- Luôn thấy tác giả, tên, năm, chất liệu, nơi giữ, số hiệu, giấy phép.
- Thước centimet theo kích thước tranh thật: 3772 điểm ảnh ứng với 162 cm.
- "Đèn phòng" để ai cần xem trọn bức vẫn xem được.
- Cảm ứng: đèn nằm cao hơn ngón tay 84px để tay không che. Một ngón di đèn, hai ngón lại gần. Đèn ra mép thì khung trôi theo.
- Đứng yên thì không vẽ khung hình nào.

Số đo trên mẫu ở 1360px (độ sáng trung bình 0 tới 255, ô 24px), dùng làm test điểm ảnh: chỗ đang rọi trên 150; chỗ chưa soi, xa đèn dưới 30; chỗ đã soi rồi bỏ đi sáng hơn chỗ chưa soi.

Được làm tốt hơn:
- Ảnh tải theo ô (phần dưới). Mẫu dùng một ảnh lớn cho gọn.
- Khi tìm đủ 11 chỗ, cho một kết thúc nhỏ, ví dụ đèn phòng sáng dần lên.
- "Rọi xiên" cho kéo để xoay hướng đèn.

Nói cho đúng: "Rọi xiên" suy độ nổi từ độ sáng của ảnh, không phải đo bề mặt thật. Ghi một câu ngắn khi bật nó.

## Dữ liệu và đáp án
- `nguon.jpg`: ảnh gốc 3811 × 2809 của The Met, CC0, mã `sha256` nằm trong `tranh.json`. Chép cả hai vào `data/`. Build đọc file này, không gọi mạng. `crop` bỏ mép nền đen của ảnh chụp. Mọi tọa độ tính sau khi cắt.
- `expected.json` do `make_expected.py` sinh ra, viết riêng bằng Python. Số thực so với sai số 1e-6. Lõi JavaScript trong mẫu khớp mọi nhóm, trừ `checkArtwork` mà mẫu không có. `allTiles` đã so với ô ảnh thật do sharp cắt: khớp đủ 65 tên và 65 kích thước.

## Cắt ô trong CI
`core/build.mjs`, chạy bằng Node 22 và `sharp`. Đã chạy thử:
```js
await sharp("data/nguon.jpg").extract({ left: 20, top: 20, width: 3772, height: 2776 })
  .jpeg({ quality: 82 }).tile({ size: 512, layout: "iiif3", id: "<địa chỉ trang>/tranh" }).toFile("dist/tranh/nhung-nguoi-gat-lua");
```
- Kết quả là IIIF Image API 3 level 0: 65 file, khoảng 3,7 MB. Ô phủ trọn bức tranh có vùng tên là `full`, không phải tọa độ; đây là chỗ dễ sai.
- Build gọi `checkArtwork` trước, có lỗi thì dừng với mã khác 0.
- Sinh thêm `manifest.json` theo IIIF Presentation 3: một Canvas 3772 × 2776, `rights`, `requiredStatement`, và mỗi chỗ là một Annotation `commenting` nhắm tới `#xywh=`. Đây là "database" của trang.
- Bắt buộc có test: danh sách file thật trong `dist/` bằng đúng `allTiles`.

## Vẽ ô trong WebGL
Phần này tôi chưa chạy thử, chỉ đề xuất. Shader đèn cần lấy điểm lân cận để tính độ nổi, nên vẽ thẳng từng ô sẽ hở đường nối. Chia hai lượt:
1. Vẽ các ô vào một `RenderTarget` cỡ màn hình: mức thô nhất trước, mức cần sau, thiếu ô nào thì mức thô lộ ra ở đó.
2. Một lượt toàn màn hình chạy shader đèn, đọc từ `RenderTarget` đó. Shader trong mẫu (`FS`) là tôi viết, được chép; đổi chỗ đọc `tranh` từ tọa độ ảnh sang tọa độ màn hình.

- Màn hình đầu chỉ chờ mức thô nhất (một ô). Ngân sách GPU 64 MB, máy cảm ứng 32 MB, theo `planCache`. Ô bị bỏ phải gọi `gl.deleteTexture`, vì OGL không tự giải phóng.
- Ô tải xong mà khung đã đi chỗ khác thì hủy bằng `AbortController`.
- Xử lý `webglcontextlost` và `webglcontextrestored`: điện thoại hay mất ngữ cảnh khi chuyển ứng dụng.
- Không có WebGL (CI có thể gặp) thì hiện ảnh thường, quầng đèn bằng CSS `mask`, lời kể vẫn chạy. Không được có lỗi console.

Nguồn lời kể: [trang tác phẩm của The Met](https://www.metmuseum.org/art/collection/search/435809) cho tu sĩ tắm ao, trò chơi với con ngỗng, tàu và cảng Antwerp; phần còn lại là thứ nhìn thấy được trên tranh. Muốn thêm chi tiết thì phải nhìn thấy được hoặc có nguồn.

Đoạn script cuối `mau.html` chỉ để mẫu tự chạy, không chép vào sản phẩm.
