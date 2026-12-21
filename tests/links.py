"""Check paths in the Pages build. Public website probes are opt-in."""
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://bluezip231.github.io/isaiah-shawver/'
# External checks run on the default branch only. Review new hosts before probing.
HOSTS = set('''exhibitkit.me github.com guttracking.netlify.app holybones.netlify.app
huntington-analytics.com learn.ishawver.com mountaineerpaddle.com promptville.ishawver.com
scamkit.com www.linkedin.com ishawver.com'''.split())


class References(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids = set()
        self.urls = []
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get('id'):
            self.ids.add(a['id'])
        for field in ('src', 'href', 'poster', 'data-large'):
            if field in a:
                self.urls.append(a[field] or '')
        if a.get('srcset'):
            self.urls.extend(v.split()[0] for v in a['srcset'].split(',') if v.strip())
        if tag == 'meta' and (a.get('property') or a.get('name')) in ('og:image', 'twitter:image'):
            self.urls.append(a.get('content', ''))


def scan(root):
    pages = {p: References(p.read_text(encoding='utf-8')) for p in root.rglob('*.html')}
    sources = {p: page.urls for p, page in pages.items()}
    for style in root.rglob('*.css'):
        sources[style] = re.findall(r"""url\(\s*['"]?([^)'"]+)""", style.read_text())
    errors, remote = [], set()
    for file, urls in sources.items():
        name = file.relative_to(root).as_posix()
        for ref in urls:
            if ref.startswith(('mailto:', 'tel:', 'data:')):
                continue
            url = urljoin(BASE + name, ref)
            parsed = urlsplit(url)
            if not ref or parsed.scheme != 'https':
                errors.append(f'{name} has an empty or unsupported link {ref!r}')
            elif url.startswith(BASE):
                rel = unquote(parsed.path[len(urlsplit(BASE).path):])
                target = (root / rel).resolve()
                if target.is_dir():
                    target = target / 'index.html'
                if not target.is_relative_to(root) or not target.is_file():
                    errors.append(f'{name} → {ref} missing file')
                elif parsed.fragment and target in pages and unquote(parsed.fragment) not in pages[target].ids:
                    errors.append(f'{name} → {ref} missing section')
            elif parsed.netloc not in HOSTS:
                errors.append(f'{name} → {ref} review external host or Pages base path')
            else:
                remote.add(parsed._replace(fragment='').geturl())
    print(f'{len(pages)} pages, {sum(map(len, sources.values()))} references, {len(remote)} external targets')
    return errors, sorted(remote)


def probe(url):
    # GET instead of HEAD because some sites only serve the full page.
    result = subprocess.run([
        'curl', '--silent', '--show-error', '--location', '--max-redirs', '5',
        '--proto', '=https', '--max-time', '18', '--retry', '1', '--globoff',
        '--output', '/dev/null', '--write-out', '%{http_code}', url
    ], text=True, capture_output=True)
    code = result.stdout
    if code in ('401', '403', '429', '999'):
        print(f'::warning::Check manually ({code}) {url}')
        return None
    if result.returncode or not code.startswith('2'):
        return f'{url} returned {code} {result.stderr.strip()}'
    print(code, url)
    return None


if __name__ == '__main__':
    errors, urls = scan(ROOT)
    if '--external' in sys.argv:
        with ThreadPoolExecutor(max_workers=4) as pool:
            errors.extend(error for error in pool.map(probe, urls) if error)
    if errors:
        raise SystemExit('\n'.join(errors))
