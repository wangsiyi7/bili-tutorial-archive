#!/usr/bin/env python3
"""ChatGPT 6.3 Astra — 5-Act Concept Transition & 2D-to-3D Animation Replication Test Harness.

This standalone reference script validates and demonstrates the visual grammar distilled in
`style-reference/kaizi_math_style_bible.md`:
  - Act 1 (T1): Chaos -> Cognitive Tree (Macro Hook)
  - Act 2 (T2): Symbol -> Geometry (2D Clarity)
  - Act 3 (T3): 2D Flat -> 3D Space (Perspective Elevation + Projection Shadow)
  - Act 4 (T4): Single Track -> Multi-Path Analysis (Given <-> Target Bridge)
  - Act 5 (T5): Micro -> Macro Synthesis (Dock back into Cognitive Tree)

Usage:
  python3 examples/astra_style_test.py --test
  python3 examples/astra_style_test.py --topic math_vector --format html --out /tmp/vector_3d_demo.html
  python3 examples/astra_style_test.py --topic ai_attention --format html --out /tmp/attention_3d_demo.html
  python3 examples/astra_style_test.py --topic math_vector --format manim --out /tmp/vector_scene.py
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

STYLE_TOKENS: dict[str, Any] = {
    "canvas_bg": "#0B1020",
    "grid_primary": "#1E293B",
    "given_condition": "#38BDF8",
    "target_goal": "#F59E0B",
    "insight_bridge": "#10B981",
    "misconception_warning": "#F43F5E",
    "neutral_text": "#F8FAFC",
    "muted_label": "#94A3B8",
}


@dataclass
class ActBeat:
    act_id: str
    transition_code: str
    headline: str
    formula_or_cue: str
    camera_mode: str  # "2d_ortho" | "3d_perspective"
    camera_pitch_deg: float
    camera_orbit_deg: float
    duration_sec: float
    aha_hold_sec: float
    narration: str


@dataclass
class StoryboardSpec:
    topic_key: str
    domain: str
    title: str
    subtitle: str
    beats: list[ActBeat]

    def to_dict(self) -> dict[str, Any]:
        return {
            "topic_key": self.topic_key,
            "domain": self.domain,
            "title": self.title,
            "subtitle": self.subtitle,
            "style_tokens": STYLE_TOKENS,
            "beats": [asdict(b) for b in self.beats],
        }


BUILTIN_SPECS: dict[str, StoryboardSpec] = {
    "math_vector": StoryboardSpec(
        topic_key="math_vector",
        domain="Mathematics",
        title="高中向量知识的宏观理解",
        subtitle="Case #01 (Math): From Scattered Formulas to 3D Geometric Alignment",
        beats=[
            ActBeat(
                act_id="act_1_hook",
                transition_code="T1: Chaos -> Structure",
                headline="别背零散公式：向量是连接几何与代数的桥梁",
                formula_or_cue="Cognitive Tree: Geometry <-> Vector <-> Algebra",
                camera_mode="2d_ortho",
                camera_pitch_deg=0.0,
                camera_orbit_deg=0.0,
                duration_sec=5.0,
                aha_hold_sec=1.5,
                narration="先拉高视角：把零散的向量公式收束到统一的学科认知树节点上。",
            ),
            ActBeat(
                act_id="act_2_flat_problem",
                transition_code="T2: Symbol -> Geometry",
                headline="符号具象化：坐标只是基底分解的投影",
                formula_or_cue="a = x*e1 + y*e2   |   a · b = |a||b|cos(θ)",
                camera_mode="2d_ortho",
                camera_pitch_deg=10.0,
                camera_orbit_deg=0.0,
                duration_sec=6.0,
                aha_hold_sec=2.0,
                narration="蓝色表示已知向量 a，琥珀色表示目标向量 b，符号逐项映射为有向线段。",
            ),
            ActBeat(
                act_id="act_3_3d_elevation",
                transition_code="T3: 2D Flat -> 3D Space",
                headline="升维透视：2D 平面抬升为 3D 向量空间与投影影子",
                formula_or_cue="Proj_b(a) -> 3D Elevation + Ground Shadow",
                camera_mode="3d_perspective",
                camera_pitch_deg=58.0,
                camera_orbit_deg=35.0,
                duration_sec=7.0,
                aha_hold_sec=2.2,
                narration="平面平滑倾斜至 58°，拉出 Z 轴与地面正交投影，直观看见数量积的几何本质。",
            ),
            ActBeat(
                act_id="act_4_multipath_reasoning",
                transition_code="T4: Single Track -> Multi-Path",
                headline="多路并进分析法：几何投影与代数坐标在中间汇合",
                formula_or_cue="Left: Geometric Projection  <==>  Right: Algebraic Coordinates",
                camera_mode="3d_perspective",
                camera_pitch_deg=48.0,
                camera_orbit_deg=65.0,
                duration_sec=7.0,
                aha_hold_sec=2.0,
                narration="左路从几何投影切入，右路从建系坐标推进，绿色桥梁在极化恒等式节点汇合。",
            ),
            ActBeat(
                act_id="act_5_synthesis_zoomout",
                transition_code="T5: Micro -> Macro Synthesis",
                headline="宏观收束：单个专题归位至高中数学认知树",
                formula_or_cue="Module Complete -> Docked in Macro Math Tree",
                camera_mode="2d_ortho",
                camera_pitch_deg=0.0,
                camera_orbit_deg=0.0,
                duration_sec=4.5,
                aha_hold_sec=2.0,
                narration="镜头平稳拉远，向量模块折叠为发光徽章，挂回整个知识体系。",
            ),
        ],
    ),
    "ai_attention": StoryboardSpec(
        topic_key="ai_attention",
        domain="Computer Science / AI",
        title="Transformer Attention 的 3D 几何直觉",
        subtitle="Case #02 (Cross-Domain Transfer): Same Creator Grammar Applied to AI",
        beats=[
            ActBeat(
                act_id="act_1_hook",
                transition_code="T1: Chaos -> Structure",
                headline="别被矩阵吓倒：Attention 本质是语义空间里的动态检索",
                formula_or_cue="Cognitive Tree: Tokens -> Embeddings -> Attention -> Context",
                camera_mode="2d_ortho",
                camera_pitch_deg=0.0,
                camera_orbit_deg=0.0,
                duration_sec=5.0,
                aha_hold_sec=1.5,
                narration="将抽象的深度学习公式放回信息检索的宏观认知树。",
            ),
            ActBeat(
                act_id="act_2_flat_problem",
                transition_code="T2: Symbol -> Geometry",
                headline="从静态矩阵到方向对齐：Query 与 Key 的相似度",
                formula_or_cue="Attention(Q,K,V) = softmax(Q K^T / sqrt(d_k)) V",
                camera_mode="2d_ortho",
                camera_pitch_deg=12.0,
                camera_orbit_deg=0.0,
                duration_sec=6.0,
                aha_hold_sec=2.0,
                narration="蓝色代表 Query 提问向量，琥珀色代表 Key 记忆向量，点积即语义对齐度。",
            ),
            ActBeat(
                act_id="act_3_3d_elevation",
                transition_code="T3: 2D Flat -> 3D Space",
                headline="2D 矩阵升维为 3D 语义向量云与发光注意力连线",
                formula_or_cue="3D Semantic Manifold + Weighted Attention Rays",
                camera_mode="3d_perspective",
                camera_pitch_deg=56.0,
                camera_orbit_deg=40.0,
                duration_sec=7.0,
                aha_hold_sec=2.2,
                narration="表格抬升为三维嵌入空间，高权重 token 之间点亮绿色能量桥梁并投下投影锚点。",
            ),
            ActBeat(
                act_id="act_4_multipath_reasoning",
                transition_code="T4: Single Track -> Multi-Path",
                headline="多路并进：多头注意力并行捕捉语法与语义双轨关系",
                formula_or_cue="Head 1 (Syntax Path)  <==>  Head 2 (Semantic Path)",
                camera_mode="3d_perspective",
                camera_pitch_deg=46.0,
                camera_orbit_deg=72.0,
                duration_sec=7.0,
                aha_hold_sec=2.0,
                narration="不同子空间并行计算，再通过线性映射融合为最终上下文向量。",
            ),
            ActBeat(
                act_id="act_5_synthesis_zoomout",
                transition_code="T5: Micro -> Macro Synthesis",
                headline="收束归位：Attention 模块接入完整 Transformer 架构树",
                formula_or_cue="Self-Attention -> FFN -> Residual Stack",
                camera_mode="2d_ortho",
                camera_pitch_deg=0.0,
                camera_orbit_deg=0.0,
                duration_sec=4.5,
                aha_hold_sec=2.0,
                narration="镜头回拉，三维语义计算折叠回 Transformer 宏观架构框图。",
            ),
        ],
    ),
}


def validate_storyboard(spec: StoryboardSpec) -> list[str]:
    """Validate a StoryboardSpec against the Style Bible guardrails."""
    errors: list[str] = []
    if len(spec.beats) != 5:
        errors.append(f"Expected 5 acts, got {len(spec.beats)}")
    has_3d_elevation = any(b.camera_mode == "3d_perspective" and b.camera_pitch_deg >= 45.0 for b in spec.beats)
    if not has_3d_elevation:
        errors.append("Missing 2D->3D elevation beat (camera_mode='3d_perspective', pitch >= 45 deg).")
    for beat in spec.beats:
        if len(beat.headline) > 48:
            errors.append(f"{beat.act_id}: headline exceeds 48 chars (anti-pattern: wall-of-text).")
        if beat.aha_hold_sec < 1.0:
            errors.append(f"{beat.act_id}: aha_hold_sec < 1.0s (viewers need absorption pause).")
    return errors


def render_manim_script(spec: StoryboardSpec) -> str:
    """Generate a ready-to-render Manim Community Edition ThreeDScene Python script."""
    act1, act2, act3, act4, act5 = spec.beats
    return f'''"""Auto-generated Manim CE 3D Reference Scene ({spec.topic_key} — {spec.domain}).
Render with: manim -pqh {spec.topic_key}_scene.py AstraStyleReferenceScene
"""

from manim import *


class AstraStyleReferenceScene(ThreeDScene):
    def construct(self):
        self.camera.background_color = "{STYLE_TOKENS["canvas_bg"]}"

        # Act 1 — {act1.transition_code}
        title = Text("{act1.headline}", font_size=34, color="{STYLE_TOKENS["neutral_text"]}").to_edge(UP)
        cue1 = Text("{act1.formula_or_cue}", font_size=22, color="{STYLE_TOKENS["given_condition"]}").next_to(title, DOWN)
        self.add_fixed_in_frame_mobjects(title, cue1)
        self.play(FadeIn(title, shift=DOWN * 0.3), FadeIn(cue1))
        self.wait({act1.aha_hold_sec})

        # Act 2 — {act2.transition_code} (2D Orthographic Clarity)
        axes = ThreeDAxes(x_range=[-4, 4, 1], y_range=[-4, 4, 1], z_range=[-3, 3, 1])
        vec_given = Arrow3D(ORIGIN, [2.6, 1.4, 0.0], color="{STYLE_TOKENS["given_condition"]}")
        vec_target = Arrow3D(ORIGIN, [1.2, 2.5, 0.0], color="{STYLE_TOKENS["target_goal"]}")
        self.play(Create(axes), Create(vec_given), Create(vec_target), run_time=1.8)
        self.wait({act2.aha_hold_sec})

        # Act 3 — {act3.transition_code} (2D -> 3D Spatial Elevation + Projection Shadow)
        self.move_camera(phi={act3.camera_pitch_deg} * DEGREES, theta={act3.camera_orbit_deg} * DEGREES, run_time=2.2)
        vec_3d = Arrow3D(ORIGIN, [2.2, 1.6, 2.1], color="{STYLE_TOKENS["given_condition"]}")
        shadow = Arrow3D(ORIGIN, [2.2, 1.6, 0.0], color="{STYLE_TOKENS["muted_label"]}")
        drop_line = DashedLine([2.2, 1.6, 2.1], [2.2, 1.6, 0.0], color="{STYLE_TOKENS["insight_bridge"]}")
        self.play(Transform(vec_given, vec_3d), Create(shadow), Create(drop_line), run_time=1.8)
        self.begin_ambient_camera_rotation(rate=0.18)
        self.wait({act3.aha_hold_sec})

        # Act 4 — {act4.transition_code} (Multi-Path Bridge Highlight)
        bridge = Line([2.2, 1.6, 2.1], [1.2, 2.5, 0.0], color="{STYLE_TOKENS["insight_bridge"]}", stroke_width=6)
        self.play(Create(bridge), run_time=1.2)
        self.wait({act4.aha_hold_sec})

        # Act 5 — {act5.transition_code} (Macro Synthesis Zoom-Out)
        self.stop_ambient_camera_rotation()
        self.move_camera(phi=0 * DEGREES, theta=-90 * DEGREES, run_time=2.0)
        summary = Text("{act5.headline}", font_size=30, color="{STYLE_TOKENS["insight_bridge"]}").to_edge(DOWN)
        self.add_fixed_in_frame_mobjects(summary)
        self.play(FadeIn(summary))
        self.wait({act5.aha_hold_sec})
'''


def render_html_demo(spec: StoryboardSpec) -> str:
    """Generate a self-contained zero-dependency 3D HTML5 Canvas animation player."""
    spec_json = json.dumps(spec.to_dict(), ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Astra Style Reference Demo — {spec.title}</title>
<style>
  :root {{
    --bg: {STYLE_TOKENS["canvas_bg"]};
    --given: {STYLE_TOKENS["given_condition"]};
    --target: {STYLE_TOKENS["target_goal"]};
    --bridge: {STYLE_TOKENS["insight_bridge"]};
    --text: {STYLE_TOKENS["neutral_text"]};
    --muted: {STYLE_TOKENS["muted_label"]};
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    background: var(--bg); color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    display: flex; flex-direction: column; height: 100vh; overflow: hidden;
  }}
  header {{
    padding: 14px 24px; display: flex; justify-content: space-between; align-items: center;
    border-bottom: 1px solid #1E293B; background: rgba(11,16,32,0.92);
  }}
  .badge {{ font-size: 12px; padding: 4px 10px; border-radius: 999px; background: #1E293B; color: var(--given); }}
  main {{ flex: 1; position: relative; }}
  canvas {{ width: 100%; height: 100%; display: block; }}
  .hud {{
    position: absolute; left: 24px; top: 20px; max-width: 680px;
    background: rgba(15,23,42,0.82); border: 1px solid #334155; border-radius: 12px;
    padding: 16px 20px; backdrop-filter: blur(8px);
  }}
  .hud .code {{ font-size: 12px; color: var(--bridge); font-weight: 600; letter-spacing: 0.05em; }}
  .hud h2 {{ font-size: 20px; margin: 6px 0; }}
  .hud .cue {{ font-family: ui-monospace, SFMono-Regular, monospace; font-size: 13px; color: var(--target); margin-bottom: 6px; }}
  .hud p {{ font-size: 13px; color: var(--muted); line-height: 1.5; }}
  footer {{
    padding: 12px 24px; border-top: 1px solid #1E293B;
    display: flex; gap: 10px; align-items: center; flex-wrap: wrap;
  }}
  button {{
    background: #1E293B; color: var(--text); border: 1px solid #334155;
    padding: 7px 14px; border-radius: 8px; cursor: pointer; font-size: 13px;
  }}
  button.active {{ background: var(--given); color: #0B1020; border-color: var(--given); font-weight: 600; }}
</style>
</head>
<body>
<header>
  <div><strong>{spec.title}</strong> <span style="color:var(--muted);font-size:13px;margin-left:8px;">{spec.subtitle}</span></div>
  <span class="badge">{spec.domain} · 5-Act 3D Reference</span>
</header>
<main>
  <canvas id="stage"></canvas>
  <div class="hud">
    <div class="code" id="hud-code"></div>
    <h2 id="hud-title"></h2>
    <div class="cue" id="hud-cue"></div>
    <p id="hud-narration"></p>
  </div>
</main>
<footer id="controls"></footer>
<script>
const SPEC = {spec_json};
const canvas = document.getElementById("stage");
const ctx = canvas.getContext("2d");
let actIndex = 0, playing = true, lastTime = performance.now(), actElapsed = 0;
let curPitch = 0, curOrbit = 0;

function resize() {{
  canvas.width = canvas.clientWidth * devicePixelRatio;
  canvas.height = canvas.clientHeight * devicePixelRatio;
  ctx.setTransform(devicePixelRatio, 0, 0, devicePixelRatio, 0, 0);
}}
window.addEventListener("resize", resize);
resize();

const controls = document.getElementById("controls");
const playBtn = document.createElement("button");
playBtn.textContent = "Pause";
playBtn.onclick = () => {{ playing = !playing; playBtn.textContent = playing ? "Pause" : "Play"; }};
controls.appendChild(playBtn);

const actButtons = SPEC.beats.map((b, i) => {{
  const btn = document.createElement("button");
  btn.textContent = `Act ${{i+1}} · ${{b.transition_code.split(":")[0]}}`;
  btn.onclick = () => {{ actIndex = i; actElapsed = 0; updateHud(); }};
  controls.appendChild(btn);
  return btn;
}});

function updateHud() {{
  const b = SPEC.beats[actIndex];
  document.getElementById("hud-code").textContent = `${{b.transition_code}}  |  Camera: ${{b.camera_mode}}`;
  document.getElementById("hud-title").textContent = b.headline;
  document.getElementById("hud-cue").textContent = b.formula_or_cue;
  document.getElementById("hud-narration").textContent = b.narration;
  actButtons.forEach((btn, i) => btn.classList.toggle("active", i === actIndex));
}}
updateHud();

function project(x, y, z, pitchDeg, orbitDeg, w, h) {{
  const radP = pitchDeg * Math.PI / 180;
  const radO = orbitDeg * Math.PI / 180;
  const x1 = x * Math.cos(radO) - y * Math.sin(radO);
  const y1 = x * Math.sin(radO) + y * Math.cos(radO);
  const y2 = y1 * Math.cos(radP) - z * Math.sin(radP);
  const z2 = y1 * Math.sin(radP) + z * Math.cos(radP);
  const scale = 520 / (520 + z2 + 260);
  return [w / 2 + x1 * scale * 65, h * 0.58 - y2 * scale * 65];
}}

function drawLine3D(p1, p2, color, width = 2, dashed = false) {{
  const w = canvas.clientWidth, h = canvas.clientHeight;
  const [x1, y1] = project(p1[0], p1[1], p1[2], curPitch, curOrbit, w, h);
  const [x2, y2] = project(p2[0], p2[1], p2[2], curPitch, curOrbit, w, h);
  ctx.save();
  ctx.strokeStyle = color; ctx.lineWidth = width;
  if (dashed) ctx.setLineDash([6, 6]);
  ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
  ctx.restore();
}}

function frame(now) {{
  const dt = Math.min(0.05, (now - lastTime) / 1000);
  lastTime = now;
  const b = SPEC.beats[actIndex];
  if (playing) {{
    actElapsed += dt;
    if (actElapsed >= b.duration_sec) {{
      actElapsed = 0;
      actIndex = (actIndex + 1) % SPEC.beats.length;
      updateHud();
    }}
  }}
  const targetOrbit = b.camera_orbit_deg + (b.camera_mode === "3d_perspective" ? actElapsed * 8 : 0);
  curPitch += (b.camera_pitch_deg - curPitch) * Math.min(1, dt * 3.5);
  curOrbit += (targetOrbit - curOrbit) * Math.min(1, dt * 3.5);

  const w = canvas.clientWidth, h = canvas.clientHeight;
  ctx.fillStyle = SPEC.style_tokens.canvas_bg;
  ctx.fillRect(0, 0, w, h);

  // Base 2D/3D coordinate grid
  for (let i = -4; i <= 4; i++) {{
    drawLine3D([i, -4, 0], [i, 4, 0], "#1E293B", 1);
    drawLine3D([-4, i, 0], [4, i, 0], "#1E293B", 1);
  }}
  // Z-axis appears cleanly on 3D elevation
  const zLift = curPitch > 15 ? Math.min(1, (curPitch - 15) / 35) : 0;
  if (zLift > 0.02) {{
    drawLine3D([0, 0, 0], [0, 0, 3.2 * zLift], "#475569", 2);
  }}

  // Primary semantic objects: Given (blue), Target (amber), Projection Shadow & Bridge (emerald)
  const zVec = 2.4 * zLift;
  drawLine3D([0, 0, 0], [2.6, 1.5, zVec], SPEC.style_tokens.given_condition, 4);
  drawLine3D([0, 0, 0], [1.2, 2.8, 0], SPEC.style_tokens.target_goal, 4);
  if (zLift > 0.05) {{
    drawLine3D([0, 0, 0], [2.6, 1.5, 0], "#64748B", 2, true);
    drawLine3D([2.6, 1.5, zVec], [2.6, 1.5, 0], SPEC.style_tokens.insight_bridge, 2, true);
  }}
  if (actIndex >= 3) {{
    drawLine3D([2.6, 1.5, zVec], [1.2, 2.8, 0], SPEC.style_tokens.insight_bridge, 3);
  }}
  requestAnimationFrame(frame);
}}
requestAnimationFrame(frame);
</script>
</body>
</html>
"""


def run_self_tests() -> int:
    """Validate all built-in storyboard specs and code generators."""
    for key, spec in BUILTIN_SPECS.items():
        errors = validate_storyboard(spec)
        if errors:
            print(f"[FAIL] {key}: {errors}", file=sys.stderr)
            return 1
        manim_code = render_manim_script(spec)
        html_code = render_html_demo(spec)
        assert "class AstraStyleReferenceScene(ThreeDScene):" in manim_code
        assert "const SPEC =" in html_code
        print(f"[PASS] {key} ({spec.domain}): 5 acts validated, Manim + 3D HTML generated cleanly.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="ChatGPT 6.3 Astra 3D Style Replication Test Harness")
    parser.add_argument("--test", action="store_true", help="Run built-in style & generator validation tests.")
    parser.add_argument("--topic", choices=sorted(BUILTIN_SPECS.keys()), default="math_vector")
    parser.add_argument("--format", choices=["json", "manim", "html"], default="html")
    parser.add_argument("--out", help="Output file path (prints to stdout if omitted).")
    args = parser.parse_args()

    if args.test:
        return run_self_tests()

    spec = BUILTIN_SPECS[args.topic]
    errors = validate_storyboard(spec)
    if errors:
        print(f"Storyboard validation failed: {errors}", file=sys.stderr)
        return 1

    if args.format == "json":
        content = json.dumps(spec.to_dict(), ensure_ascii=False, indent=2) + "\n"
    elif args.format == "manim":
        content = render_manim_script(spec)
    else:
        content = render_html_demo(spec)

    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(content, encoding="utf-8")
        print(f"Generated {args.format} reference for '{args.topic}' -> {out_path}")
    else:
        print(content)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
