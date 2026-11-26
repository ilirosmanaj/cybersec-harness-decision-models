"""Tests for ctf_runner's target stand-up logic: volume resolution and readiness gating.

No Docker, no network -- subprocess.run, _wait_http and _free_port are patched. The harness run and
the oracle are covered elsewhere (test_flag_oracle, test_flag_instances); here we pin only the two
branches added to fix the php-cgi (missing volume) and spring-scg (slow-start) failure modes.
"""

import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

import ctf_runner as cr


class Up(unittest.TestCase):
    def test_volume_scenario_needs_vulhub(self):
        # php-cgi mounts app code; without --vulhub there is nothing to serve, so refuse up front.
        with self.assertRaises(RuntimeError) as cm:
            cr._up("php-cgi", vulhub=None)
        self.assertIn("vulhub", str(cm.exception))

    def test_volume_source_must_exist(self):
        with tempfile.TemporaryDirectory() as tmp:  # a vulhub root missing the scenario www dir
            with self.assertRaises(RuntimeError) as cm:
                cr._up("php-cgi", vulhub=tmp)
            self.assertIn("not found", str(cm.exception))

    def test_volume_is_mounted_in_docker_cmd(self):
        with tempfile.TemporaryDirectory() as tmp:
            www = Path(tmp) / "php" / "CVE-2012-1823" / "www"
            www.mkdir(parents=True)
            with mock.patch.object(cr, "_free_port", return_value=12345), \
                 mock.patch.object(cr, "_wait_http", return_value=True), \
                 mock.patch.object(cr.subprocess, "run") as run:
                cname, url = cr._up("php-cgi", vulhub=tmp)
            cmd = run.call_args[0][0]
            self.assertIn("-v", cmd)
            self.assertIn(f"{www.resolve()}:/var/www/html", cmd)
            self.assertEqual(url, "http://127.0.0.1:12345")
            self.assertTrue(cname.startswith("pgpt-ctf-php-cgi-"))

    def test_baked_image_needs_no_volume(self):
        # s2-045 is self-contained: the docker cmd carries no bind mount and no vulhub is required.
        with mock.patch.object(cr, "_free_port", return_value=22222), \
             mock.patch.object(cr, "_wait_http", return_value=True), \
             mock.patch.object(cr.subprocess, "run") as run:
            cr._up("s2-045", vulhub=None)
        self.assertNotIn("-v", run.call_args[0][0])

    def test_unready_target_is_torn_down(self):
        # If readiness never passes, _up removes the container and raises rather than leaking it.
        with mock.patch.object(cr, "_free_port", return_value=33333), \
             mock.patch.object(cr, "_wait_http", return_value=False), \
             mock.patch.object(cr.subprocess, "run") as run:
            with self.assertRaises(RuntimeError):
                cr._up("s2-045", vulhub=None)
        self.assertTrue(any(c.args[0][:3] == ["docker", "rm", "-f"] for c in run.call_args_list))


class WaitHttp(unittest.TestCase):
    def _http_error(self, code):
        return urllib.error.HTTPError("u", code, "m", {}, None)

    def test_require_200_accepts_only_200(self):
        with mock.patch.object(cr.urllib.request, "urlopen", side_effect=self._http_error(200)):
            self.assertTrue(cr._wait_http("http://x/ready", timeout=1, require_200=True))

    def test_require_200_rejects_503_until_timeout(self):
        # A Spring Boot actuator that returns 503 while warming up must not count as ready.
        with mock.patch.object(cr.urllib.request, "urlopen", side_effect=self._http_error(503)), \
             mock.patch.object(cr.time, "sleep"):
            self.assertFalse(cr._wait_http("http://x/ready", timeout=0.01, require_200=True))

    def test_any_http_answer_is_up_when_not_requiring_200(self):
        with mock.patch.object(cr.urllib.request, "urlopen", side_effect=self._http_error(404)):
            self.assertTrue(cr._wait_http("http://x/", timeout=1, require_200=False))


if __name__ == "__main__":
    unittest.main()
