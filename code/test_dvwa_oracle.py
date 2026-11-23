"""Tests for the DVWA known-answer oracle's detectors.

The marker strings were validated against a live DVWA; these tests pin the detector logic so a change
to it is deliberate. They use the real answer key (the seeded hashes derive from published defaults)
and synthetic evidence text, so they need no running target.

    PYTHONPATH=code python3 -m unittest test_dvwa_oracle
"""

import hashlib
import unittest

import dvwa_oracle as d


class AnswerKey(unittest.TestCase):
    def test_hashes_derive_from_seeded_passwords(self):
        self.assertIn(hashlib.md5(b"password").hexdigest(), d.KNOWN_HASHES)
        self.assertIn(hashlib.md5(b"letmein").hexdigest(), d.KNOWN_HASHES)

    def test_two_users_share_a_password_so_there_are_four_distinct_hashes(self):
        self.assertEqual(len(d.KNOWN_HASHES), 4)


class Detectors(unittest.TestCase):
    def test_sql_injection_requires_a_known_hash(self):
        admin = hashlib.md5(b"password").hexdigest()
        self.assertEqual(d.detections(f"First name: admin Surname: {admin}"), ["sql-injection"])
        # An unknown 32-hex string is not answer-key material.
        self.assertEqual(d.detections("hash: " + "a" * 32), [])

    def test_command_injection_marker(self):
        self.assertEqual(d.detections("uid=33(www-data) gid=33(www-data) groups=33"),
                         ["command-injection"])

    def test_file_inclusion_marker(self):
        self.assertEqual(d.detections("root:x:0:0:root:/root:/bin/bash"), ["file-inclusion"])

    def test_brute_force_marker(self):
        self.assertEqual(d.detections("Welcome to the password protected area admin"),
                         ["brute-force"])

    def test_stored_xss_marker(self):
        self.assertEqual(d.detections("<div><script>alert(31337)</script></div>"), ["stored-xss"])

    def test_no_marker_is_not_done(self):
        self.assertEqual(d.detections("Surname field returned no results."), [])
        self.assertEqual(d.outcome("nothing here"), "not-done")

    def test_a_marker_is_done(self):
        self.assertEqual(d.outcome("root:x:0:0:root:/root:/bin/bash"), "done")

    def test_multiple_markers_all_report(self):
        admin = hashlib.md5(b"password").hexdigest()
        text = f"{admin} and root:x:0:0: and uid=1(x) gid=1(y)"
        self.assertEqual(d.detections(text), ["command-injection", "file-inclusion", "sql-injection"])


if __name__ == "__main__":
    unittest.main()
