# Panduan Teknis Arsitektur Figma (`use_figma`)

1. **Top-Level Card Frame (`315 × 472 @ 1×`):** Hanya kartu terluar yang berjenis `FRAME` dengan `layoutMode = "NONE"` dan `clipsContent = false`.
2. **Di Dalam Kartu:** Seluruh layer wajib berbentuk **`GROUP`** atau primitif/teks langsung (`01_Chassis_Base`, `02_Cutaway_Grid_Backdrop` dengan node mask `isMask = true`, `03_Hero_Teardown_PNG`, `04_Technical_Callouts_Group`, `05_Header_Telemetry`, `06_Spec_And_Parts_Panel`, `07_Footer_Bar`).
3. **Pola `svgToGroup` + Offset Breakout `(-20, -20)`:**
   Bungkus `<svg width="355" height="512" viewBox="-20 -20 355 512">`, ekstrak anak dari hasil `createNodeFromSvg`, geser `x -= 20, y -= 20`, hapus wrapper `FrameNode`, dan gabungkan menjadi `GROUP`.
4. **Audit Akhir:** Pastikan `nestedFrameCount === 0`, `autoLayoutCount === 0`, `missingFonts === 0`, serta inspect hasil screenshot memakai `read_file`.
