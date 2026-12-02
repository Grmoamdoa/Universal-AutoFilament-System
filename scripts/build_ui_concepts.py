"""Assemble the three design-only fragments without touching the running app."""
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CONCEPTS = ROOT / 'docs' / 'ui-overhaul' / 'concepts'


def build():
    content = (CONCEPTS / 'gallery.template.html').read_text()
    for marker, filename in (
        ('RELAY_FRAGMENT', 'relay.fragment.html'),
        ('WORKBENCH_FRAGMENT', 'workbench.fragment.html'),
        ('LIBRARY_FRAGMENT', 'library.fragment.html'),
    ):
        placeholder = f'<!-- {marker} -->'
        assert content.count(placeholder) == 1, marker
        content = content.replace(placeholder, (CONCEPTS / filename).read_text())
    assert len(content.encode()) < 1_000_000
    output = CONCEPTS / 'index.fragment.html'
    output.write_text(content)
    return output


if __name__ == '__main__':
    print(build())
