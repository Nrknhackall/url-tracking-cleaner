import os
from contextlib import redirect_stdout
from io import StringIO
import tempfile
import unittest
from pathlib import Path
from url_tracking_cleaner import clean_text, clean_url, main

class URLTests(unittest.TestCase):
    def test_tracking_query_removed(self): self.assertEqual(clean_url("https://example.test/p?utm_source=news&id=3"),"https://example.test/p?id=3")
    def test_common_click_ids_removed_case_insensitive(self): self.assertEqual(clean_url("https://x.test/?FBCLID=a&Gclid=b"),"https://x.test/")
    def test_duplicate_tracking_keys_all_removed(self): self.assertEqual(clean_url("https://x.test/?utm_x=1&utm_x=2&ok=3"),"https://x.test/?ok=3")
    def test_blank_ordinary_value_preserved(self): self.assertEqual(clean_url("https://x.test/?a=&utm_campaign=x"),"https://x.test/?a=")
    def test_encoded_tracking_key_decoded_for_match(self): self.assertEqual(clean_url("https://x.test/?utm%5Fsource=a&z=2"),"https://x.test/?z=2")
    def test_unrelated_query_encoding_is_preserved(self): self.assertEqual(clean_url("https://x.test/?keep=a%20b&plus=a+b&utm_x=1"),"https://x.test/?keep=a%20b&plus=a+b")
    def test_empty_query_fields_are_preserved(self): self.assertEqual(clean_url("https://x.test/?keep=x&&utm_x=1&"),"https://x.test/?keep=x&&")
    def test_path_fragment_and_host_preserved(self): self.assertEqual(clean_url("https://user@x.test:8443/a%20b?utm_id=x#part"),"https://user@x.test:8443/a%20b#part")
    def test_custom_key(self): self.assertEqual(clean_url("https://x.test/?token=1&keep=2",{"token"}),"https://x.test/?keep=2")
    def test_no_change_returns_original(self):
        url="https://x.test/a%2Fb?keep=a%20b"; self.assertEqual(clean_url(url),url)
    def test_non_http_rejected(self):
        with self.assertRaises(ValueError): clean_url("ftp://x.test/file")
    def test_relative_rejected(self):
        with self.assertRaises(ValueError): clean_url("/relative/path")
    def test_invalid_port_rejected(self):
        with self.assertRaisesRegex(ValueError,"invalid port"): clean_url("https://x.test:99999/")
    def test_text_blank_lines_preserved(self): self.assertEqual(clean_text("https://x.test/?utm_x=1\n\n"),"https://x.test/\n\n")
    def test_hard_link_output_cannot_overwrite_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            source=Path(tmp)/"source.txt"; alias=Path(tmp)/"alias.txt"
            source.write_text("https://x.test/?utm_x=1\n",encoding="utf-8")
            try: os.link(source,alias)
            except OSError as exc: self.skipTest(f"hard links unavailable: {exc}")
            original=source.read_bytes()
            with redirect_stdout(StringIO()):
                self.assertEqual(main([str(source),str(alias)]),2)
            self.assertEqual(source.read_bytes(),original)

if __name__=="__main__": unittest.main()
