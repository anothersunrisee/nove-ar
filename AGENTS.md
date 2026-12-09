# Agent Instructions — Smartphone Hardware AR (`nove.ar`)

Ikuti instruksi di [GEMINI.md](./GEMINI.md) dan skill utama [.agents/skills/smartphone-ar-studio/SKILL.md](./.agents/skills/smartphone-ar-studio/SKILL.md).

Ringkasan cepat:
- Seluruh 5 kartu (`/smartphone`, `/touchscreen`, `/battery`, `/camera`, `/wireless`) harus sinkron antara `assets/3d-models/glb/models-manifest.json`, `webar/js/cards-config.js`, `webar/js/app.js`, dan `webar/vercel.json`.
- Pastikan setiap `.glb` non-Draco, punya node `Part_*` (untuk klik & Teardown Slider) serta `AnimationClip` valid (`animations >= 1`).
- Pastikan desain kartu Figma tidak pernah memakai 1 `<svg>` penuh maupun nested `FRAME`/Auto Layout.
