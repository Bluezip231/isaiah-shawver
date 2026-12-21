from pathlib import Path
import tempfile
import unittest
from links import scan


class LinkChecks(unittest.TestCase):
    def test_relative_urls(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            home = root / 'index.html'
            home.write_text('<div id="about"></div><a href="case.html#intro">Case</a>')
            case = root / 'case.html'
            case.write_text('<h1 id="intro">Case</h1><a href="./#about">Bio</a>')
            self.assertEqual(scan(root)[0], [])
            case.write_text('<video poster="missing.png"></video><a href="./#typo">Bio</a>')
            failures = scan(root)[0]
            self.assertEqual(len(failures), 3)
            self.assertTrue(any('missing.png' in line for line in failures))

    def test_external_urls_are_deduplicated_and_unknown_hosts_need_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            (root / 'index.html').write_text('<a href="https://scamkit.com/"></a>' * 2 +
                                             '<a href="https://unknown.invalid/"></a>')
            failures, urls = scan(root)
            self.assertEqual(urls, ['https://scamkit.com/'])
            self.assertEqual(len(failures), 1)


if __name__ == '__main__':
    unittest.main()
