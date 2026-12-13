#!/usr/bin/env python3
"""Batch download an archived Bilibili UP主's videos and upload them cleanly into categorized Google Drive folders."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

TOPIC_BVIDS = {
    "BV1fg4y1W7pu",  # 向量
    "BV1rt4y1V7Vg",  # 函数扩充版
    "BV13G411p7vX",  # 三角
    "BV1D34y1p7Dc",  # 导数压轴
    "BV1ka411173i",  # 集合
    "BV1rb4y1U76y",  # 不等式
    "BV1c64y1m7Rn",  # 三角恒等式
}

PRIORITY_BVIDS = [
    "BV1tq4y137rW",  # User's requested video first!
]


def sanitize_filename(name: str, max_len: int = 70) -> str:
    cleaned = re.sub(r'[\\/:*?"<>|\r\n]+', "_", name.strip())
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" ._")
    return cleaned[:max_len]


def classify_video(video: dict) -> str:
    series = (video.get("series") or "").strip()
    bvid = video.get("bvid") or ""
    if "如何学习数学" in series:
        return "01_合集_如何学习数学"
    if "多路并进" in series:
        return "02_合集_用多路并进分析法解题解决问题"
    if bvid in TOPIC_BVIDS:
        return "03_知识专题与宏观课"
    return "04_思维方法与高考刷题实战"


def list_existing_bvids_in_folder(folder_id: str) -> dict[str, str]:
    """Return {bvid: drive_file_id} for videos already present in a Drive folder."""
    out = subprocess.check_output(["gdrive", "readonly", "ls", folder_id], text=True)
    found: dict[str, str] = {}
    for line in out.splitlines():
        m_bv = re.search(r"(BV[0-9A-Za-z]{10})", line)
        if m_bv:
            parts = line.split()
            if parts:
                found[m_bv.group(1)] = parts[0]
    return found


def download_video_mp4(url: str, out_path: Path) -> Path:
    """Download public Bilibili video as H.264/AAC MP4 (fallback to best MP4)."""
    out_template = str(out_path.with_suffix(".%(ext)s"))
    cmd = [
        "yt-dlp",
        "--no-playlist",
        "-f",
        "bestvideo[vcodec^=avc1][height<=720]+bestaudio[ext=m4a]/"
        "bestvideo[ext=mp4][height<=720]+bestaudio[ext=m4a]/"
        "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "--merge-output-format",
        "mp4",
        "--postprocessor-args",
        "Merger:-movflags +faststart",
        "--retries",
        "3",
        "--fragment-retries",
        "3",
        "--output",
        out_template,
        url,
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or proc.stdout.strip() or "yt-dlp failed")
    if out_path.exists():
        return out_path
    # Find produced mp4
    mp4s = list(out_path.parent.glob("*.mp4"))
    if not mp4s:
        raise RuntimeError(f"No MP4 produced for {url}")
    return mp4s[0]


def upload_to_gdrive(local_file: Path, parent_id: str) -> str:
    """Upload file to Google Drive folder and return its file ID."""
    out = subprocess.check_output(
        ["gdrive", "mutate", "upload", str(local_file), "--parent", parent_id],
        text=True,
    )
    m = re.search(r"ID:\s*([A-Za-z0-9_-]+)", out)
    if not m:
        raise RuntimeError(f"Upload output missing ID: {out}")
    return m.group(1)


def main() -> int:
    archive_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("archives/分析师凯子巨人_1734625176")
    index_path = archive_dir / "index.json"
    folders_path = archive_dir / "gdrive_folders.json"
    manifest_path = archive_dir / "gdrive_manifest.json"

    index_data = json.loads(index_path.read_text(encoding="utf-8"))
    folders = json.loads(folders_path.read_text(encoding="utf-8"))
    videos: list[dict] = index_data.get("videos") or []

    # Discover already-uploaded files across all category folders
    existing_all: dict[str, dict] = {}
    for cat_name, fid in folders.items():
        if cat_name in ("creator_root", "00_索引与笔记"):
            continue
        for bvid, file_id in list_existing_bvids_in_folder(fid).items():
            existing_all[bvid] = {"folder": cat_name, "folder_id": fid, "file_id": file_id}

    manifest: dict[str, dict] = {}
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest.update(existing_all)

    # Sort: priority BV IDs first, then shorter videos first (so 6h marathon goes last)
    def sort_key(v: dict) -> tuple[int, int, str]:
        bvid = v.get("bvid", "")
        prio = 0 if bvid in PRIORITY_BVIDS else 1
        dur = int(v.get("duration_sec") or 0)
        return (prio, dur, bvid)

    from concurrent.futures import ThreadPoolExecutor, as_completed
    import threading

    ordered = sorted(videos, key=sort_key)
    total = len(ordered)
    ok_count = 0
    failed: list[tuple[str, str]] = []
    manifest_lock = threading.Lock()

    print(f"=== Starting batch sync: {total} total videos ({len(existing_all)} already in Drive) ===", flush=True)

    pending: list[tuple[int, dict]] = []
    for idx, v in enumerate(ordered, start=1):
        bvid = v["bvid"]
        cat = classify_video(v)
        if bvid in manifest and manifest[bvid].get("file_id"):
            print(f"[{idx}/{total}] SKIP (already in Drive/{cat}): {bvid} {v['title']}", flush=True)
            ok_count += 1
        else:
            pending.append((idx, v))

    def process_one(idx: int, v: dict) -> tuple[bool, str, str]:
        bvid = v["bvid"]
        title = v["title"]
        pubdate = v.get("pubdate") or "0000-00-00"
        cat = classify_video(v)
        folder_id = folders[cat]
        safe_title = sanitize_filename(title)
        filename = f"{pubdate}_{bvid}_{safe_title}.mp4"
        print(f"[{idx}/{total}] DOWNLOADING -> {cat}/{filename} ({v.get('duration_fmt', '')})", flush=True)

        tmp_dir = Path(tempfile.mkdtemp(prefix=f"bili_{bvid}_"))
        try:
            mp4_path = download_video_mp4(v["url"], tmp_dir / filename)
            size_mb = mp4_path.stat().st_size / (1024 * 1024)
            print(f"    [{bvid}] Downloaded {size_mb:.1f} MB. Uploading to Drive/{cat}...", flush=True)
            file_id = upload_to_gdrive(mp4_path, folder_id)
            with manifest_lock:
                manifest[bvid] = {
                    "title": title,
                    "folder": cat,
                    "folder_id": folder_id,
                    "file_id": file_id,
                    "filename": mp4_path.name,
                    "size_mb": round(size_mb, 2),
                    "url": f"https://drive.google.com/file/d/{file_id}/view",
                }
                manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"    [{bvid}] OK! Drive ID: {file_id} ({size_mb:.1f} MB)", flush=True)
            return True, bvid, ""
        except Exception as exc:
            print(f"    [{bvid}] FAILED: {exc}", flush=True)
            return False, bvid, str(exc)
        finally:
            shutil.rmtree(tmp_dir, ignore_errors=True)

    if pending:
        with ThreadPoolExecutor(max_workers=3) as pool:
            futs = [pool.submit(process_one, idx, v) for idx, v in pending]
            for fut in as_completed(futs):
                success, bvid, err = fut.result()
                if success:
                    ok_count += 1
                else:
                    failed.append((bvid, err))

    # Upload latest catalog files to 00_索引与笔记
    notes_folder = folders["00_索引与笔记"]
    for fname in ("index.json", "videos.csv", "README.md", "gdrive_manifest.json"):
        fpath = archive_dir / fname
        if fpath.exists():
            try:
                upload_to_gdrive(fpath, notes_folder)
            except Exception as exc:
                print(f"Warning: failed to upload {fname}: {exc}", flush=True)

    print(f"\n=== Batch sync complete: {ok_count}/{total} videos in Google Drive ===", flush=True)
    if failed:
        print("Failed items:", flush=True)
        for bvid, err in failed:
            print(f"  - {bvid}: {err}", flush=True)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
