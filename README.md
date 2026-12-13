<div align="center">

# 🎬 Bili Tutorial Archive & Cross-Model 3D Animation Reference

**From Bilibili Creator Corpus → Gemini Style Distillation → ChatGPT 6.3 Astra 3D Motion Replication**

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![Playwright](https://img.shields.io/badge/Playwright-Headless%20Chromium-2EAD33?logo=playwright&logoColor=white)](src/bili_archiver/browser.py)
[![Pipeline](https://img.shields.io/badge/Cross--Model-Gemini%20%E2%86%92%20ChatGPT%206.3%20Astra-7C3AED)](prompts/gemini_to_astra_pipeline.md)
[![Reference Case #01](https://img.shields.io/badge/Case%20%2301-33%20Videos%20Archived-F59E0B)](archives/分析师凯子巨人_1734625176/README.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-10B981.svg)](LICENSE)

*一个开源的 **无头浏览器视频归档插件 + 跨模型教学动画风格蒸馏参考库**。<br/>以 B 站高口碑创作者作为 01 号标杆案例，将「概念切换 · 2D→3D 空间化 · 动画节奏语法」提炼为可迁移至**任意学科模块**的通用视觉参考体系。*

[⚡ ChatGPT 6.3 Astra 一键指令](#-instruction-for-chatgpt-63-astra-direct-reference) · [🧠 Gemini 风格蒸馏](#-stage-1-gemini-multimodal-style-distillation) · [🧪 3D 复刻测试脚本](#-stage-2-astra-3d-replication-test-script) · [🛠 无头插件快速上手](#-headless-archiver-cli--python-plugin)

</div>

---

## 🌟 项目定位与架构

本项目解决一个核心创作痛点：**如何让 AI（如 ChatGPT 6.3 Astra）真正学会顶级知识类 UP 主的“视觉叙事与 3D 动画直觉”，而不是生成千篇一律的枯燥 PPT？**

```mermaid
flowchart LR
    subgraph S1["1. 无头抓取与归档 (Playwright + yt-dlp)"]
        B["Bilibili UP主主页 / 单视频"] --> P["bili-archive 插件<br/>元数据 · 分P · 合集自动分类"]
        P --> G["Google Drive 分类库<br/>+ Colab GPU 逐字稿清洗"]
    end

    subgraph S2["2. Gemini 多模态风格蒸馏"]
        G --> GM["Gemini / NotebookLM<br/>深度理解视频节奏与镜头语言"]
        GM --> SB["STYLE_BIBLE.md<br/>概念切换 · 2D→3D · 语义色板"]
    end

    subgraph S3["3. ChatGPT 6.3 Astra 复刻与跨学科创作"]
        SB --> TS["astra_style_test.py<br/>5-Act 复刻测试与校验"]
        TS --> OUT["任意模块 3D 教学动画<br/>数学 · 物理 · CS/AI · 金融 · 工程"]
    end
```

---

## ⚡ Instruction for ChatGPT 6.3 Astra (Direct Reference)

> **核心使用方式**：将以下指令直接交给 **ChatGPT 6.3 Astra (Actor)**，让它先读取本仓库的风格圣经并运行测试脚本完成复刻校准，再将这套视觉语法迁移到**数学或任意其他学科模块**。

```markdown
You are acting as a 3D Educational Motion Director (ChatGPT 6.3 Astra).
Use this repository (`https://github.com/wangsiyi7/bili-tutorial-archive`) as your primary animation & storytelling reference:

1. **Ingest the Style Reference**:
   - Read `prompts/gemini_to_astra_pipeline.md` (two-stage Gemini -> Astra distillation protocol).
   - Read `style-reference/kaizi_math_style_bible.md` (Case #01 Style Bible: Cognitive Tree framing, 5-Act Concept Transitions T1-T5, 2D->3D spatial elevation with ground projection shadows, Multi-Path parallel analysis, and semantic color tokens).

2. **Run & Replicate the Calibration Test Script First**:
   - Inspect and run `examples/astra_style_test.py --test`.
   - Generate both built-in reference demos (`--topic math_vector` and `--topic ai_attention`, in `--format html` and `--format manim`) to verify your mastery of:
     - T1: Chaos -> Cognitive Tree
     - T2: Symbol -> Geometry (2D orthographic clarity)
     - T3: 2D Flat -> 3D Space (smooth pitch elevation + Z-axis + ground projection shadow)
     - T4: Single Track -> Multi-Path Analysis (Given <-> Target glowing bridge)
     - T5: Micro -> Macro Synthesis (zoom-out docking into the parent tree)

3. **Generalize Beyond Mathematics**:
   - Do NOT restrict yourself to math. Apply the exact same 5-Act transition grammar, controlled camera orbit (8-15 deg/s), semantic color palette (`#38BDF8` Given / `#F59E0B` Target / `#10B981` Bridge / `#F43F5E` Warning), and 2s Aha-hold pacing to whatever target domain/module I give you next (Physics, CS/AI, Economics, Biology, System Architecture, etc.).
```

---

## 🧠 Stage 1: Gemini Multimodal Style Distillation

在交给 ChatGPT 6.3 Astra 之前，先由 **Gemini（NotebookLM / 多模态）** 完整理解目标 UP 主的视频与逐字稿，输出结构化的 `STYLE_BIBLE.md`（而非简单的知识点摘要）：

- **蒸馏指令模板**：[`prompts/gemini_to_astra_pipeline.md`](prompts/gemini_to_astra_pipeline.md)
- **01 号标杆风格圣经（已完成）**：[`style-reference/kaizi_math_style_bible.md`](style-reference/kaizi_math_style_bible.md)
- **01 号标杆完整语料索引**：[`archives/分析师凯子巨人_1734625176/00_核心总览与索引_Brief.md`](archives/分析师凯子巨人_1734625176/00_核心总览与索引_Brief.md)（共 33 期视频，按 4 大模块与 200 MB 导入规则完整编目）

### 跨学科风格迁移矩阵（不限于数学）

| 目标领域 / 模块 | Act 2（2D 痛点与定义） | Act 3（2D → 3D 空间升维） | Act 4（多路并进汇合） |
| :--- | :--- | :--- | :--- |
| **数学** *(向量 / 函数 / 导数)* | 零散坐标与数量积公式 | 平面倾斜 58° 抬升为 3D 向量空间 + 地面投影影子 | 几何投影路 ⇄ 代数坐标路 |
| **CS / AI** *(Transformer Attention)* | 抽象的 $QK^T/\sqrt{d_k}$ 矩阵表 | 升维为 3D 语义嵌入空间 + 发光注意力桥梁 | Query 意图路 ⇄ Key-Value 记忆路 |
| **物理** *(电磁波 / 场论)* | 纸面 1D 正弦波方程 | 展开为正交 3D 电场 $\vec{E}$ 与磁场 $\vec{B}$ 传播空间 | 微分方程路 ⇄ 物理通量直觉路 |
| **金融 / 经济** *(期权定价 / 供需均衡)* | 静态 2D 收益或供需曲线 | 沿 Z 轴挤出时间/波动率形成 3D 曲面 | 市场约束路 ⇄ 最优均衡路 |
| **系统架构** *(分布式共识)* | 平面消息时序图 | 抬升为 3D 状态-时间晶格呈现 Quorum 容错 | Safety 不变量 ⇄ Liveness 活性路径 |

---

## 🧪 Stage 2: Astra 3D Replication Test Script

仓库内置零外部依赖的可运行测试与复刻参考脚本 [`examples/astra_style_test.py`](examples/astra_style_test.py)，同时包含 **数学案例 (`math_vector`)** 与 **非数学跨学科案例 (`ai_attention`)**：

```bash
# 1. 运行风格护栏与生成器自检测试（验证 5-Act 结构、3D 升维、防文字墙与停顿节奏）
python3 examples/astra_style_test.py --test

# 2. 生成可离线直接打开的交互式 3D HTML5 Canvas 动画演示（数学向量案例）
python3 examples/astra_style_test.py --topic math_vector --format html --out /tmp/vector_3d_demo.html

# 3. 生成跨学科非数学 3D 动画演示（Transformer Attention 3D 几何直觉）
python3 examples/astra_style_test.py --topic ai_attention --format html --out /tmp/attention_3d_demo.html

# 4. 导出可直接用 Manim Community Edition 渲染的 3D Python 场景脚本
python3 examples/astra_style_test.py --topic math_vector --format manim --out /tmp/vector_scene.py
```

---

## 🛠 Headless Archiver CLI & Python Plugin

本仓库同时是一个独立可用的 **Python + Playwright 无头浏览器 B 站归档插件**，支持单视频解析、UP 主主页批量导出（自动初始化会话并提取官方合集）、增量同步与 Colab GPU 批量转文字：

### 快速安装

```bash
git clone https://github.com/wangsiyi7/bili-tutorial-archive.git
cd bili-tutorial-archive
bash scripts/setup_env.sh
```

### 常用 CLI 命令

```bash
# 1. 批量导出 UP 主主页全部公开作品并按合集归档（支持增量同步 + 保留学习勾选进度）
bili-archive export https://space.bilibili.com/1734625176 --max-pages 5 --commit

# 2. 解析单条视频元数据（支持完整链接、b23.tv 短链或 BV 号）
bili-archive parse https://www.bilibili.com/video/BV1fg4y1W7pu --json

# 3. 下载单条或批量下载公开视频（媒体自动存入 .gitignore 排除的 media/，字幕存入 notes/）
bili-archive download archives/分析师凯子巨人_1734625176 --limit 5 --dry-run

# 4. 查看所有已归档 UP 主
bili-archive list
```

### 作为独立 Python 插件调用

```python
from bili_archiver import BiliHeadlessPlugin, BrowserConfig, ScrapeOptions

with BiliHeadlessPlugin(browser_config=BrowserConfig(headless=True), archives_dir="archives") as plugin:
    video = plugin.parse_video("BV1fg4y1W7pu")
    result = plugin.export_creator("https://space.bilibili.com/1734625176", options=ScrapeOptions(max_pages=5))
    print(video.title, f"Archived {result.total_videos} videos -> {result.archive_dir}")
```

---

## 📂 仓库结构

```text
bili-tutorial-archive/
├── prompts/
│   └── gemini_to_astra_pipeline.md        # Stage 1 (Gemini) → Stage 2 (ChatGPT 6.3 Astra) 跨模型指令集
├── style-reference/
│   └── kaizi_math_style_bible.md          # Case #01 风格圣经（概念切换 · 2D→3D · 语义色板 · 跨学科矩阵）
├── examples/
│   └── astra_style_test.py                # Astra 3D 风格复刻测试与双案例生成器（HTML 3D / Manim CE / JSON）
├── notebooks/
│   └── Bili_Whisper_Batch_Transcribe.ipynb # Colab T4 GPU 批量音视频转写与 Markdown 清洗脚本
├── archives/
│   ├── CATALOG.md                         # 全部已归档 UP 主总索引
│   └── 分析师凯子巨人_1734625176/          # Case #01：33 期完整索引、CSV、Brief 与学习清单
├── src/bili_archiver/                     # 独立无头浏览器插件源码（Playwright + yt-dlp + CLI）
├── scripts/                               # 环境初始化、云盘分类同步与 Brief 生成脚本
└── tests/                                 # 单元测试套件（pytest）
```

---

## 📜 License & Compliance

- Released under the [MIT License](LICENSE).
- 本项目仅用于公开教学内容的个人学习归档、视觉叙事研究与跨模型动画风格参考，不包含任何 DRM 绕过或付费内容破解能力。大体积视频文件已通过 `.gitignore` 排除出 Git 仓库。
