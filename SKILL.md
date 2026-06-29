---
name: staruml-diagram
description: Generate diagram.json files for the External Diagram Loader StarUML extension. Use when user asks to draw UML diagrams with StarUML — class, sequence, use case, state, communication, component, deployment, package, object, activity diagrams.
---

# StarUML Diagram (External Diagram Loader)

## Prerequisite

**First-time setup:** Copy `extension/staruml.external-loader/` into StarUML's extensions directory and restart StarUML. See [README.md](README.md#2-install-the-staruml-extension) for OS-specific paths. Once installed, **File → Import → External Diagram (JSON)...** appears in the menu — this is a one-time install.

## Workflow

1. Understand diagram type and content from user
2. Read the sub-file for that diagram type (see routing table below)
3. Generate JSON with positioned elements and relationships
4. Write to `~/Desktop/<name>.json` or `<name>.diagram.json`
5. User: StarUML → File → Import → External Diagram (JSON)... → select file

## Verified Diagram Types

| `diagramType` | Status |
|------|--------|
| `UMLClassDiagram` | Tested |
| `UMLSequenceDiagram` | Tested |
| `UMLUseCaseDiagram` | Tested |
| `UMLComponentDiagram` | Tested |
| `UMLDeploymentDiagram` | Tested |
| `UMLPackageDiagram` | Tested |
| `UMLObjectDiagram` | NOT supported — use `UMLClassDiagram` |
| `UMLActivityDiagram` | Tested |
| `UMLCommunicationDiagram` | Tested |
| `UMLStatechartDiagram` | Tested |

## Routing Table

**Before generating, Read the corresponding sub-file:**

| Diagram type | Read this file |
|-------------|----------------|
| `UMLSequenceDiagram` / `UMLCommunicationDiagram` | `sequence.md` |
| `UMLComponentDiagram` | `component.md` |
| All others (Class, UseCase, Package, Deployment, Object, Activity, State) | `generic.md` |

Sub-files contain layout rules and type-specific notes. Shared rules are below.

## CRITICAL: Element Naming Rule

**Every element MUST have a non-empty `name`.** The extension code uses `if (el.name) elementMap[el.name]` — elements with empty `name` are NOT added to the lookup map and cannot be referenced in relationships. This includes pseudostates, final states, initial nodes, etc.

## Shared JSON Schemas

### Top-Level Structure

```json
{
  "diagramType": "<from verified list>",
  "diagramName": "<title>",
  "elements": [ /* ... */ ],
  "relationships": [ /* ... */ ]
}
```

### Element Object

```json
{
  "type": "<StarUML ID>",
  "name": "<unique name>",
  "x": 100, "y": 100,
  "width": 200, "height": 100,
  "isAbstract": false,
  "isLeaf": false,
  "documentation": "...",
  "attributes": ["name: Type"],
  "operations": ["method(): ReturnType"],
  "literals": ["VALUE"]
}
```

**不要加 `stereotype`** — 用户会在 StarUML 中自己加 `<<boundary>>` `<<controller>>` 等。
**属性和操作不要写 `+` `-` `#` `~` 前缀** — 例如 `"name: String"` 而不是 `"-name: String"`，否则 StarUML 里可能和 visibility 设置重复显示。

### Element Types

| `type` | Used in |
|--------|---------|
| `UMLClass` | Class, Package, Component, Object diagrams (objects: `name: "obj: Class"`) |
| `UMLInterface` | Class, Component diagrams |
| `UMLEnumeration` | Class diagrams (+ `literals`) |
| `UMLActor` | Use Case diagrams |
| `UMLUseCase` | Use Case diagrams |
| `UMLSubsystem` | Use Case (system boundary) |
| `UMLComponent` | Component, Deployment diagrams |
| `UMLNode` | Deployment diagrams |
| `UMLArtifact` | Deployment diagrams |
| `UMLPackage` | Package diagrams |
| `UMLAction` | Activity diagrams |
| `UMLInitialNode` | Activity diagrams |
| `UMLActivityFinalNode` | Activity diagrams (NOT `UMLFinalNode`!) |
| `UMLDecisionNode` | Activity diagrams |
| `UMLMergeNode` | Activity diagrams |
| `UMLForkNode` | Activity diagrams (parallel fork bar) |
| `UMLJoinNode` | Activity diagrams (parallel join bar) |
| `UMLPseudostate` | State diagrams (initial node) |
| `UMLFinalState` | State diagrams (terminal node) |
| `UMLState` | State diagrams |

### Relationship Types

```json
{ "type": "<type>", "from": "<name>", "to": "<name>", "name": "label", "stereotype": "..." }
```

| `type` | Appearance |
|--------|-----------|
| `UMLAssociation` | Solid line |
| `UMLGeneralization` | Hollow triangle |
| `UMLInterfaceRealization` | Dotted hollow triangle |
| `UMLDependency` | Dashed arrow |
| `UMLInclude` | Dashed <<include>> |
| `UMLExtend` | Dashed <<extend>> |
| `UMLControlFlow` | Activity edge |
| `UMLTransition` | State transition |

**`from`/`to` MUST match element `name` exactly** and BOTH elements must have non-empty names.

## Syncing from .mdj

When the user says they edited the `.mdj` file in StarUML and wants to compare/sync `.diagram.json`:

```
python extract_mdj.py <file.mdj>                              # list all diagrams
python extract_mdj.py <file.mdj> --diagram <name>              # dump one diagram
python extract_mdj.py <file.mdj> --diff <name> --json <x.json> # diff .mdj vs .diagram.json
```

`--diff` compares the StarUML-edited `.mdj` against the generated `.diagram.json` and reports:
missing/extra elements, type mismatches, position errors, missing/extra relationships,
relationship type errors, and label errors.

`--diagram` dumps element names, types, positions, and relationships — compare manually against the corresponding `.diagram.json`.

## Anti-Patterns (DO NOT)

- Stacked at (0,0) → always set `x, y, width, height`
- `.mdj` extension → use `.json` or `.diagram.json`
