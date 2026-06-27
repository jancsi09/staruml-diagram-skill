# StarUML Diagram Skill for Claude Code

Generate diagram.json files for the [External Diagram Loader](https://github.com/niklauslee/staruml-external-diagram-loader) StarUML extension. Describe your diagram in natural language and get a ready-to-import JSON file.

## Supported Diagrams

| Diagram Type | Status |
|-------------|--------|
| `UMLClassDiagram` | ✅ Tested |
| `UMLSequenceDiagram` | ✅ Tested |
| `UMLUseCaseDiagram` | ✅ Tested |
| `UMLComponentDiagram` | ✅ Tested |
| `UMLDeploymentDiagram` | ✅ Tested |
| `UMLPackageDiagram` | ✅ Tested |
| `UMLActivityDiagram` | ✅ Tested |
| `UMLCommunicationDiagram` | ✅ Tested |
| `UMLStatechartDiagram` | ✅ Tested |
| `UMLObjectDiagram` | ⚠️ Use `UMLClassDiagram` |

## Installation

### Prerequisites

1. [Claude Code](https://claude.ai/code) installed
2. [StarUML](https://staruml.io/) with the [External Diagram Loader](https://github.com/niklauslee/staruml-external-diagram-loader) extension

### Install the Skill

```bash
# Clone this repo into Claude Code's skills directory
git clone https://github.com/YOUR_USERNAME/staruml-diagram-skill.git ~/.claude/skills/staruml-diagram
```

Or manually:
```bash
mkdir -p ~/.claude/skills/staruml-diagram
cp SKILL.md sequence.md component.md generic.md extract_mdj.py ~/.claude/skills/staruml-diagram/
```

## Usage

In Claude Code, just ask:

> "Draw a UML class diagram for a library management system"

> "Draw a sequence diagram for user login flow"

> "Draw a state diagram for an order lifecycle"

Claude will generate a `.diagram.json` file on your Desktop.

### Import into StarUML

1. Open StarUML
2. **Tools → Import External Diagram**
3. Select the generated `.diagram.json` file

### Sync from .mdj

After editing in StarUML, compare your `.mdj` against the generated JSON:

```bash
python extract_mdj.py project.mdj                  # list all diagrams
python extract_mdj.py project.mdj --diagram "Main" # dump one diagram
```

## Files

| File | Purpose |
|------|---------|
| `SKILL.md` | Main skill definition: workflows, element types, relationship types, JSON schemas |
| `sequence.md` | Sequence & Communication diagram layout rules |
| `component.md` | Component diagram rules (general + use-case-driven modes) |
| `generic.md` | Class, UseCase, Package, Deployment, Object, Activity, State diagrams |
| `extract_mdj.py` | Python script to extract diagram data from StarUML `.mdj` files |

## Key Design Decisions

- **No `stereotype` in elements** — Users add `<<boundary>>`, `<<controller>>` etc. in StarUML themselves
- **No `+` `-` `#` `~` visibility prefixes** in attributes/operations — avoids duplicate display with StarUML's visibility settings
- **Every element must have a non-empty `name`** — Required by External Diagram Loader's element lookup map

## License

MIT
