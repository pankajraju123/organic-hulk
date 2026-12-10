# Product media

Files here are served by the API at `/media/…` (e.g. `media/products/rice-1kg.jpg` →
`http://127.0.0.1:8000/media/products/rice-1kg.jpg`). Reference them from `product_images.url`
as `/media/products/<file>`; the API returns absolute URLs. Prefer WebP/JPEG around 1200 px,
4:5 or square, and record the real pixel width/height in the row.
