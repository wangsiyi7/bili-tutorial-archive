#!/usr/bin/env python3
"""Generate a comprehensive Core Brief MD file for Gemini Notebook (NotebookLM) tone-setting and indexing."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

CATEGORIES = [
    ("01_合集_如何学习数学", "合集一：如何学习数学（底层学习观与学科认知树）"),
    ("02_合集_用多路并进分析法解题解决问题", "合集二：用「多路并进分析法」解题解决问题"),
    ("03_知识专题与宏观课", "专题三：高中数学核心知识专题与宏观框架课"),
    ("04_思维方法与高考刷题实战", "专题四：理科思维方法论、刷题流程与高考真题实战"),
]

TOPIC_BVIDS = {
    "BV1fg4y1W7pu",
    "BV1rt4y1V7Vg",
    "BV13G411p7vX",
    "BV1D34y1p7Dc",
    "BV1ka411173i",
    "BV1rb4y1U76y",
    "BV1c64y1m7Rn",
}


def classify_video(v: dict) -> str:
    series = (v.get("series") or "").strip()
    bvid = v.get("bvid") or ""
    if "如何学习数学" in series:
        return "01_合集_如何学习数学"
    if "多路并进" in series:
        return "02_合集_用多路并进分析法解题解决问题"
    if bvid in TOPIC_BVIDS:
        return "03_知识专题与宏观课"
    return "04_思维方法与高考刷题实战"


def short_summary(v: dict) -> str:
    desc = (v.get("description") or "").replace("\n", " ").strip()
    title = (v.get("title") or "").strip()
    # Filter out generic placeholder descriptions
    if desc and desc not in ("-", "知识是一种新式性感") and len(desc) >= 12:
        return desc[:110] + ("..." if len(desc) > 110 else "")
    # Fallback concise summary derived from title
    if "函数" in title:
        return "从本质定义与结构出发，用宏观视角梳理高中函数核心理解框架。"
    if "三角" in title:
        return "打破碎片化背公式误区，以联结性知识结构串联三角函数与恒等式。"
    if "向量" in title:
        return "高中数学宏观课向量专题，建立几何与代数统一的向量理解框架。"
    if "导数" in title:
        return "高考导数压轴题深度拆解，演示如何从高维视角展开解题思路。"
    if "立体几何" in title:
        return "立体几何大题通用解题思路与思维模型讲解。"
    if "不等式" in title:
        return "通过由易到难的心路历程，讲解高中不等式放缩思路的来源。"
    if "集合" in title:
        return "以「集合」为例，示范如何精读教材获得深刻学科理解。"
    if "多路并进" in title or "思维模型" in title or "思路" in title:
        return "系统拆解理科解题思维程序（多路并进分析法 / 思路降维 / 超前模拟运算）。"
    if "刷题" in title or "记忆" in title or "盲区" in title:
        return "聚焦高效学习流程、科学刷题策略与避免学习盲区的实操方法。"
    if "新高考" in title or "高考" in title:
        return "结合新高考数学真题，解析反套路命题趋势与实战破题方法。"
    return "高中数学宏观思维与解题方法论核心课程。"


def main() -> int:
    archive_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("archives/分析师凯子巨人_1734625176")
    index_data = json.loads((archive_dir / "index.json").read_text(encoding="utf-8"))
    folders = json.loads((archive_dir / "gdrive_folders.json").read_text(encoding="utf-8"))
    manifest_path = archive_dir / "gdrive_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}

    creator = index_data.get("creator") or {}
    videos = index_data.get("videos") or []

    grouped: dict[str, list[dict]] = {k: [] for k, _ in CATEGORIES}
    for v in videos:
        grouped[classify_video(v)].append(v)

    # Sort each group chronologically (oldest -> newest) for clear learning progression
    for k in grouped:
        grouped[k].sort(key=lambda x: (x.get("pubdate") or "", x.get("bvid") or ""))

    under_200 = []
    over_200 = []
    for v in videos:
        m = manifest.get(v["bvid"]) or {}
        sz = m.get("size_mb")
        if sz is not None and sz > 200:
            over_200.append((v, sz))
        else:
            under_200.append((v, sz))

    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    creator_drive_url = f"https://drive.google.com/drive/folders/{folders.get('creator_root', '')}"

    lines = [
        "# 核心总览与索引（Brief）：B 站「分析师凯子巨人」高中数学体系课",
        "",
        "> **NotebookLM / Gemini Notebook 笔记本基调说明（请最先导入本文件）**",
        ">",
        "> 本笔记本收录了 B 站数学教育博主 **分析师凯子巨人**（UID: `1734625176`）发布的全部 **33 期**公开教学视频与对应文字逐字稿。全部内容围绕「**拒绝机械刷题与碎片化背套路，建立宏观知识结构与可迁移的理科思考程序**」展开。",
        ">",
        "> 在后续基于本笔记本进行提问、总结、出题或复习规划时，请始终遵循凯子老师的核心方法论体系：",
        "> 1. **学科认知树与联结性知识**：从教材本质定义出发，把零散公式串联成宏观知识框架（如函数、三角、向量、集合、不等式、导数）。",
        "> 2. **多路并进分析法**：面对综合题与压轴题，不靠“灵光一现”，而是从已知条件与目标结论双向/多路推进，构建系统化的思考程序。",
        "> 3. **思路降维与超前模拟运算**：先在宏观层面拆解问题结构、预判运算路径，再落笔执行计算。",
        "> 4. **科学刷题与认知盲区排查**：明确刷题的目的不是堆量，而是检验认知树漏洞与固化思维模型。",
        "",
        "## 基本档案",
        "",
        f"- **UP 主名称**：{creator.get('name', '分析师凯子巨人')}",
        f"- **B 站主页**：{creator.get('space_url', 'https://space.bilibili.com/1734625176')}",
        f"- **收录视频总数**：{len(videos)} 集（发布时间跨度：2021-05 至 2023-03）",
        f"- **Google 云盘总目录**：[点击打开云盘根目录]({creator_drive_url})",
        f"- **索引更新时间**：`{now_str}`",
        "",
        "## NotebookLM 导入策略（200 MB 体积阈值）",
        "",
        f"- **≤ 200 MB 视频（共 {len(under_200)} 集）**：可直接导入**视频本体 + 清洗后的 `.md` 逐字稿**（均存放在 Google 云盘对应分类目录与 `05_文字逐字稿与整理MD/`）。",
        f"- **> 200 MB 长视频（共 {len(over_200)} 集）**：因超出单文件 200 MB 上限，**仅导入 Colab 清洗生成的 `.md` 文字逐字稿**即可，视频本体保留在 Google 云盘供随时回看：",
    ]

    if over_200:
        for v, sz in over_200:
            lines.append(f"  - `{v['bvid']}`《{v['title']}》（`{sz:.1f} MB`，时长 `{v.get('duration_fmt', '')}`）→ 导入 `.md` 逐字稿")
    else:
        lines.append("  - （当前已入库视频均 ≤ 200 MB，待全部同步完成后自动更新此列表）")

    lines.append("")
    lines.append("## 全部 33 期视频分类索引与简要概括")
    lines.append("")

    for cat_key, cat_title in CATEGORIES:
        cat_videos = grouped[cat_key]
        cat_folder_url = f"https://drive.google.com/drive/folders/{folders.get(cat_key, '')}"
        lines.append(f"### {cat_title}（{len(cat_videos)} 集）")
        lines.append("")
        lines.append(f"- 云盘目录：[{cat_key}]({cat_folder_url})")
        lines.append("")
        lines.append("| 发布时间 | 视频标题 & 简要概括 | 时长 | 体积 / 导入建议 | 相关链接 |")
        lines.append("| :--- | :--- | :---: | :---: | :--- |")
        for v in cat_videos:
            bvid = v["bvid"]
            pub = v.get("pubdate") or "-"
            title = (v.get("title") or "").replace("|", "\\|")
            dur = v.get("duration_fmt") or "-"
            summary = short_summary(v).replace("|", "\\|")
            bili_url = v.get("url") or f"https://www.bilibili.com/video/{bvid}/"
            m = manifest.get(bvid) or {}
            sz = m.get("size_mb")
            drive_url = m.get("url")
            if sz is None:
                size_col = "同步中"
            elif sz > 200:
                size_col = f"{sz:.1f} MB (用MD)"
            else:
                size_col = f"{sz:.1f} MB (视频+MD)"
            link_parts = [f"[B站]({bili_url})"]
            if drive_url:
                link_parts.append(f"[云盘]({drive_url})")
            links_str = " / ".join(link_parts)
            lines.append(f"| {pub} | **{title}**<br>{summary} | {dur} | {size_col} | {links_str} |")
        lines.append("")

    out_path = archive_dir / "00_核心总览与索引_Brief.md"
    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Generated Brief MD: {out_path} ({len(videos)} videos, {len(over_200)} >200MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
