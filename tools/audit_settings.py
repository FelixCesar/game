"""Audita rangos, referencias y valores sin consumidores. No modifica archivos de configuración."""
import argparse
import ast
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from general.core.configuration import LEVEL_CONFIGS, PLAYER_FIELDS, validate_settings


def usage_report(root: Path) -> dict:
    """Sigue dependencias entre ajustes: una constante usada por otra constante no es huérfana."""
    root = root.resolve()
    paths = [root / 'settings.py', *sorted(root.glob('niveles/*/config.py'))]
    definitions = {}
    trees = {}
    for path in paths:
        if not path.is_file():
            continue
        module = path.relative_to(root).with_suffix('').as_posix().replace('/', '.')
        tree = ast.parse(path.read_text(encoding='utf-8'))
        trees[module] = tree
        for node in tree.body:
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    for name in ast.walk(target):
                        if isinstance(name, ast.Name) and name.id.isupper():
                            definitions[(module, name.id)] = (path.relative_to(root).as_posix(), node.lineno, node.value)

    def references(tree, module, node=None):
        aliases = {}
        imported = {}
        for item in ast.walk(tree):
            if isinstance(item, ast.Import):
                for alias in item.names:
                    aliases[alias.asname or alias.name] = alias.name
            elif isinstance(item, ast.ImportFrom) and item.module:
                for alias in item.names:
                    if alias.name == 'config':
                        aliases[alias.asname or alias.name] = item.module + '.config'
                    else:
                        imported[alias.asname or alias.name] = (item.module, alias.name)
        result = set()
        for item in ast.walk(node or tree):
            if isinstance(item, ast.Attribute) and isinstance(item.value, ast.Name):
                key = (aliases.get(item.value.id), item.attr)
            elif isinstance(item, ast.Name) and isinstance(item.ctx, ast.Load):
                key = imported.get(item.id, (module, item.id))
            else:
                continue
            if key in definitions:
                result.add(key)
        return result

    edges = {key: references(trees[key[0]], key[0], record[2])
             for key, record in definitions.items()}
    runtime = set()
    tools = set()
    for folder in ('general', 'niveles', 'tools'):
        for path in (root / folder).rglob('*.py'):
            if path in paths:
                continue
            tree = ast.parse(path.read_text(encoding='utf-8'))
            found = references(tree, path.relative_to(root).with_suffix('').as_posix().replace('/', '.'))
            (tools if folder == 'tools' or 'herramientas' in path.parts or path.name == 'generador.py' else runtime).update(found)
    for path in (root / 'main.py', root / 'release_main.py'):
        if path.is_file():
            runtime.update(references(ast.parse(path.read_text(encoding='utf-8')), path.stem))
    # Estas cuatro claves se consumen mediante getattr al crear a Pix, no mediante cfg.CLAVE.
    for owner in LEVEL_CONFIGS.values():
        runtime.update((f'niveles.{owner}.config', field) for field in PLAYER_FIELDS.values()
                       if (f'niveles.{owner}.config', field) in definitions)

    def reachable(seeds):
        visited = set()
        pending = list(seeds)
        while pending:
            key = pending.pop()
            if key in visited:
                continue
            visited.add(key)
            pending.extend(edges.get(key, ()))
        return visited

    live = reachable(runtime)
    generation = reachable(tools) - live
    def describe(keys):
        return [dict(module=module, name=name, file=definitions[(module, name)][0],
                     line=definitions[(module, name)][1]) for module, name in sorted(keys)]
    return dict(total=len(definitions), runtime=len(live),
                generation_only=describe(generation), unused=describe(set(definitions) - live - generation))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='Guardar el resultado en JSON')
    args = parser.parse_args()
    result = usage_report(ROOT)
    result['errors'] = validate_settings()
    result['note'] = 'Análisis estático de ajustes y aliases; los atributos heredados se comprueban con pruebas de comportamiento.'
    encoded = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(encoded, encoding='utf-8')
    print(encoded)
    raise SystemExit(1 if result['errors'] else 0)
