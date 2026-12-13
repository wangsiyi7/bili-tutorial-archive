# bili-tutorial-archive

基于 **Python + Playwright** 构建的独立无头浏览器（Headless Browser）插件，用于解析 Bilibili 单条视频（核心功能对标在线视频解析工具）、批量导出 UP 主主页作品链接、按课程维度归档整理，并依托本私有 GitHub 仓库持续维护教学内容与学习笔记。

## 核心功能

1. **单视频无头解析（`parse`）**：通过 Headless Chromium 提取 `window.__INITIAL_STATE__` 与 `__playinfo__`，获取标题、UP 主、时长、分 P（多集）列表、标签、合集信息与可用画质流，并支持一键调用 `yt-dlp` 下载公开视频及字幕。
2. **UP 主主页批量导出（`export`）**：输入任意 Bilibili UP 主主页链接（如 `https://space.bilibili.com/<UID>`），通过 Playwright 网络拦截（`x/space/wbi/arc/search`）与 DOM 兜底策略自动翻页抓取作品链接，支持关键词过滤、时长过滤与礼貌延时。
3. **结构化归档与增量同步（`archives/`）**：
   - `index.json`：完整结构化元数据，支持重复运行增量同步。
   - `videos.csv`：带 UTF-8 BOM 的表格文件，Excel 打开无乱码。
   - `README.md`：按合集分组的 Markdown 学习清单，**增量同步时自动保留你已勾选的 `- [x]` 学习进度**。
   - `notes/`：学习笔记与字幕（`.srt` / `.vtt`）目录，纳入 Git 版本管理。
   - `media/`：本地音视频下载目录，已通过 `.gitignore` 排除，避免触碰 GitHub 单文件 100MB 限制。
   - `archives/CATALOG.md`：自动汇总所有已归档 UP 主的总索引。
4. **独立插件 API（`BiliHeadlessPlugin`）**：可作为标准 Python 模块直接被其他自动化脚本或 Agent 调用。

## 快速开始

### 1. 环境初始化

```bash
bash scripts/setup_env.sh
```

或手动安装：

```bash
pip install -e ".[dev]"
playwright install chromium
```

### 2. 批量导出并归档 UP 主作品

```bash
# 基础用法：导出 UP 主主页作品并生成归档
bili-archive export https://space.bilibili.com/123456

# 按关键词筛选教学视频、限制前 5 页，并自动提交到 Git
bili-archive export https://space.bilibili.com/123456 \
  --keyword "教程" \
  --max-pages 5 \
  --min-duration 120 \
  --commit
```

> **提示**：如 Bilibili 空间翻页需要登录态，可从浏览器导出 `cookies.txt` 或 `cookies.json` 放到 `cookies/bili_cookies.txt`（已 `.gitignore` 忽略，不会上传到 GitHub），并通过 `--cookies cookies/bili_cookies.txt` 传入。

### 3. 单视频解析与下载

```bash
# 解析单条视频元数据（支持完整链接、b23.tv 短链或 BV 号）
bili-archive parse https://www.bilibili.com/video/BV1xx411c7mD

# 输出 JSON
bili-archive parse BV1xx411c7mD --json

# 解析并下载公开视频与字幕
bili-archive parse BV1xx411c7mD --download --out downloads/
```

### 4. 批量下载已归档 UP 主的媒体到本地 `media/`

```bash
# 预览将执行的 yt-dlp 命令（不实际下载）
bili-archive download archives/<UP主目录> --limit 5 --dry-run

# 实际下载前 5 个未下载视频（视频存入 media/，字幕存入 notes/subtitles/）
bili-archive download archives/<UP主目录> --limit 5
```

### 5. 查看全部归档目录

```bash
bili-archive list
```

## 作为独立 Python 插件调用

```python
from bili_archiver import BiliHeadlessPlugin, BrowserConfig, ScrapeOptions

config = BrowserConfig(headless=True, cookies_file="cookies/bili_cookies.txt")

with BiliHeadlessPlugin(browser_config=config, archives_dir="archives") as plugin:
    # 1. 单视频解析
    video = plugin.parse_video("BV1xx411c7mD")
    print(video.title, video.duration_fmt, len(video.parts))

    # 2. 批量导出并归档 UP 主主页
    sync_result = plugin.export_creator(
        "https://space.bilibili.com/123456",
        options=ScrapeOptions(max_pages=5, keyword="实战"),
    )
    print(f"Archived {sync_result.total_videos} videos to {sync_result.archive_dir}")
```

## 仓库目录结构

```text
bili-tutorial-archive/
├── archives/                  # 所有 UP 主的归档目录与总索引 CATALOG.md
│   └── <UP主>_<UID>/
│       ├── index.json         # 结构化元数据（Git 跟踪）
│       ├── videos.csv         # 表格清单（Git 跟踪）
│       ├── README.md          # Markdown 学习清单（Git 跟踪）
│       ├── notes/             # 学习笔记与字幕（Git 跟踪）
│       └── media/             # 本地视频/音频文件（.gitignore 排除）
├── scripts/setup_env.sh       # 一键环境初始化脚本
├── src/bili_archiver/         # 无头浏览器插件核心源码
└── tests/                     # 单元测试套件
```

## 合规与使用说明

本工具仅用于个人学习归档、公开教学内容整理与笔记管理，不包含任何 DRM 绕过或付费内容破解能力。请遵守 Bilibili 服务条款及创作者版权声明。
