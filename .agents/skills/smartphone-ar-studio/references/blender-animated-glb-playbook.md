# Playbook Model 3D & Animasi glTF Blender (`THREE.AnimationMixer`)

Standar khusus model komponen smartphone berlapis tipis dengan animasi bawaan di dalam `.glb`.

---

## 1. Arsitektur Hierarki Ganda (*Anti-Konflik Slider vs AnimationMixer*)
Karena antarmuka WebAR memiliki **Teardown Slider (`0%–100%`)** yang memindahkan posisi `Part_*`, **JANGAN** menganimasikan `location` langsung pada objek induk `Part_*`.

Gunakan pola berikut di Blender:
- **`Part_<Nama>`** (berupa `EMPTY` atau `MESH` pembungkus statis pada frame 1): Digerakkan oleh **Teardown Slider** & menjadi target *raycast click*.
- **`Anim_<Nama>`** (child dari `Part_*`): Diberi *keyframe animation* **relatif lokal** (misal gerak lensa fokus, pulsa gelombang grid, aliran partikel ion, atau cincin fluks induksi Qi Tx→Rx).

Dengan struktur `Part_* -> Anim_*`, saat user menggeser *Teardown Slider* ke `70%` dan menyalakan animasi, sub-animasi tetap berjalan mulus mengikuti posisi terbongkarnya!

---

## 2. Pengaturan Keyframe & Ekspor glTF di Blender 5.x
- **Durasi Loop Mulus:** `scene.frame_start = 1`, `scene.frame_end = 120` pada `30 fps` (siklus 4 detik, posisi frame `1` == `120` dengan `BEZIER` atau `LINEAR` untuk siklus putar/gelombang).
- **Material WebP & Emissive:** Pakai `Principled BSDF`, manfaatkan *Metallic / Roughness* fisik nyata (kaca *roughness ~0.06*, aluminium ~0.28, tembaga coil ~0.22, PCB hijau/obsidian ~0.42) dan *Emission* lembut untuk indikator aktif (`AMOLED`, `Flux Rings`, `Touch Pulse`).
- **Parameter Wajib `bpy.ops.export_scene.gltf`:**
  - `export_format='GLB'`
  - `export_draco_mesh_compression_enable=False` (**Wajib OFF** agar Three.js `0.149.0` ringan tanpa decoder Draco!)
  - `export_animations=True`
  - `export_animation_mode='SCENE'` *(menggabungkan seluruh animasi objek aktif ke satu `AnimationClip` sinkron di `gltf.animations[0]`)*
  - `export_image_format='WEBP'`
  - `export_apply=False` *(penting: biarkan modifier di-apply per objek dengan `apply_modifiers=True` / `bpy.ops.object.convert`, tapi jaga `export_apply=False` atau `use_mesh_modifiers` sesuai versi agar keyframe tidak rusak; cek log hasil `validate_glb.py`)*.

---

## 3. Verifikasi Wajib
```bash
python .agents/skills/smartphone-ar-studio/scripts/validate_glb.py webar/models/CARD-05_wireless.glb
```
Pastikan:
1. Header glTF valid & ukuran `< 2.5 MB` (ideal `< 1.8 MB`).
2. `[OK - Non-Draco]`.
3. Seluruh `Part_*` terdaftar tepat.
4. `Animations : >= 1 clip` terdeteksi di metadata JSON glTF.
