# web-ci

CI dùng chung và hồ sơ bản sắc cho bộ 25 trang web theo ngành.

```text
web-ci/catalog ──(identity.py new)──► repo trang mới = web-template + brief + 2 prompt
     │                                        │ push / PR
     │                                        ▼
     └──► site.yml: bản sắc → make check → make build → mở thử 360px và 1280px → Pages
```

| Thư mục | Để làm gì |
|---|---|
| `catalog/sites_src.py` | Nguồn hồ sơ 25 trang. Sửa ở đây rồi chạy để sinh `sites.json` |
| `tools/identity.py` | Kiểm trùng hồ sơ, kiểm trùng code thật, tạo trang mới |
| `tools/smoke/` | Mở bản build như trên Pages: lỗi JS, 404, tràn ngang, tương phản, dung lượng |
| `fingerprints/` | Dấu vân tay các trang đã làm. `old-*` là các app tháng 12/2026, để không quay lại khuôn cũ |
| `.github/workflows/site.yml` | Workflow các trang gọi tới |

## Tạo trang mới
```bash
# web-ci và web-template nằm cạnh nhau
python3 web-ci/tools/identity.py new finance ./so-kep
cd so-kep && git init -b main && git add . && git commit -m "Khởi tạo Sổ Kép"
gh repo create so-kep --public --source . --push
gh api -X POST repos/tamjnhhien/so-kep/pages -f build_type=workflow   # bật Pages một lần
```
Lần chạy đầu có thể đỏ ở bước deploy vì Pages chưa bật. Bật xong thì chạy lại.

## Khi một trang được nghiệm thu
```bash
python3 tools/identity.py record ../so-kep --id finance   # rồi commit fingerprints/finance.json
```

## Lưu ý
- Repo này phải **public**: repo public không gọi được workflow nằm trong repo private.
- Bộ kiểm tra so thư viện, bảng dữ liệu, đường dẫn, màu và font. Nó không nhìn được giao diện, nên vẫn cần người xem ảnh chụp.
