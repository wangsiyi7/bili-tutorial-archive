# Cross-Model Style Distillation Pipeline: Gemini → ChatGPT 6.3 Astra

This document defines the **two-stage cross-model workflow** for turning any high-craft educational creator's videos into a reusable, domain-agnostic **3D Concept-Transition & Animation Reference** for **ChatGPT 6.3 Astra**.

```mermaid
flowchart LR
    A["Creator Video + Transcript<br/>(Any Subject / Domain)"] --> B["Stage 1: Gemini Multimodal<br/>Deep Video Understanding"]
    B --> C["STYLE_BIBLE.md<br/>(Visual Grammar + Transitions + 3D Rules)"]
    C --> D["Stage 2: ChatGPT 6.3 Astra<br/>Test Script Replication & New Creation"]
    D --> E["3D Concept Animation<br/>(Math / Physics / CS / Finance / Any Module)"]
```

---

## Stage 1 — Instruction for Gemini (Multimodal Video Understanding → Style Bible)

Copy and send the prompt below to **Gemini** (in NotebookLM or Gemini Multimodal with the creator's video / transcript loaded):

```markdown
You are a Senior Motion Design Director and Pedagogical Architect.
Analyze the provided creator video(s) and transcript(s) deeply, and produce a structured **Style Learning Material (`STYLE_BIBLE.md`)** specifically engineered for **ChatGPT 6.3 Astra** to use as an animation & storytelling reference.

Do NOT merely summarize the video's subject facts. Distill the **transferable teaching grammar, conceptual transitions, 2D-to-3D spatialization techniques, and motion design rules** so they can be replicated across ANY domain (mathematics, physics, computer science, finance, biology, systems architecture, etc.).

Output strictly in the following 6 sections:

### 1. Pedagogical DNA & Narrative Arc
- Opening hook pattern (how cognitive friction / pain points are framed in the first 30–60s).
- Macro-to-Micro progression (how the creator zooms out to a "cognitive tree" before zooming into details).
- Reasoning cadence (e.g. single-thread vs. multi-path branching, dimension reduction, anticipation before calculation).

### 2. Concept Transition Grammar (概念切换语法)
- List 4–6 repeatable transition patterns (e.g., *Symbol → Geometric Object*, *Fragmented Formula → Connected Graph*, *Flat Constraint → 3D State Space*, *Intuition → Formal Proof*).
- For each transition, specify: **Trigger Cue**, **Visual Bridge**, **Camera Move**, and **Pacing (seconds)**.

### 3. 2D → 3D Spatialization Rules (平面概念 3D 化法则)
- How abstract relationships are elevated into 3D space (axes, planes, vectors, manifolds, layered nodes, projections).
- Camera choreography rules (orthographic vs. perspective switch, orbit speed, zoom-in on invariant, pullback for synthesis).

### 4. Motion, Typography & Color Semantics
- Canvas & lighting palette (background tone, primary semantic colors for *Given*, *Target*, *Bridge/Insight*, *Warning/Misconception*).
- Animation primitives (progressive draw, morph/transform, highlight pulse, split-screen comparison, pause-and-emphasize beats).
- Pacing rules (beat duration, hold time after an "Aha!" reveal).

### 5. Reusable 5-Act Storyboard Blueprint (JSON-ready)
- Provide a generic 5-Act beat template (`act_1_hook`, `act_2_flat_problem`, `act_3_3d_elevation`, `act_4_multipath_reasoning`, `act_5_synthesis_zoomout`) that Astra can instantiate for any new topic.

### 6. Anti-Patterns (What NOT to Do)
- Explicit visual & pedagogical mistakes that would break this creator's signature style (e.g., wall-of-text slides, abrupt cuts without geometric continuity, decorative 3D that carries no conceptual meaning).
```

---

## Stage 2 — Instruction for ChatGPT 6.3 Astra (Style Replication & Cross-Domain Generation)

Once Gemini outputs the Style Bible (or using our built-in Reference Case #01 at [`style-reference/kaizi_math_style_bible.md`](../style-reference/kaizi_math_style_bible.md)), feed it together with [`examples/astra_style_test.py`](../examples/astra_style_test.py) to **ChatGPT 6.3 Astra**:

1. **First, run & replicate the test script** (`examples/astra_style_test.py`) to verify Astra has internalized the 5-Act concept transition, 2D→3D spatialization, and motion timing rules.
2. **Then, transfer the exact same visual & narrative grammar** to any new module requested by the user (Math, Physics, CS/AI, Economics, Engineering, etc.).
