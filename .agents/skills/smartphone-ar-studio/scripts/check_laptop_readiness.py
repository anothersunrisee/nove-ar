#!/usr/bin/env python3
"""
Cek Kesiapan Laptop & Lingkungan Tools untuk Pipeline Flashcard AR Studio.
Mengukur CPU, RAM, GPU/VRAM, Disk, Python libs, Node.js, Blender, dan folder referensi/.
"""
import argparse
import ctypes
import glob
import importlib.util
import json
import os
import platform
import shutil
import subprocess
from pathlib import Path


def get_ram_gb():
    sys_name = platform.system()
    try:
        if sys_name == "Windows":
            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong),
                    ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]
            stat = MEMORYSTATUSEX()
            stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))
            return round(stat.ullTotalPhys / (1024 ** 3), 2), round(stat.ullAvailPhys / (1024 ** 3), 2)
        if sys_name == "Linux" and os.path.exists("/proc/meminfo"):
            info = {}
            with open("/proc/meminfo", "r", encoding="utf-8") as f:
                for line in f:
                    k, v = line.split(":", 1)
                    info[k.strip()] = int(v.strip().split()[0])
            tot = info.get("MemTotal", 0) / (1024 ** 2)
            avail = info.get("MemAvailable", info.get("MemFree", 0)) / (1024 ** 2)
            return round(tot, 2), round(avail, 2)
        if sys_name == "Darwin":
            tot_bytes = int(subprocess.check_output(["sysctl", "-n", "hw.memsize"], text=True).strip())
            return round(tot_bytes / (1024 ** 3), 2), None
    except Exception:
        pass
    return None, None


def get_gpu_info():
    gpus = []
    # Check NVIDIA first via nvidia-smi
    if shutil.which("nvidia-smi"):
        try:
            out = subprocess.check_output(
                ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"],
                text=True,
                stderr=subprocess.DEVNULL,
            ).strip()
            for line in out.splitlines():
                parts = [p.strip() for p in line.split(",")]
                if parts:
                    name = parts[0]
                    vram_mb = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else None
                    gpus.append({"name": name, "vram_mb": vram_mb, "dedicated": True})
        except Exception:
            pass

    if not gpus and platform.system() == "Windows":
        try:
            ps = "Get-CimInstance Win32_VideoController | Select-Object Name,AdapterRAM | ConvertTo-Json"
            out = subprocess.check_output(["powershell", "-NoProfile", "-Command", ps], text=True, stderr=subprocess.DEVNULL).strip()
            if out:
                items = json.loads(out)
                if isinstance(items, dict):
                    items = [items]
                for it in items:
                    name = (it.get("Name") or "").strip()
                    ram = it.get("AdapterRAM") or 0
                    vram_mb = int(ram / (1024 * 1024)) if ram else None
                    is_ded = any(k in name.upper() for k in ("NVIDIA", "RTX", "GTX", "RADEON RX", "ARC A"))
                    gpus.append({"name": name, "vram_mb": vram_mb, "dedicated": is_ded})
        except Exception:
            pass
    elif not gpus and platform.system() == "Darwin":
        try:
            out = subprocess.check_output(["system_profiler", "SPDisplaysDataType", "-json"], text=True, stderr=subprocess.DEVNULL)
            data = json.loads(out)
            for disp in data.get("SPDisplaysDataType", []):
                name = disp.get("sppci_model", "Apple GPU")
                is_apple = "APPLE" in name.upper() or platform.machine() == "arm64"
                gpus.append({"name": name, "vram_mb": None, "dedicated": is_apple})
        except Exception:
            pass
    return gpus


def find_blender():
    cmd = shutil.which("blender")
    candidates = [cmd] if cmd else []
    if platform.system() == "Windows":
        candidates.extend(sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender *\blender.exe"), reverse=True))
    elif platform.system() == "Darwin":
        candidates.append("/Applications/Blender.app/Contents/MacOS/Blender")

    for p in candidates:
        if p and os.path.exists(p):
            try:
                ver = subprocess.check_output([p, "--version"], text=True, stderr=subprocess.DEVNULL).splitlines()[0].strip()
                return {"installed": True, "path": p, "version": ver}
            except Exception:
                return {"installed": True, "path": p, "version": "terdeteksi"}
    return {"installed": False, "path": None, "version": None}


def check_cmd_version(cmd, flag="--version"):
    p = shutil.which(cmd)
    if not p:
        return {"installed": False, "version": None}
    try:
        out = subprocess.check_output([p, flag], text=True, stderr=subprocess.STDOUT).splitlines()[0].strip()
        return {"installed": True, "version": out}
    except Exception:
        return {"installed": True, "version": "ok"}


def scan_referensi(root_dir: Path):
    ref_dir = root_dir / "referensi"
    if not ref_dir.exists():
        ref_dir = root_dir / "refrence"
    if not ref_dir.exists():
        return []
    exts = {".png", ".jpg", ".jpeg", ".webp", ".svg", ".pdf", ".jfif"}
    return [p.name for p in sorted(ref_dir.iterdir()) if p.is_file() and p.suffix.lower() in exts]


def main():
    parser = argparse.ArgumentParser(description="Diagnosa kesiapan laptop untuk pipeline Flashcard AR.")
    parser.add_argument("--json", action="store_true", help="Tampilkan output JSON.")
    parser.add_argument("--root", default=".", help="Root folder proyek.")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    total_ram, avail_ram = get_ram_gb()
    gpus = get_gpu_info()
    blender = find_blender()
    node = check_cmd_version("node", "-v")
    git = check_cmd_version("git", "--version")
    vercel = check_cmd_version("vercel", "--version")
    disk_free_gb = round(shutil.disk_usage(root).free / (1024 ** 3), 2)
    py_mods = {m: importlib.util.find_spec(m) is not None for m in ("PIL", "numpy", "cv2")}
    ref_files = scan_referensi(root)

    has_strong_gpu = any(g.get("dedicated") and (g.get("vram_mb") or 4096) >= 3500 for g in gpus)
    is_apple_silicon = platform.system() == "Darwin" and platform.machine() == "arm64"

    if blender["installed"] and ((total_ram or 0) >= 15.0) and (has_strong_gpu or is_apple_silicon):
        verdict = "FULL_PIPELINE_BLENDER"
        summary = "Laptop SANGAT KUAT: siap menjalankan pipeline penuh (Antigravity + Blender PBR/WebP + Figma + WebAR)."
    elif blender["installed"] and ((total_ram or 0) >= 7.5):
        verdict = "HYBRID_BLENDER_LIGHT"
        summary = "Laptop CUKUP untuk Blender ringan (Eevee / Low-Medium poly <60k tris) atau kombinasi Gemini Web GLB + Figma."
    else:
        verdict = "LITE_GEMINI_WEB_GLB"
        summary = "Disarankan JALUR RINGAN: desain kartu 2D/Figma di Antigravity, lalu generate model .glb via Gemini Website (Three.js GLTFExporter / Image-to-3D)."

    report = {
        "os": f"{platform.system()} {platform.release()} ({platform.machine()})",
        "cpu_cores_logical": os.cpu_count(),
        "ram_total_gb": total_ram,
        "ram_available_gb": avail_ram,
        "disk_free_gb": disk_free_gb,
        "gpus": gpus,
        "tools": {
            "python": platform.python_version(),
            "python_packages": py_mods,
            "node": node,
            "git": git,
            "vercel": vercel,
            "blender": blender,
        },
        "referensi_files_found": ref_files,
        "verdict": verdict,
        "summary": summary,
    }

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return

    print("=== FLASHCARD AR STUDIO — CEK KESIAPAN LAPTOP ===")
    print(f"OS           : {report['os']}")
    print(f"CPU Cores    : {report['cpu_cores_logical']} logical")
    print(f"RAM          : {total_ram} GB total (tersedia {avail_ram} GB)")
    print(f"Disk Kosong  : {disk_free_gb} GB")
    if gpus:
        for g in gpus:
            vtxt = f" | ~{g['vram_mb']} MB VRAM" if g.get("vram_mb") else ""
            print(f"GPU          : {g['name']}{vtxt}")
    else:
        print("GPU          : Tidak terdeteksi / iGPU standar")
    print(f"Python       : {report['tools']['python']} (PIL={py_mods['PIL']}, numpy={py_mods['numpy']}, cv2={py_mods['cv2']})")
    print(f"Node.js      : {node['version'] if node['installed'] else 'Belum terpasang (opsional untuk QR batch / npx vercel)'}")
    print(f"Vercel CLI   : {vercel['version'] if vercel['installed'] else 'Belum terpasang (opsional; bisa deploy lewat GitHub -> vercel.com atau npx vercel)'}")
    print(f"Blender      : {blender['version']} ({blender['path']})" if blender["installed"] else "Blender      : Tidak terpasang")
    print(f"referensi/   : {len(ref_files)} file ({', '.join(ref_files[:6]) if ref_files else 'kosong'})")
    print("-" * 52)
    print(f"REKOMENDASI  : [{verdict}]")
    print(f"KESIMPULAN   : {summary}")
    print("HOSTING AR   : WebAR Mandiri (webar/ MindAR + Three.js) -> Deploy ke Vercel (bukan Assemblr Edu).")


if __name__ == "__main__":
    main()
