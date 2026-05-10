#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DAV2MP4 - Dahua DVR Video Repair Tool
Converts Dahua private format (HVAG/dhavp) to standard playable MP4.

Usage:
  1. Drag & drop video files onto the exe/py icon
  2. Double-click to process all videos in current directory
  3. Command line: python dav2mp4.py video.mp4
"""

import os, sys, subprocess, time
from pathlib import Path


def wait_exit():
    try:
        input("\nPress Enter to exit...")
    except:
        pass


def find_ffmpeg():
    exe_dir = Path(sys.argv[0]).parent.resolve()
    local_ff = exe_dir / 'ffmpeg.exe'
    if local_ff.exists():
        return str(local_ff)
    for c in ['ffmpeg', r'C:\ffmpeg\bin\ffmpeg.exe']:
        try:
            r = subprocess.run([c, '-version'], capture_output=True, timeout=5)
            if b'ffmpeg' in (r.stdout + r.stderr).lower():
                return c
        except:
            continue
    return None


def extract_h264(dav_path, out_path):
    fsize = os.path.getsize(dav_path)
    print(f"[1/2] Analyzing ({fsize/1024/1024:.0f} MB)")
    with open(dav_path, 'rb') as f:
        data = f.read()
    start = data.find(b'\x00\x00\x01\x67')
    if start < 0:
        print("  [!] No H.264 video stream found")
        return False
    nals, pos = [], start
    while pos < len(data):
        idx = data.find(b'\x00\x00\x01', pos)
        if idx < 0:
            break
        if idx + 4 <= len(data) and (data[idx + 3] & 0x1F) in (1, 5, 6, 7, 8, 9):
            nals.append(idx)
        pos = idx + 3
    if not nals:
        print("  [!] No video frames found")
        return False
    with open(out_path, 'wb') as fout:
        for i, off in enumerate(nals):
            end = nals[i + 1] if i + 1 < len(nals) else fsize
            chunk = data[off:end]
            if len(chunk) >= 4:
                fout.write(b'\x00\x00\x00\x01' + chunk[3:])
    sz = os.path.getsize(out_path)
    print(f"[1/2] Extracted: {sz/1024/1024:.0f} MB ({len(nals)} frames)")
    return True


def remux_mp4(h264_path, mp4_path):
    print(f"[2/2] Remuxing...", end=' ', flush=True)
    r = subprocess.run(
        ['ffmpeg', '-y', '-f', 'h264', '-i', h264_path, '-c', 'copy', mp4_path],
        capture_output=True, timeout=600
    )
    if r.returncode != 0:
        print("failed")
        return False
    sz = os.path.getsize(mp4_path)
    print(f"done ({sz/1024/1024:.0f} MB)")
    return True


def process(fpath):
    name = os.path.basename(fpath)
    if not name.lower().endswith(('.mp4', '.dav')) or '_fixed' in name:
        return True
    base = os.path.splitext(fpath)[0]
    tmp = base + '_temp.h264'
    out = base + '_fixed.mp4'
    if os.path.exists(out):
        print(f"  [{os.path.basename(out)}] already exists, skipped")
        return True
    print(f"\n>> {name}")
    t0 = time.time()
    ok = extract_h264(fpath, tmp)
    if not ok:
        if os.path.exists(tmp):
            os.remove(tmp)
        return False
    ok = remux_mp4(tmp, out)
    if os.path.exists(tmp):
        os.remove(tmp)
    if ok:
        print(f"  Done in {time.time() - t0:.0f}s")
        print(f"  -> {os.path.basename(out)}")
    return ok


if __name__ == '__main__':
    print("=" * 56)
    print("  DAV2MP4 - Dahua DVR Video Repair Tool")
    print("  Private format -> Standard MP4")
    print("=" * 56)

    ff = find_ffmpeg()
    if not ff:
        print("\n[!] ffmpeg not found!")
        print("    Download: https://www.gyan.dev/ffmpeg/builds/")
        print("    Place ffmpeg.exe next to this exe, or add to PATH")
        wait_exit()
        sys.exit(1)
    print(f"  ffmpeg: OK\n")

    files = []
    for arg in sys.argv[1:]:
        p = Path(arg.strip().strip('"'))
        if p.is_file():
            files.append(str(p.resolve()))
        elif p.is_dir():
            for f in sorted(p.iterdir()):
                if f.is_file() and f.suffix.lower() in ('.mp4', '.dav') and '_fixed' not in f.name:
                    files.append(str(f.resolve()))
    if not files:
        script_dir = Path(sys.argv[0]).parent.resolve()
        for f in sorted(script_dir.iterdir()):
            if f.is_file() and f.suffix.lower() in ('.mp4', '.dav') and '_fixed' not in f.name:
                files.append(str(f))

    if not files:
        print("[!] No video files found (.mp4 / .dav)")
        print("    - Drag & drop files onto this exe")
        print("    - Or double-click to process current directory")
        wait_exit()
        sys.exit(1)

    print(f"Found {len(files)} file(s):\n")
    for f in files:
        print(f"  [{os.path.getsize(f)/1024/1024:.0f}MB] {os.path.basename(f)}")
    print()

    ok = fail = 0
    for f in files:
        if process(f):
            ok += 1
        else:
            fail += 1

    print(f"\n{'─'*56}")
    print(f"Done: {ok}/{len(files)} succeeded" + (f", {fail} failed" if fail else ""))
    print("Output: _fixed.mp4 in source directory")

    wait_exit()
