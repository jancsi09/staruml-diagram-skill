# Generic Diagrams (Class, UseCase, Package, Deployment, Object, Activity, State)

## Class Diagram

### Layout
- Grid: 3 per row, spacing ~290×300
- `width`: 180-220, `height`: 80 + 25×attrs + 25×ops
- Inheritance: parent above/left of child
- ECB pattern: boundary (top) → controller (below) → service (left/below) → storage/db (right) → entity (bottom)

### Relationships — use the right type, not all `UMLAssociation`

| 关系强度 | 类型 | 线条 | 何时用 |
|---------|------|------|--------|
| 结构持有 | `UMLAssociation` | 实线 | A 持有 B 的引用（如字段注入） |
| 临时使用 | `UMLDependency` | 虚线箭头 | A 仅在方法中用到 B（参数/返回值/局部变量） |
| 继承 | `UMLGeneralization` | 空心三角 | A 是 B 的子类 |
| 实现 | `UMLInterfaceRealization` | 虚线三角 | A 实现接口 B |

典型 ECB 关系：
- **UI → Controller**: `UMLDependency`（UI 调用 Controller，不持有引用）
- **Controller → Service**: `UMLAssociation`（Controller 注入/持有 Service）
- **Service → Storage/DB**: `UMLAssociation`（Service 持有数据层引用）
- **Service → Entity**: `UMLDependency`（Service 使用 Entity 作为数据载体）

### Stereotypes
- **不要加** `<<boundary>>` `<<controller>>` `<<entity>>` 等构造型
- 用户会在 StarUML 中自己加

### Attributes & Operations
- **不要写 `+` `-` `#` `~` 前缀** — `"name: String"` ✓  `"-name: String"` ✗
- 否则和 StarUML 的 visibility 设置重复显示

## Use Case Diagram
- `UMLActor` LEFT (x: 30-80), stacked every 100px
- `UMLUseCase` CENTER (x: 300-500), grid layout
- `UMLSubsystem` bounding box around use cases

## Object Diagram
- **CRITICAL:** `UMLObjectDiagram` diagram type is broken — use `UMLClassDiagram` instead
- **CRITICAL:** `UMLObject` and `UMLInstanceSpecification` element types do NOT render — use `UMLClass` instead
- Element naming: `"instanceName: ClassName"` (e.g., `"reader1: Reader"`)
- **NO `stereotype`** — adds unwanted `<<instance>>` that can't be deleted
- Attributes use `"slot = value"` format (e.g., `"cardNumber = R001"`) to show instance slot values
- Relationships: `UMLAssociation` works normally

## Activity Diagram
- `UMLInitialNode`: 20×20 — MUST have non-empty `name`
- `UMLActivityFinalNode`: 20×20 (NOT `UMLFinalNode`!) — MUST have non-empty `name`
- `UMLAction`: 140-180 × 50
- `UMLDecisionNode`/`UMLMergeNode`: diamond, 50×50 or 80×50 — MUST have non-empty `name`
- `UMLForkNode`/`UMLJoinNode`: horizontal bar, 20×40 — parallel fork/join
- `UMLControlFlow` edges:
  - `name` — plain label (e.g. `"输入账号、密码"`)
  - `guard` — guard condition, do NOT write `[]` brackets (e.g. `"无效"` → StarUML displays `[无效]`)
- **Decision→Decision direct connection not supported** — user must manually connect in StarUML
- Fork→Decision and Decision→Join connections work normally
- All nodes (including Initial/Final/Decision/Merge/Fork/Join) MUST have non-empty `name`

## State Diagram

### Element Types
- `diagramType`: `UMLStatechartDiagram` (NOT `UMLStateMachineDiagram`!)
- Initial pseudostate: `UMLPseudostate` — filled circle, **20×20**
- Terminal: `UMLFinalState` — bullseye, **26×26**
- State: `UMLState` — StarUML auto-sizes based on name length; set approximate `width`/`height` (e.g. 90~160 × 50~85) but don't force exact fit
- Transition: `UMLTransition` with `from`/`to`/`name`

### CRITICAL Rules
- **Every element MUST have non-empty `name`** — including pseudostate and final state
- **State names are plain text only** — do NOT embed `entry /`, `exit /`, `do /` activities in the name field
- **Transition labels are plain text** — do NOT number them (`"确认上传"` not `"1. 确认上传"`)

### Layout
- Use a **hub state** (e.g. `就绪`) that all operations branch from
- Branches radiate: upload on one side, delete on another, download on a third
- Three operations follow the same pattern: `就绪 → 待X → 已X → 终结`
- Bidirectional transitions WILL overlap — user adjusts bend points manually
