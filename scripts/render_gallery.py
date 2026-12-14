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
    registered_at = artifact.get('registered_at') or ''
    for value in (registered_at[:10], artifact.get('registered_date')):
        if not value:
            continue
        try:
            day = date.fromisoformat(value)
        except ValueError:
            continue
        label = day.strftime('Added %b %d, %Y').replace(' 0', ' ')
        return day.strftime('%Y-%m'), registered_at or day.isoformat(), label
    return '', '', 'Date added not recorded'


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
    for period in sorted(groups, reverse=True):
        heading = date.fromisoformat(period + '-01').strftime('%B %Y') if period else 'Date added not recorded'
        section_id = f'gallery-{period}' if period else 'gallery-undated'
        jumps.append(f'<li><a href="#{section_id}">{esc(heading)}</a></li>')
        cards = []
        records = sorted(groups[period], key=lambda item: (item[1], item[2]))
        records.sort(key=lambda item: item[0], reverse=True)
        for _, _, _, artifact, src, label in records:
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
