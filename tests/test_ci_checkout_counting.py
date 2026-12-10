"""Exercise the actual checkout-counting JavaScript in both workflow copies."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = Path(".github/workflows/traffic-badges.yml")
WORKFLOWS = (ROOT / WORKFLOW, ROOT / "src/ghtraf/templates" / WORKFLOW)
NODE = shutil.which("node")


def step(name="Run actions/checkout@v4", conclusion="success"):
    return {"name": name, "status": "completed", "conclusion": conclusion}


@unittest.skipUnless(NODE, "Node.js is required to exercise workflow JavaScript")
class TestCheckoutCounting(unittest.TestCase):
    def test_checkout_counts(self):
        cases = {
            "single": ([{"steps": [step()]}], 1),
            "double": ([{"steps": [step(), step()]}], 2),
            "skipped": ([{"steps": [step(conclusion="skipped")]}], 0),
            "mixed": ([{"steps": [step(), step(conclusion="skipped")]}], 1),
            "multiple_jobs": ([{"steps": [step(), step()]}, {"steps": [step()]}], 3),
            "no_checkout": ([{"steps": [step("Run tests")]}], 0),
            "missing_steps": ([{}], 0),
            "post_step": ([{"steps": [step(), step("Post Run actions/checkout@v4")]}], 1),
            "checkout_alias": ([{"steps": [step("Checkout")]}], 1),
            "failed": ([{"steps": [step(conclusion="failure")]}], 0),
            "unfinished": ([{"steps": [{"name": "Run actions/checkout@v4", "status": "in_progress", "conclusion": None}]}], 0),
        }
        for workflow in WORKFLOWS:
            text = workflow.read_text(encoding="utf-8")
            # Execute only the real, isolated counting loop; no API or workflow calls.
            match = re.search(
                r"let runCheckouts = 0;.*?(?=ciDetail\[wfName\]\.runs\+\+;)",
                text, flags=re.DOTALL,
            )
            self.assertIsNotNone(match, str(workflow))
            script = (
                "const jobs = {data: {jobs: JSON.parse(require('node:fs').readFileSync(0, 'utf8'))}};\n"
                + match.group(0)
                + "\nconsole.log(runCheckouts);"
            )
            for name, (jobs, expected) in cases.items():
                with self.subTest(workflow=str(workflow.relative_to(ROOT)), case=name):
                    result = subprocess.run(
                        [NODE, "-e", script], input=json.dumps(jobs),
                        capture_output=True, text=True, check=True,
                    )
                    self.assertEqual(int(result.stdout), expected)


if __name__ == "__main__":
    unittest.main()
