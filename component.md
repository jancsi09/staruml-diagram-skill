# Component Diagram

Two modes: **general** (user describes system) and **use-case-driven** (user provides structured spec).

## General Mode (no use case table)

When the user says "draw a component diagram for X" without a spec table, do NOT guess silently. Clarify first:

1. **Ask what level:** "是画高层子系统划分，还是画某个模块内部的组件？"
2. **If subsystems:** identify subsystems, their responsibilities, and interfaces between them.
3. **If internal components:** identify the UI, business logic, data access, and external integrations.

### Layout Patterns

| Architecture Style | Layout |
|-------------------|--------|
| Layered (UI→BL→DAL) | Horizontal rows, top to bottom: UI (y:50), Business (y:200), Data (y:350) |
| Service-oriented | Central orchestrator (x:460) calling satellite services (x:740+, stacked) |
| Subsystem decomposition | Grid layout, 3-4 columns, subsystems x-spaced ~300 |

### Interface Notation
- `UMLInterface` element attached to the providing component via `UMLInterfaceRealization`
- Consumer → interface: `UMLDependency` with `stereotype: "use"`
- Position the interface on the edge of the providing component

## Use-Case-Driven Mode (with spec table)

When the user provides a structured use case specification, derive components systematically:

**Step 1 — Actors:**
- Each participant → one `UMLActor` (x: 40, stacked every 120px on the left)
- If multiple actors (e.g. admin + reader), stack both

**Step 2 — UI Component:**
- The interface named in basic flow step 1 → one `UMLComponent` (x: 180, y: centered between actors)
- `documentation`: summarize the UI-facing steps (input fields, displays, buttons)

**Step 3 — Core Orchestrator:**
- One `UMLComponent` as the central service (x: 460) that orchestrates the main flow
- `documentation`: reference basic flow steps it covers + any overarching business rules

**Step 4 — Extract components from each use case section:**

| Use Case Section | Maps To | Example |
|------------------|---------|---------|
| Extension flows (A-1, A-2, ...) | One component per distinct extension | A-1 "ISBN exists" → ISBN校验组件 |
| Data requirements (D-1, D-2, ...) | Data/persistence components | D-1 "Book info" → 图书信息数据库 |
| Business rules (B-1, B-2, ...) | Logic/calculation components | B-1 "Fine by day" → 罚款计算组件 |
| Pre/post conditions | Validation or state-mutation components | "Book must be borrowable" → 馆藏状态服务 |

**Step 5 — Positioning:**
- Actors: x ~40, left edge
- UI: x ~180, center-left
- Core service: x ~460, center
- Called service components: x ~740, right column, stacked every 110px
- Shared/reused components: x ~280-460, bottom rows (y: 280+)
- `width`: 200, `height`: 80 (shorter if doc is brief)

**Step 6 — Relationships:**
- Actor → UI: `UMLAssociation` (no stereotype)
- UI → Core service: `UMLDependency` with `stereotype: "use"`
- Core service → every called component: `UMLDependency` with `stereotype: "use"`, `name` describing the call purpose
- If a component is shared across use case diagrams, keep its `name` identical so diagrams can coexist in the same project

**Step 7 — Reuse across diagrams:**
- Before creating a new component, check if it already exists in a prior diagram
- Same component name = same system element → consistent naming across UC-BM-001, UC-BM-002, UC-LM-001, etc.
