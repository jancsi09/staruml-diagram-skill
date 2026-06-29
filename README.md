# StarUML Diagram Skill for Claude Code

Generate diagram.json files for the External Diagram Loader StarUML extension. Describe your diagram in natural language and get a ready-to-import JSON file.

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

### 1. Install the Skill

```bash
# Clone this repo into Claude Code's skills directory
git clone https://github.com/jancsi09/staruml-diagram-skill.git ~/.claude/skills/staruml-diagram
```

### 2. Install the StarUML Extension

The extension is included in this repo under `extension/`. Copy it to StarUML's extensions directory:

**Windows:**
```powershell
xcopy /E extension\staruml.external-loader "%APPDATA%\StarUML\extensions\user\staruml.external-loader\"
```

**macOS:**
```bash
cp -r extension/staruml.external-loader ~/Library/Application\ Support/StarUML/extensions/user/
```

**Linux:**
```bash
cp -r extension/staruml.external-loader ~/.config/StarUML/extensions/user/
```

Then **restart StarUML**. You should see **File → Import → External Diagram (JSON)...** in the menu.

> ⚠️ This is a one-time setup. The extension persists across sessions and skill updates.

## Usage

In Claude Code, just ask:

> "Draw a UML class diagram for a library management system"

> "Draw a sequence diagram for user login flow"

> "Draw a state diagram for an order lifecycle"

Claude will generate a `.diagram.json` file on your Desktop.

### Import into StarUML

1. Open StarUML
2. **File → Import → External Diagram (JSON)...**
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
| `extension/` | StarUML extension (one-time install into StarUML's extensions directory) |

## Key Design Decisions

- **No `stereotype` in elements** — Users add `<<boundary>>`, `<<controller>>` etc. in StarUML themselves
- **No `+` `-` `#` `~` visibility prefixes** in attributes/operations — avoids duplicate display with StarUML's visibility settings
- **Every element must have a non-empty `name`** — Required by External Diagram Loader's element lookup map

## License

MIT
