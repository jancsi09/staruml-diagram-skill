"""
Extract diagram data from StarUML .mdj files.
Usage:
  python extract_mdj.py <mdj_file>                     # list all diagrams
  python extract_mdj.py <mdj_file> --diagram <name>     # dump one diagram
  python extract_mdj.py <mdj_file> --diff <name> --json <file.json>  # diff vs .json
"""
import json, sys, os
from collections import Counter


def normalize_type(t):
    """Strip View suffix from .mdj types to match .diagram.json types."""
    if t.endswith('View'):
        t = t[:-4]
    mapping = {
        'UMLFlow': 'UMLControlFlow',
        'UMLLifeline': 'Lifeline',
        'UMLMessage': 'Message',
        'UMLCombinedFragment': 'CombinedFragment',
    }
    return mapping.get(t, t)


def diff_mdj_vs_json(mdj_nodes, mdj_edges, json_path):
    """Compare .mdj data against .diagram.json and print diff report."""
    with open(json_path, 'r', encoding='utf-8') as f:
        jdata = json.load(f)
    diagram_type = jdata.get('diagramType', 'Unknown')
    is_sequence = (diagram_type == 'UMLSequenceDiagram'
                   or diagram_type == 'UMLCommunicationDiagram')
    errors = Counter()
    print(f'\n{"="*60}')
    print(f'  Diff: {jdata.get("diagramName", "Unnamed")} ({diagram_type})')
    print(f'{"="*60}')
    if is_sequence:
        diff_sequence(mdj_nodes, mdj_edges, jdata, errors)
    else:
        diff_generic(mdj_nodes, mdj_edges, jdata, errors)
    total = sum(errors.values())
    if total == 0:
        print('\n  No differences found.')
    else:
        print(f'\n{"-"*60}')
        print(f'  {total} differences found:')
        for cat, count in errors.most_common():
            print(f'    {cat}: {count}')


def diff_generic(mdj_nodes, mdj_edges, jdata, errors):
    """Diff for class, usecase, component, deployment, package, activity, state."""
    json_elems = {e['name']: e for e in jdata.get('elements', [])}
    json_rels = {}
    for r in jdata.get('relationships', []):
        json_rels[(r['from'], r['to'])] = r

    mdj_elem_map = {}
    for n in mdj_nodes:
        ntype = normalize_type(n.get('type', ''))
        mdj_elem_map[n['name']] = {
            'type': ntype, 'x': n.get('x'), 'y': n.get('y'),
            'w': n.get('w'), 'h': n.get('h')
        }

    mdj_edge_map = {}
    for e in mdj_edges:
        etype = normalize_type(e.get('type', ''))
        mdj_edge_map[(e['from'], e['to'])] = {
            'type': etype, 'label': e.get('label', '')
        }

    mdj_names = set(mdj_elem_map.keys())
    json_names = set(json_elems.keys())

    # 1. Missing / extra elements
    missing = mdj_names - json_names
    extra = json_names - mdj_names
    if missing:
        errors['missing_elements'] += len(missing)
        print(f'\n  [MISSING Elements] ({len(missing)})')
        for name in sorted(missing):
            print(f'    - "{name}"')
    if extra:
        errors['extra_elements'] += len(extra)
        print(f'\n  [EXTRA Elements] ({len(extra)})')
        for name in sorted(extra):
            print(f'    + "{name}"')

    # 2. Type mismatches
    type_errors = []
    for name in mdj_names & json_names:
        mdj_type = mdj_elem_map[name]['type']
        json_type = json_elems[name].get('type', '')
        if mdj_type != json_type:
            type_errors.append((name, json_type, mdj_type))
    if type_errors:
        errors['type_mismatch'] += len(type_errors)
        print(f'\n  [TYPE MISMATCH] ({len(type_errors)})')
        for name, json_t, mdj_t in type_errors:
            print(f'    "{name}": {json_t} -> {mdj_t}')

    # 3. Position errors (>10px)
    pos_errors = []
    for name in mdj_names & json_names:
        mx = mdj_elem_map[name]['x']
        my = mdj_elem_map[name]['y']
        jx = json_elems[name].get('x')
        jy = json_elems[name].get('y')
        if mx is not None and jx is not None:
            dx, dy = mx - jx, (my or 0) - (jy or 0)
            if abs(dx) > 10 or abs(dy) > 10:
                pos_errors.append((name, dx, dy))
    if pos_errors:
        errors['position_error'] += len(pos_errors)
        print(f'\n  [POSITION ERROR] ({len(pos_errors)})')
        for name, dx, dy in pos_errors:
            sx = '+' if dx > 0 else ''
            sy = '+' if dy > 0 else ''
            print(f'    "{name}": x{sx}{dx}, y{sy}{dy}')

    # 4. Relationship comparison
    mdj_rkeys = set(mdj_edge_map.keys())
    json_rkeys = set(json_rels.keys())

    missing_rels = mdj_rkeys - json_rkeys
    extra_rels = json_rkeys - mdj_rkeys
    if missing_rels:
        errors['missing_relationships'] += len(missing_rels)
        print(f'\n  [MISSING Relationships] ({len(missing_rels)})')
        for frm, to in sorted(missing_rels):
            rtype = mdj_edge_map[(frm, to)]['type']
            print(f'    - "{frm}" -> "{to}" ({rtype})')
    if extra_rels:
        errors['extra_relationships'] += len(extra_rels)
        print(f'\n  [EXTRA Relationships] ({len(extra_rels)})')
        for frm, to in sorted(extra_rels):
            rtype = json_rels[(frm, to)].get('type', '?')
            print(f'    + "{frm}" -> "{to}" ({rtype})')

    # 5. Relationship type errors
    rt_errors = []
    for key in mdj_rkeys & json_rkeys:
        mdj_rt = mdj_edge_map[key]['type']
        json_rt = json_rels[key].get('type', '')
        if mdj_rt != json_rt:
            rt_errors.append((key[0], key[1], json_rt, mdj_rt))
    if rt_errors:
        errors['relationship_type_error'] += len(rt_errors)
        print(f'\n  [RELATIONSHIP TYPE ERROR] ({len(rt_errors)})')
        for frm, to, json_rt, mdj_rt in rt_errors:
            print(f'    "{frm}" -> "{to}": {json_rt} -> {mdj_rt}')

    # 6. Label errors
    label_errors = []
    for key in mdj_rkeys & json_rkeys:
        ml = (mdj_edge_map[key].get('label', '') or '')
        jl = (json_rels[key].get('name', '') or '')
        if ml != jl:
            label_errors.append((key[0], key[1], jl, ml))
    if label_errors:
        errors['label_error'] += len(label_errors)
        print(f'\n  [LABEL ERROR] ({len(label_errors)})')
        for frm, to, json_l, mdj_l in label_errors:
            print(f'    "{frm}" -> "{to}": "{json_l}" -> "{mdj_l}"')


def diff_sequence(mdj_nodes, mdj_edges, jdata, errors):
    """Diff for sequence / communication diagrams."""
    json_lls = {l['name']: l for l in jdata.get('lifelines', [])}
    json_msgs = {}
    for m in jdata.get('messages', []):
        key = (m.get('from', ''), m.get('to', ''), m.get('label', ''))
        json_msgs[key] = m

    mdj_ll_names = set(n['name'] for n in mdj_nodes
                       if 'Lifeline' in normalize_type(n.get('type', '')))
    json_ll_names = set(json_lls.keys())

    missing_ll = mdj_ll_names - json_ll_names
    extra_ll = json_ll_names - mdj_ll_names
    if missing_ll:
        errors['missing_lifelines'] += len(missing_ll)
        print(f'\n  [MISSING Lifelines] ({len(missing_ll)})')
        for n in sorted(missing_ll):
            print(f'    - "{n}"')
    if extra_ll:
        errors['extra_lifelines'] += len(extra_ll)
        print(f'\n  [EXTRA Lifelines] ({len(extra_ll)})')
        for n in sorted(extra_ll):
            print(f'    + "{n}"')

    # Position
    pos_errs = []
    for name in mdj_ll_names & json_ll_names:
        mdj_n = next((n for n in mdj_nodes if n['name'] == name), None)
        if mdj_n:
            mx, my = mdj_n.get('x'), mdj_n.get('y')
            jx, jy = json_lls[name].get('x'), json_lls[name].get('y')
            if mx is not None and jx is not None and abs(mx - jx) > 10:
                pos_errs.append((name, mx - jx, (my or 0) - (jy or 0)))
    if pos_errs:
        errors['ll_position_error'] += len(pos_errs)
        print(f'\n  [LL POSITION ERROR] ({len(pos_errs)})')
        for name, dx, dy in pos_errs:
            sx = '+' if dx > 0 else ''
            sy = '+' if dy > 0 else ''
            print(f'    "{name}": x{sx}{dx}, y{sy}{dy}')

    # Messages
    mdj_ms = set()
    for e in mdj_edges:
        mdj_ms.add((e.get('from', ''), e.get('to', ''), e.get('label', '')))
    json_ms = set(json_msgs.keys())

    missing_m = mdj_ms - json_ms
    extra_m = json_ms - mdj_ms
    if missing_m:
        errors['missing_messages'] += len(missing_m)
        print(f'\n  [MISSING Messages] ({len(missing_m)})')
        for frm, to, label in sorted(missing_m):
            print(f'    - "{label or "(no label)"}"  {frm} -> {to}')
    if extra_m:
        errors['extra_messages'] += len(extra_m)
        print(f'\n  [EXTRA Messages] ({len(extra_m)})')
        for frm, to, label in sorted(extra_m):
            print(f'    + "{label or "(no label)"}"  {frm} -> {to}')


def main():
    if len(sys.argv) < 2:
        print("Usage: python extract_mdj.py <file.mdj> [--diagram <name>]")
        print("       python extract_mdj.py <file.mdj> --diff <name> --json <file.json>")
        sys.exit(1)

    mdj_path = sys.argv[1]
    with open(mdj_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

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

    # Parse flags
    target = None
    json_path = None
    if '--diff' in sys.argv:
        idx = sys.argv.index('--diff')
        if idx + 1 < len(sys.argv):
            target = sys.argv[idx + 1]
    if '--json' in sys.argv:
        idx = sys.argv.index('--json')
        if idx + 1 < len(sys.argv):
            json_path = sys.argv[idx + 1]
    if '--diagram' in sys.argv:
        idx = sys.argv.index('--diagram')
        if idx + 1 < len(sys.argv):
            target = sys.argv[idx + 1]

    if target is None:
        for d in diagrams:
            if d['name'] == 'Main':
                continue
            views = d['obj'].get('ownedViews', [])
            print(f'{d["type"]:30s} | {d["name"]:40s} | {len(views)} views')
        return

    for d in diagrams:
        if d['name'] != target:
            continue

        print(f'=== {d["name"]} ({d["type"]}) ===\n')
        views = d['obj'].get('ownedViews', [])
        nodes = []
        edges = []

        for v in views:
            vt = v.get('_type', '')
            model_ref = v.get('model', {}).get('$ref', '')
            model_name = resolve_name(model_ref)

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
            elif any(x in vt for x in ['FlowView', 'TransitionView',
                                         'AssociationView', 'GeneralizationView',
                                         'DependencyView', 'IncludeView',
                                         'ExtendView', 'ConnectorView']):
                head_ref = v.get('head', {}).get('$ref', '')
                tail_ref = v.get('tail', {}).get('$ref', '')
                h = id_map.get(head_ref, {})
                t = id_map.get(tail_ref, {})
                h_name = resolve_name(h.get('model', {}).get('$ref', ''))
                t_name = resolve_name(t.get('model', {}).get('$ref', ''))
                label = v.get('name', '')
                if 'Transition' in vt:
                    nl = get_label_text(v, 'nameLabel')
                    gl = get_label_text(v, 'guardLabel')
                    if nl:
                        label = nl
                    if gl:
                        label = f'[{gl}] {label}'
                edges.append({
                    'type': vt, 'from': t_name, 'to': h_name,
                    'label': label
                })
            elif 'View' in vt:
                nodes.append({
                    'type': vt, 'name': model_name,
                    'x': v.get('left'), 'y': v.get('top'),
                    'w': v.get('width'), 'h': v.get('height')
                })

        if json_path:
            diff_mdj_vs_json(nodes, edges, json_path)
            return

        # Dump mode
        print('[Nodes]')
        for n in nodes:
            print(f'  {n["type"]:30s} name="{n["name"]}" '
                  f'pos=({n.get("x","?")},{n.get("y","?")}) '
                  f'size=({n.get("w","?")},{n.get("h","?")})')
        print('\n[Relationships]')
        for e in edges:
            label = e.get('label', '')
            print(f'  {e["type"]:30s} "{e["from"]}" -> "{e["to"]}" '
                  f'label="{label}"')
        print(f'\nTotal: {len(nodes)} nodes, {len(edges)} edges')
        return

    print(f'Diagram "{target}" not found.')


if __name__ == '__main__':
    main()
