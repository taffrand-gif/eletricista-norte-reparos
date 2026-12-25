#!/usr/bin/env python3
"""Tests déterministes du lot FAQ ENR, sans écriture dans les snapshots."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location('enr_faq', Path(__file__).with_name('enr_faqpage_jsonld_20261225.py'))
enr_faq = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(enr_faq)


class FaqTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.originals = enr_faq.source_snapshots(ROOT)

    def test_payload_parity_and_word_range(self):
        for url, pairs in enr_faq.FAQS.items():
            payload = enr_faq.payload_for(url)
            enr_faq.validate_payload(payload, url)
            self.assertGreaterEqual(len(pairs), 4)
            self.assertLessEqual(len(pairs), 6)
            for pair in payload['mainEntity']:
                answer = pair['acceptedAnswer']['text']
                self.assertGreaterEqual(len(answer.split()), 40, url)
                self.assertLessEqual(len(answer.split()), 80, url)
                self.assertEqual(pair['name'], next(q for q, a in pairs if a == answer))

    def test_injection_preserves_all_other_bytes_and_is_idempotent(self):
        relative = 'client/public/quem-assina-ficha-eletrotecnica.html'
        url = enr_faq.norm_route(relative)
        original = enr_faq.without_injection(self.originals[relative], url)
        injected = enr_faq.inject(original, url)
        enr_faq.validate_injection(original, injected, url)
        self.assertEqual(enr_faq.inject(injected, url), injected)
        self.assertEqual(enr_faq.inject(original, url), injected)

    def test_existing_faq_is_skipped(self):
        relative = 'client/public/quem-assina-ficha-eletrotecnica.html'
        url = enr_faq.norm_route(relative)
        original = enr_faq.inject(self.originals[relative], url)
        self.assertTrue(enr_faq.has_faqpage(original))
        self.assertEqual(enr_faq.inject(original, url), original)

    def test_noindex_rejected(self):
        relative = 'client/public/contacto.html'
        original = self.originals[relative]
        changed = original.replace('</head>', '<meta name="robots" content="noindex">\n</head>', 1)
        with self.assertRaises(ValueError):
            enr_faq.inject(changed, enr_faq.norm_route(relative))

    def test_wrong_audit_target_rejected(self):
        relative = 'client/public/contacto.html'
        url = enr_faq.norm_route(relative)
        with self.assertRaises(KeyError):
            enr_faq.inject(self.originals[relative], url.replace('contacto', 'noindex-wrong'))

    def test_index_faq_does_not_require_main_footer(self):
        relative = 'client/public/indice-a-z-p7.html'
        url = enr_faq.norm_route(relative)
        original = enr_faq.without_injection(self.originals[relative], url)
        injected = enr_faq.inject(original, url)
        enr_faq.validate_injection(original, injected, url)
        self.assertNotIn('</main>', original)
        self.assertNotIn('</footer>', original)


if __name__ == '__main__':
    unittest.main()
