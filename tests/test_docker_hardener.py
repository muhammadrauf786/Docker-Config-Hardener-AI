import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from docker_hardener import analyze_dockerfile

class TestDockerHardener(unittest.TestCase):
    def setUp(self):
        self.bad_dockerfile = "Dockerfile.bad"
        with open(self.bad_dockerfile, 'w') as f:
            f.write("FROM ubuntu:latest\n")
            f.write("EXPOSE 8080\n")
            # Missing USER

    def tearDown(self):
        if os.path.exists(self.bad_dockerfile):
            os.remove(self.bad_dockerfile)

    def test_analyze_dockerfile(self):
        findings = analyze_dockerfile(self.bad_dockerfile)
        self.assertEqual(len(findings), 2)
        self.assertTrue(any("EXPOSE" in f for f in findings))
        self.assertTrue(any("Missing USER" in f for f in findings))

if __name__ == '__main__':
    unittest.main()
