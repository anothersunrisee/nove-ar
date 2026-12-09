# Panduan Cetak Presisi A3+ Bolak-Balik (31,5 × 47,0 cm)

- **Ukuran Kertas A3+:** `31.5 × 47.0 cm` (`3720 × 5551 px @ 300 DPI`).
- **Ukuran Kartu:** `8.0 × 12.0 cm` (`945 × 1417 px @ 300 DPI`), *Art Carton 310 gsm + Laminasi Doff 2 sisi*.
- **Opsi Grid 5 Kartu:**
  - `3 kolom × 2 baris` (`--cols 3 --rows 2`): muat **5 kartu utama + 1 kartu Indeks/Panduan Ringkas** pas 1 set per lembar (margin simetris `3,14 cm` kiri/kanan, `11,20 cm` atas/bawah).
  - Atau `2 kolom × 2 baris` (`--cols 2 --rows 2`) jika mencetak 4 kartu terpilih saja.
- **Pencerminan Presisi:** Gunakan `scripts/impose_a3_duplex.py --flip long` (`bx = SHEET_W - (fx + card_w)`) agar posisi halaman belakang simetris 0 px saat kertas dibalik *Long-Edge Duplex*.
