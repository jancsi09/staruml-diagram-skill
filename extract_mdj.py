"""
Extract diagram data from StarUML .mdj files.
Usage: python extract_mdj.py <mdj_file> [--diagram <name>]
  Without --diagram: lists all diagrams with element counts.
  With --diagram: dumps a specific diagram's elements and relationships.
"""
import json, sys, os


def main():
    if len(sys.argv) < 2:
        print("Usage: python extract_mdj.py <file.mdj> [--diagram <name>]")
        sys.exit(1)

    mdj_path = sys.argv[1]
    with open(mdj_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Build global id -> element index
    id_map = {}

    def index_by_id(obj):
        if isinstance(obj, dict):
            tid = obj.get('_id')
            if tid:
                id_map[tid] = obj
            for k, v in obj.items():
                if k == '_parent':
                    continue
                index_by_id(v)
        elif isinstance(obj, list):
            for item in obj:
                index_by_id(item)

    index_by_id(data)

    def resolve_name(ref):
        if not ref:
            return '?'
        obj = id_map.get(ref)
        return obj.get('name', ref[:20]) if obj else ref[:20]

    def get_label_text(view, label_key):
        ref = view.get(label_key, {}).get('$ref', '')
        lv = id_map.get(ref, {})
        return lv.get('text', '')

    # Find all diagrams
    def find_diagrams(obj, results=None):
        if results is None:
            results = []
        if isinstance(obj, dict):
            t = obj.get('_type', '')
            name = obj.get('name', '')
            if 'Diagram' in t:
                results.append({'type': t, 'name': name, 'obj': obj})
            for k, v in obj.items():
                if k == '_parent':
                    continue
                find_diagrams(v, results)
        elif isinstance(obj, list):
            for item in obj:
                find_diagrams(item, results)
        return results

    diagrams = find_diagrams(data)

    # Handle --diagram flag
    target = None
    if '--diagram' in sys.argv:
        idx = sys.argv.index('--diagram')
        if idx + 1 < len(sys.argv):
            target = sys.argv[idx + 1]

    if target is None:
        # List all diagrams
        for d in diagrams:
            if d['name'] == 'Main':
                continue
            views = d['obj'].get('ownedViews', [])
            print(f'{d["type"]:30s} | {d["name"]:40s} | {len(views)} views')
        return

    # Dump specific diagram
    for d in diagrams:
        if d['name'] != target:
            continue

        print(f'=== {d["name"]} ({d["type"]}) ===\n')
        views = d['obj'].get('ownedViews', [])

        # Separate views into nodes and edges
        nodes = []
        edges = []

        for v in views:
            vt = v.get('_type', '')
            model_ref = v.get('model', {}).get('$ref', '')
            model_name = resolve_name(model_ref)

            # Sequence diagram special handling
            if 'MessageView' in vt:
                text = get_label_text(v, 'nameLabel')
                sort = id_map.get(model_ref, {}).get('messageSort', 'synchCall')
                head_ref = v.get('head', {}).get('$ref', '')
                tail_ref = v.get('tail', {}).get('$ref', '')
                h = id_map.get(head_ref, {})
                t = id_map.get(tail_ref, {})
                h_name = resolve_name(h.get('model', {}).get('$ref', ''))
                t_name = resolve_name(t.get('model', {}).get('$ref', ''))
                edges.append({
                    'type': vt, 'from': t_name, 'to': h_name,
                    'label': text, 'sort': sort
                })
            elif 'LifelineView' in vt:
                nodes.append({
                    'type': vt, 'name': model_name,
                    'x': v.get('left'), 'y': v.get('top')
                })
            elif 'CombinedFragmentView' in vt:
                frag_op = id_map.get(model_ref, {}).get('interactionOperator', '')
                frag_label = get_label_text(v, 'nameLabel')
                nodes.append({
                    'type': vt, 'operator': frag_op, 'label': frag_label,
                    'x': v.get('left'), 'y': v.get('top'),
                    'w': v.get('width'), 'h': v.get('height')
                })
            # Activity / State / Generic edge types
            elif any(x in vt for x in ['FlowView', 'TransitionView', 'AssociationView',
                                         'GeneralizationView', 'DependencyView',
                                         'IncludeView', 'ExtendView', 'ConnectorView']):
                head_ref = v.get('head', {}).get('$ref', '')
                tail_ref = v.get('tail', {}).get('$ref', '')
                h = id_map.get(head_ref, {})
                t = id_map.get(tail_ref, {})
                h_name = resolve_name(h.get('model', {}).get('$ref', ''))
                t_name = resolve_name(t.get('model', {}).get('$ref', ''))
                label = v.get('name', '')
                # For state transitions, label is in nameLabel subview
                if 'Transition' in vt:
                    name_label = get_label_text(v, 'nameLabel')
                    guard_label = get_label_text(v, 'guardLabel')
                    if name_label:
                        label = name_label
                    if guard_label:
                        label = f'[{guard_label}] {label}'
                edges.append({
                    'type': vt, 'from': t_name, 'to': h_name,
                    'label': label
                })
            # Node types
            elif 'View' in vt:
                nodes.append({
                    'type': vt, 'name': model_name,
                    'x': v.get('left'), 'y': v.get('top'),
                    'w': v.get('width'), 'h': v.get('height')
                })

        # Print nodes
        print('[Nodes]')
        for n in nodes:
            print(f'  {n["type"]:30s} name="{n["name"]}" pos=({n.get("x","?")},{n.get("y","?")}) '
                  f'size=({n.get("w","?")},{n.get("h","?")})')

        # Print edges
        print('\n[Relationships]')
        for e in edges:
            label = e.get('label', '')
            print(f'  {e["type"]:30s} "{e["from"]}" -> "{e["to"]}" label="{label}"')

        print(f'\nTotal: {len(nodes)} nodes, {len(edges)} edges')
        return

    print(f'Diagram "{target}" not found.')


if __name__ == '__main__':
    main()
