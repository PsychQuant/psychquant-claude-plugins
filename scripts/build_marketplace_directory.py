#!/usr/bin/env python3
"""Write MARKETPLACES.md, the list of the plugins in every public marketplace.

docs/marketplaces.json lists the repositories, and says what a plugin is for when its own description does not. The
plugins come from the marketplace.json files on GitHub, read without a login, so a private repository cannot get into
the page. Only this repository is read from the folder of the script, because its list can change in the same commit.

Usage: python3 scripts/build_marketplace_directory.py
"""
import json
import re
import sys
import urllib.error
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIST = ROOT / 'docs/marketplaces.json'
PAGE = ROOT / 'MARKETPLACES.md'
HERE = 'PsychQuant/psychquant-claude-plugins'
MANIFEST = '.claude-plugin/marketplace.json'
LENGTH = 90

INTRO = """# 所有 marketplace 的總目錄

{marketplaces} 個公開的 marketplace，一共列出 {plugins} 個 plugin。先加 marketplace，再安裝 plugin，例如：

```bash
claude plugin marketplace add PsychQuant/macdoc
claude plugin install che-word-mcp@macdoc
```

`@` 後面是 marketplace 的名稱，不一定和存放庫同名，所以下表直接寫出安裝時要用的全名。

> 這一頁由 `python3 scripts/build_marketplace_directory.py` 產生，請不要手動修改。
> 增減 marketplace 時改 [`docs/marketplaces.json`](docs/marketplaces.json)，再重新執行。
"""


def read(repository, path):
    """A JSON file of a repository, or None when there is none."""
    if repository == HERE:
        file = ROOT / path
        return json.loads(file.read_text(encoding='utf-8')) if file.is_file() else None
    url = f'https://raw.githubusercontent.com/{repository}/HEAD/{path}'
    for attempt in (1, 2, 3):
        try:
            with urllib.request.urlopen(url, timeout=30) as answer:
                return json.load(answer)
        except urllib.error.HTTPError as error:
            if error.code == 404:
                return None
            if attempt == 3:
                raise
        except urllib.error.URLError:
            if attempt == 3:
                raise


def described(repository, entry):
    """The description of an entry: its own, or that of its plugin.json."""
    text, source = entry.get('description'), entry.get('source')
    if not text and isinstance(source, str):
        folder = source.removeprefix('./').strip('/')
        text = (read(repository, f'{folder + "/" if folder else ""}.claude-plugin/plugin.json') or {}).get('description')
    return text or ''


def short(text):
    """The first sentence, in one table cell."""
    text = re.sub(r'\s+', ' ', text).strip()
    text = re.sub(r'^v\d[\w.]*\s*[:：—-]?\s*', '', text)
    text = re.split(r'(?<=。)|(?<=[.!?]) (?=[A-Z])|[；;] ?|(?:\. )?\bv\d+\.\d+\.\d+: ', text)[0].rstrip('。.')
    if len(text) > LENGTH:
        words = text[:LENGTH].rsplit(' ', 1)[0]
        text = (words if len(words) > LENGTH - 15 else text[:LENGTH]).rstrip(' ,，、:：(（—-') + '…'
    return text.replace('|', '\\|').replace('<', '&lt;')


def load(repository):
    marketplace = read(repository, MANIFEST)
    if marketplace is None:
        sys.exit(f'{repository} has no {MANIFEST} that can be read without a login')
    return marketplace['name'], [(entry['name'], short(described(repository, entry))) for entry in marketplace['plugins']]


def page(groups, marketplaces, descriptions=None):
    """The text of the page. `marketplaces` has the name and the plugins of each repository."""
    descriptions = descriptions or {}
    sections, places = [], defaultdict(list)
    for title, repositories in groups.items():
        rows = []
        for repository in repositories:
            name, plugins = marketplaces[repository]
            for plugin, description in plugins:
                description = descriptions.get(f'{plugin}@{name}', description)
                rows.append(f'| `{plugin}@{name}` | {description} | [{repository}](https://github.com/{repository}) |')
                places[plugin].append(f'`{plugin}@{name}`')
        sections.append('\n'.join([f'## {title}', '', '| 安裝時的名稱 | 用途 | marketplace |', '|---|---|---|', *rows]))
    twice = [f'- {"、".join(found)}' for _, found in sorted(places.items()) if len(found) > 1]
    if twice:
        sections.append('\n'.join(['## 出現在兩個以上 marketplace 的 plugin', '', '名稱相同，但內容或版本可能不同。安裝前先看上表的用途。', '', *twice]))
    intro = INTRO.format(plugins=sum(map(len, places.values())), marketplaces=sum(map(len, groups.values())))
    return '\n\n'.join([intro.rstrip(), *sections]) + '\n'


def main():
    contents = json.loads(LIST.read_text(encoding='utf-8'))
    groups = contents['groups']
    repositories = [repository for group in groups.values() for repository in group]
    with ThreadPoolExecutor(8) as pool:
        marketplaces = dict(zip(repositories, pool.map(load, repositories)))
    PAGE.write_text(page(groups, marketplaces, contents['descriptions']), encoding='utf-8')
    print(f'{PAGE.name}: {len(repositories)} marketplaces')


if __name__ == '__main__':
    main()
