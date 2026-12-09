#!/usr/bin/env python3
"""
Validator Model 3D (.glb) Beranimasi untuk smartphone-ar-studio:
1. Validitas header glTF 2.0 binary
2. Ukuran file untuk kelancaran WebAR seluler
3. Ada-tidaknya kompresi Draco (wajib NON-DRACO untuk Three.js r149 default di webar/)
4. Daftar node Part_* (Explode Slider & klik), Shell_* (X-Ray), serta glTF AnimationClips
"""
import argparse
import json
import struct
from pathlib import Path


def inspect_glb(path: Path, require_anim: bool = False):
    if not path.exists():
        raise FileNotFoundError(f"File tidak ditemukan: {path}")
    size_bytes = path.stat().st_size
    size_mb = size_bytes / (1024 * 1024)

    with open(path, "rb") as f:
        header = f.read(12)
        if len(header) < 12:
            raise ValueError("File terlalu kecil untuk header GLB valid.")
        magic, version, total_len = struct.unpack("<4sII", header)
        if magic != b"glTF" or version != 2:
            raise ValueError(f"Bukan file glTF 2.0 binary valid (magic={magic}, version={version}).")

        chunk_len, chunk_type = struct.unpack("<II", f.read(8))
        if chunk_type != 0x4E4F534A:  # 'JSON'
            raise ValueError("Chunk pertama bukan JSON glTF.")
        gltf = json.loads(f.read(chunk_len).decode("utf-8"))

    ext_req = gltf.get("extensionsRequired", [])
    ext_used = gltf.get("extensionsUsed", [])
    has_draco = "KHR_draco_mesh_compression" in ext_req or "KHR_draco_mesh_compression" in ext_used

    nodes = gltf.get("nodes", [])
    node_names = [n.get("name", f"<unnamed_{i}>") for i, n in enumerate(nodes)]
    part_nodes = [n for n in node_names if n.startswith("Part_")]
    shell_nodes = [n for n in node_names if "Shell_" in n or "Glass" in n or "Housing" in n]
    images = gltf.get("images", [])
    mime_types = sorted({img.get("mimeType", "embedded/uri") for img in images})
    anims = gltf.get("animations", [])
    anim_summary = [
        f"{a.get('name', f'clip_{i}')}({len(a.get('channels', []))}ch)"
        for i, a in enumerate(anims)
    ]

    print(f"=== GLB REPORT: {path.name} ===")
    print(f"Size         : {size_mb:.2f} MB ({size_bytes:,} bytes)")
    print(f"Status Size  : {'[OPTIMAL]' if size_mb <= 2.5 else '[CUKUP]' if size_mb <= 4.0 else '[PERINGATAN >4MB]'}")
    print(f"Draco Mesh   : {'[ERROR - DRACO TERDETEKSI!]' if has_draco else '[OK - Non-Draco, siap MindAR]'}")
    print(f"Textures     : {len(images)} ({', '.join(mime_types) if mime_types else 'material/procedural'})")
    print(f"Part_* Nodes : {len(part_nodes)} -> {part_nodes}")
    print(f"X-Ray Shells : {len(shell_nodes)} -> {shell_nodes}")
    print(f"Animations   : {len(anims)} clip -> {anim_summary}")

    if has_draco:
        raise SystemExit(2)
    if require_anim and len(anims) == 0:
        raise SystemExit("ERROR: Model tidak memiliki AnimationClip glTF.")
    if not part_nodes:
        raise SystemExit("ERROR: Tidak ditemukan node berawalan Part_.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Validasi file .glb beranimasi untuk WebAR smartphone.")
    p.add_argument("glb", help="Path ke berkas .glb")
    p.add_argument("--require-anim", action="store_true", help="Gagal jika animations == 0.")
    args = p.parse_args()
    inspect_glb(Path(args.glb), require_anim=args.require_anim)
