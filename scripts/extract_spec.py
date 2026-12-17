"""Публичная OpenAPI-спека ZvenoAI для SDK: только клиентские /v1-ручки."""
import re, sys, yaml, json

src, dst = sys.argv[1], sys.argv[2]
y = yaml.safe_load(open(src))
schemas = y['components']['schemas']

def rename(n):
    n = n.split('.', 1)[1] if n.startswith(('Models.', 'Common.')) else n.replace('.', '')
    # V1KeyResponse -> KeyResponse: префикс версии в именах типов SDK не нужен.
    stripped = re.sub(r'^V1(?=[A-Z])', '', n)
    return stripped if stripped not in schemas and 'Models.' + stripped not in schemas else n

paths = {p: v for p, v in y['paths'].items() if p.startswith('/v1/')}
need, params, stack = set(), set(), []
def walk(o):
    if isinstance(o, dict):
        r = o.get('$ref')
        if isinstance(r, str) and r.startswith('#/components/schemas/'):
            n = r.rsplit('/', 1)[1]
            if n not in need:
                need.add(n); stack.append(schemas[n])
        elif isinstance(r, str) and r.startswith('#/components/parameters/'):
            n = r.rsplit('/', 1)[1]
            if n not in params:
                params.add(n); stack.append(y['components']['parameters'][n])
        for v in o.values(): walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)
walk(paths)
while stack: walk(stack.pop())

names = {n: rename(n) for n in need}
assert len(set(names.values())) == len(names), 'name clash'
def fix(o):
    if isinstance(o, dict):
        out = {}
        for k, v in o.items():
            if k == '$ref' and isinstance(v, str) and v.startswith('#/components/schemas/'):
                out[k] = '#/components/schemas/' + names[v.rsplit('/', 1)[1]]
            elif k == '$ref' and isinstance(v, str) and v.startswith('#/components/parameters/'):
                out[k] = '#/components/parameters/' + rename(v.rsplit('/', 1)[1])
            else:
                out[k] = fix(v)
        return out
    if isinstance(o, list): return [fix(v) for v in o]
    return o

TAG = lambda t: re.sub(r'^V1-', '', t)
for p, item in paths.items():
    for m, op in item.items():
        if not isinstance(op, dict): continue
        op['tags'] = [TAG(t) for t in op.get('tags', [])]
        op['security'] = [{'BearerAuth': []}]

out = {
    'openapi': y['openapi'],
    'info': {'title': 'ZvenoAI API', 'version': y['info']['version'],
             'description': 'Публичный API ZvenoAI: сотни моделей через один ключ, оплата в рублях.'},
    'servers': [{'url': 'https://api.zveno.ai', 'description': 'Production'}],
    'security': [{'BearerAuth': []}],
    'tags': sorted({t for it in paths.values() for op in it.values() if isinstance(op, dict) for t in op['tags']}),
    'paths': fix(paths),
    'components': {
        'securitySchemes': {'BearerAuth': {'type': 'http', 'scheme': 'bearer', 'description': 'API-ключ ZvenoAI'}},
        'parameters': {rename(n): fix(y['components']['parameters'][n]) for n in sorted(params)},
        'schemas': {names[n]: fix(schemas[n]) for n in sorted(need)},
    },
}
out['tags'] = [{'name': t} for t in out['tags']]
text = yaml.safe_dump(out, allow_unicode=True, sort_keys=False, width=120)
# Слова, которых не должно быть в публичной спеке; список задаётся вне репозитория.
import os
deny = [w for w in os.environ.get('SPEC_DENYLIST', 'admin,localhost').split(',') if w]
bad = [w for w in deny if w.lower() in text.lower()]
if bad:
    sys.exit(f'public spec contains denied words: {bad}')
print('schemas', len(need), 'paths', len(paths))
open(dst, 'w').write(text)
