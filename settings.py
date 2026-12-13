"""Guarda preferências entre sessões (último XML, última pasta de gravação) em settings.json."""
import json
import os

import parameters as gl


def _file():
    return os.path.join(gl.ROOT_PATH, 'settings.json')


def load():
    try:
        with open(_file(), encoding='utf-8') as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def save(**values):
    data = load()
    data.update(values)
    data = {k: v for k, v in data.items() if v is not None}
    try:
        with open(_file(), 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except OSError as e:
        print('Não foi possível gravar settings.json:', e)
