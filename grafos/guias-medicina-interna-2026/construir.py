"""Valida grafo.json y genera el HTML y el resumen en texto.

Uso: python3 grafos/guias-medicina-interna-2026/construir.py
"""
import json, os, textwrap
os.chdir(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open('grafo.json'))
N = {n['id']: n for n in d['nodes']}
assert len(N) == len(d['nodes']), 'id duplicado'
mal = [l for l in d['links'] if l[0] not in N or l[1] not in N]
assert not mal, mal
con = {i for l in d['links'] for i in l[:2]}
assert not set(N) - con, set(N) - con
pares = [tuple(sorted(l[:2])) for l in d['links']]
assert len(pares) == len(set(pares)), {p for p in pares if pares.count(p) > 1}
open('grafo-guias-medicina-interna.html', 'w').write(open('plantilla.html').read().replace('/*DATA*/', json.dumps(d, ensure_ascii=False)))

E = [('cardio', 'CARDIOLOGÍA'), ('dm', 'DIABETES (ADA 2027)'), ('asma', 'ASMA (GINA 2026)'), ('epoc', 'EPOC (GOLD 2027)'), ('hema', 'HEMATOLOGÍA (ASH 2026)')]
w = lambda s, i: textwrap.fill(s, 78, initial_indent=i, subsequent_indent=' ' * 4, break_long_words=False, break_on_hyphens=False)
o = ['=' * 80, 'GUÍAS DE MEDICINA INTERNA: ACTUALIZACIÓN DE DICIEMBRE DE 2026', '=' * 80, '', w('Corte: 29 dic 2026. Síntesis propia, no texto original.', ''), '']
o += [w(f'Nivel {k}: {v}.', '  ') for k, v in d['nivel'].items()]
for j, (e, t) in enumerate(E, 1):
    o += ['', f'{j}. {t}']
    ns = [n for n in d['nodes'] if n['esp'][0] == e]
    for n in ns:
        if n['est'] == 'vigente' and n['type'] != 'guia':
            continue
        s = f"{n['label']} [{n['est']}, nivel {n['nivel']}]: {n['txt']}"
        if n.get('ahora'):
            s += ' Qué cambió: ' + n['ahora']
        if n.get('antes'):
            s += f" Antes: {n['antes']}."
        o.append(w(s, '  - '))
        if n.get('link'):
            o.append('    ' + n['link'])
open('resumen-guias.txt', 'w').write('\n'.join(o) + '\n')
g = [n for n in d['nodes'] if n['type'] == 'guia']
print(len(N), 'nodos', len(d['links']), 'enlaces', len(g), 'guías', sum(n['est'] != 'vigente' for n in g), 'nuevas/actualizadas')
