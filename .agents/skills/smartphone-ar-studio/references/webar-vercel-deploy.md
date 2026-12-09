# Panduan Deploy WebAR Mandiri di Vercel (`nove.ar`)

1. Seluruh aplikasi web statis berada di `webar/` (`MindAR 1.2.5` + `Three.js 0.149.0`).
2. Pastikan `webar/vercel.json` memiliki `"trailingSlash": false`, header `Permissions-Policy: camera=(self)`, dan `rewrites` untuk semua 5 rute (`/smartphone`, `/touchscreen`, `/battery`, `/camera`, `/wireless`, `/ar`) menuju `/index.html`.
3. Pastikan `webar/index.html` memuat `<base href="/" />` agar modul JS, CSS, `.mind`, dan `.glb` selalu ditemukan dari sub-path apa pun.
4. Untuk deploy ke **project Vercel terpisah** (jangan menimpa `faj-ar`!):
   - Buat project baru di Vercel Dashboard dengan **Root Directory = `webar`**, **Framework Preset = `Other`**, tanpa build command.
   - Atau jalankan `cd webar` lalu `npx vercel --prod` (pilih *Create new project*, Root Directory `.`).
