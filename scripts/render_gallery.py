"""Render a browsable gallery from the dated public artifact previews."""
from collections import defaultdict
from datetime import date
import json
from urllib.parse import unquote, urlsplit

from render_records import esc


def web_url(value):
    url = urlsplit(value)
    return url.scheme in {'http', 'https'} and url.hostname and not (url.username or url.password)


def thumbnail_url(value, directory, root):
    if web_url(value):
        return value
    url = urlsplit(value)
    if url.scheme or url.netloc or not url.path or url.path.startswith('/'):
        return None
    path = (directory / unquote(url.path)).resolve()
    if path.is_relative_to(root) and path.is_file():
        return value
    return None


def date_group(artifact):
    raw = artifact.get('date')
    try:
        day = date.fromisoformat(raw) if raw else None
    except ValueError:
        day = None
    if day:
        basis = (artifact.get('date_basis') or '').casefold()
        # The legacy date field represents creation unless a different basis is documented.
        creation = not basis or basis.startswith('created ') or any(
            term in basis for term in ('production', 'final video export')
        )
        kind = 0 if creation else 1
        return (kind, day.strftime('%Y-%m')), day.toordinal(), day.strftime('%b %d, %Y').replace(' 0', ' ')
    year = str(artifact.get('year') or '')
    if len(year) == 4 and year.isdecimal():
        return (2, year), 0, year
    return (3, ''), 0, 'Creation date unknown'


def render_gallery(root):
    path = root / 'artifacts/gallery.html'
    registry = json.loads((root / 'data/journal.json').read_text(encoding='utf-8'))
    groups = defaultdict(list)
    for artifact in registry['artifacts']:
        if artifact['display'] not in {'featured', 'standard'} or not web_url(artifact.get('destination') or ''):
            continue
        src = thumbnail_url(artifact.get('thumbnail') or '', path.parent, root)
        if src:
            group, order, label = date_group(artifact)
            groups[group].append((order, artifact['title'].casefold(), artifact['id'], artifact, src, label))

    jumps = []
    sections = []
    keys = sorted(groups, key=lambda group: (group[0], -int(group[1].replace('-', '') or 0)))
    for kind, period in keys:
        if kind in (0, 1):
            month = date.fromisoformat(period + '-01').strftime('%B %Y')
            heading = month if kind == 0 else f'{month} — Other documented dates'
        elif kind == 2:
            heading = f'{period} — Year only'
        else:
            heading = 'Creation date unknown'
        section_id = f'gallery-{kind}-{period}' if period else 'gallery-undated'
        jumps.append(f'<li><a href="#{section_id}">{esc(heading)}</a></li>')
        cards = []
        for _, _, _, artifact, src, label in sorted(groups[kind, period], key=lambda item: (-item[0], item[1], item[2])):
            cards.append(
                f'<li class="gallery-card" id="{esc(artifact["id"])}">'
                f'<a href="{esc(artifact["destination"])}" target="_blank" rel="noopener noreferrer">'
                f'<img src="{esc(src)}" loading="lazy" decoding="async" alt="">'
                f'<span>{esc(artifact["title"])}</span><small>{esc(label)}</small></a></li>'
            )
        sections.append(
            f'<section class="gallery-period" id="{section_id}"><h2>{esc(heading)}</h2>'
            f'<ul class="gallery-grid">{"".join(cards)}</ul></section>'
        )
    content = (
        f'<p class="meta">{sum(map(len, groups.values()))} artifact previews</p>'
        f'<ul class="gallery-jumps" aria-label="Jump to a date group">{"".join(jumps)}</ul>'
        + '\n'.join(sections)
    )
    source = path.read_text(encoding='utf-8')
    path.write_text(source.replace('<!-- gallery -->', content, 1), encoding='utf-8')
