# Sequence & Communication Diagrams

## Sequence Diagram

```json
{
  "diagramType": "UMLSequenceDiagram",
  "diagramName": "<title>",
  "lifelines": [{ "name": "<name>", "x": <x>, "y": 10 }],
  "messages": [
    { "label": "<text>", "from": "<src>", "to": "<dst>", "y": <y>, "messageSort": "synchCall" }
  ],
  "fragments": [
    { "operator": "alt", "x": <x>, "y": <y>, "width": <w>, "height": <h>, "label": "<text>" }
  ]
}
```

### Message Fields

| Field | Description |
|-------|-------------|
| `label` | Message text |
| `messageSort` | `"synchCall"` (solid arrow, default), `"reply"` (dashed return), `"asynchCall"` (open arrowhead) |
| `sequenceNumber` | Manual sequence number, overrides auto-numbering |
| `arguments` | Method arguments shown beside the message |
| `guard` | Condition guard, e.g. `"[x > 0]"` |

### Special Message Types
- Self-call: `"from"` and `"to"` set to the same lifeline
- Found message (from outside): only `"to"`, omit `"from"`
- Lost message (to outside): only `"from"`, omit `"to"`

### Positioning
- Lifelines: x starts 30, spacing ~220
- Messages: y starts 70, +45-60 each
- Fragments: x = leftmost lifeline - 30, width covers all scoped lifelines

### Fragment operators
`"alt"`, `"opt"`, `"loop"`, `"break"`, `"par"`, `"critical"`, `"assert"`, `"strict"`, `"seq"`, `"ignore"`, `"consider"`, `"neg"`

## Communication Diagram
- Same JSON schema as sequence but `diagramType: "UMLCommunicationDiagram"`
- Keep message Y values tiny: start at 2, increment by 3 (2, 5, 8, 11, ...)
- **NO sequence numbers in labels** — StarUML auto-numbers communication messages
- Concurrent messages (same y): they'll get auto-lettered (a, b, ...)
- Lifelines: two-row layout (y: 10 for row 1, y: 180 for row 2)
