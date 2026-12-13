# Style Bible (Case #01): Macro-Conceptual & 3D Spatial Teaching Grammar

> **Target Consumer**: ChatGPT 6.3 Astra (Animation & Visual Storytelling Actor)  
> **Reference Creator**: Bilibili UP主「分析师凯子巨人」(UID: `1734625176`, 33-video corpus)  
> **Transfer Scope**: **Domain-Agnostic** — Originally distilled from High School Mathematics (Vectors, Functions, Trigonometry, Calculus, Problem-Solving Models), abstracted for **any knowledge module** (Physics, CS/AI, Economics, Biology, System Architecture, Product Strategy).

---

## 1. Pedagogical DNA & Core Philosophy

This creator's signature appeal comes from **replacing rote memorization with structural, high-altitude intuition**:

1. **Cognitive Tree over Knowledge Fragments (学科认知树 > 知识碎片)**  
   Never introduce isolated formulas or rules in a vacuum. Always anchor a new concept on a visible **parent node** in a larger map before zooming in.
2. **Multi-Path Parallel Analysis (多路并进分析法)**  
   Instead of presenting a magical linear solution, split the canvas to show **Forward Exploration (from Given)** and **Backward Decomposition (from Goal)** converging onto a shared bridge.
3. **Dimension Reduction & Anticipatory Simulation (思路降维 & 超前模拟运算)**  
   Before executing messy algebraic/procedural steps, visually *simulate* the structural path at a higher abstraction level so the viewer sees *why* the path works before computing.
4. **High-Altitude Macro Framing (宏观视角)**  
   Every lesson opens by reframing a dreaded topic ("Functions", "Vectors", "Derivatives") as a simple, unified mechanism.

---

## 2. Concept Transition Grammar (概念切换语法)

Astra MUST maintain **visual continuity** across every conceptual shift — never hard-cut between unrelated slides:

| Transition Pattern | Trigger Cue | Visual Bridge | Camera Move | Beat Duration |
| :--- | :--- | :--- | :--- | :---: |
| **T1: Chaos → Structure** | Naming the learner's pain point ("too many formulas / no idea where to start") | Scattered floating cards/symbols snap magnetically into a glowing **Cognitive Tree** | Pull back (`zoom 1.0 → 0.72`) to reveal whole graph | `4–6s` |
| **T2: Symbol → Geometry** | Introducing a formal definition or equation | Algebraic terms morph color-by-color into geometric primitives (arrows, lengths, angles, curves) | Smooth pan + subtle `15°` tilt | `5–7s` |
| **T3: 2D Flat → 3D Space** | Showing why flat manipulation gets stuck, or unifying two perspectives | Flat 2D plane tilts (`pitch 0° → 58°`), extruding a Z-axis / manifold / volumetric projection | **Orthographic → Perspective** smooth camera orbit (`35°` arc) | `6–8s` |
| **T4: Single Track → Multi-Path** | Solving a hard problem or comparing architectures | Canvas bifurcates into **Left (Given Conditions)** & **Right (Target Goal)**; glowing rays connect matching invariants | Subtle zoom-in (`1.0 → 1.12`) on the meeting node | `6–8s` |
| **T5: Micro → Macro Synthesis** | Concluding a module or theorem | 3D detail collapses cleanly into a compact icon badge that docks back into the overarching Cognitive Tree | Pull back + slow settle | `4–5s` |

---

## 3. 2D → 3D Spatialization Rules (3D 化设计准则)

3D must **carry conceptual meaning**, never serve as mere decoration:

- **Elevation Rule**: Start every concept in **2D orthographic clarity** (zero visual clutter). Elevate to **3D perspective** ONLY at the exact moment a hidden degree of freedom, projection, or relationship is revealed.
- **Shadow / Projection Anchor**: Whenever a 3D object (vector, surface, trajectory, embedding cluster) floats in space, always cast a crisp **2D projection shadow** onto the base grid so viewers connect the 3D intuition back to familiar 2D equations.
- **Controlled Camera Envelope**:
  - Orbit angular velocity: `8°–15° / sec` (calm, authoritative, never dizzying).
  - Always hold `1.5–2.5s` on a clean frame after a key transformation ("Aha!" absorption window).
  - Never rotate the camera while text annotations are actively animating in.

---

## 4. Visual & Motion Design Tokens

```json
{
  "canvas": {
    "background": "#0B1020",
    "grid_primary": "#1E293B",
    "grid_accent": "#334155",
    "aspect_ratio": "16:9",
    "fps": 60
  },
  "semantic_palette": {
    "given_condition": "#38BDF8",
    "target_goal": "#F59E0B",
    "insight_bridge": "#10B981",
    "misconception_warning": "#F43F5E",
    "neutral_text": "#F8FAFC",
    "muted_label": "#94A3B8"
  },
  "motion": {
    "easing_primary": "cubic-bezier(0.22, 1, 0.36, 1)",
    "morph_duration_sec": 1.2,
    "aha_hold_sec": 2.0,
    "progressive_reveal": true
  }
}
```

---

## 5. Cross-Domain Transfer Matrix (Not Limited to Math!)

Use the exact same 5-Act grammar and 2D→3D transitions across any subject:

| Domain / Module | Act 2 (Flat 2D Pain Point) | Act 3 (2D → 3D Spatialization) | Act 4 (Multi-Path Bridge) |
| :--- | :--- | :--- | :--- |
| **Mathematics** *(Vector / Function)* | Scattered dot-product & coordinate formulas | 2D axes tilt into 3D space; vector projection shadow reveals $\vec{a}\cdot\vec{b}$ as geometric alignment | Left: algebraic coordinates ⇄ Right: geometric projection meet at invariance |
| **CS / AI** *(Transformer Attention)* | Dense $QK^T/\sqrt{d_k}$ matrix table | Tokens lift into 3D semantic embedding space; attention weights become glowing 3D bridges | Left: Query intent ⇄ Right: Key-Value memory converge on context vector |
| **Physics** *(Electromagnetism / Waves)* | 1D sine wave equation on paper | Plane tilts to 3D orthogonal $\vec{E}$ and $\vec{B}$ fields propagating along Z-axis | Left: Maxwell differential form ⇄ Right: physical flux visualization |
| **Economics / Finance** *(Option Pricing / Supply-Demand)* | Static 2D price-quantity curve | Extrude Time/Volatility as Z-axis to form a 3D payoff / volatility surface | Left: Market constraints ⇄ Right: Equilibrium optimization |
| **Systems Engineering** *(Distributed Consensus)* | Flat sequence diagram of messages | Nodes lift into 3D state-time lattice showing quorum slices & fault tolerance | Left: Safety invariants ⇄ Right: Liveness paths |

---

## 6. Anti-Patterns (Strict Guardrails for Astra)

- **NO wall-of-text slides**: Max 1 short headline + 1 formula/cue per beat; let motion carry the explanation.
- **NO unjustified 3D spin**: Every camera tilt or orbit must reveal a new axis, projection, or causal link.
- **NO color noise**: Stick strictly to the 4 semantic roles (`given`, `target`, `bridge`, `warning`).
- **NO sudden hard cuts**: Always carry at least one persistent anchor object from Act $N$ into Act $N+1$.
