# h-thao.com

Trang web tư vấn của Ms. Huỳnh Thảo (0949.6666.41).

| Đường dẫn | Thư mục | Nội dung |
|---|---|---|
| h-thao.com | `site/index.html` | Trang chủ |
| h-thao.com/rung-hong/ | `site/rung-hong/` | Rừng Hồng Eco Retreat: sa bàn 3D, so sánh theo nhu cầu, bảng tính giá |
| h-thao.com/global-city-ct2/ | `site/global-city-ct2/` | CT2 The Global City |
| h-thao.com/bao-gia.html | `site/bao-gia.html` | Công cụ báo giá |

- `site/` là thư mục deploy: trỏ hosting (Netlify, Vercel, Cloudflare Pages, Vibe Deploy) vào đây. Không cần build.
- `src/rung-hong/` là mã nguồn dễ đọc của trang Rừng Hồng; `tools/build.py` nén nó vào `site/rung-hong/`.
- Thêm dự án mới: tạo thư mục mới trong `site/`, ví dụ `site/ten-du-an/index.html`, rồi thêm thẻ liên kết trên trang chủ.
