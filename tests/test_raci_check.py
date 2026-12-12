import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from raci_check import check, main, parse  # noqa: E402

CLEAN = "task,Sponsor,PM,Tech\nApprove,A,R,C\nBuild,I,A/R,R\n"


def run_cli(text, *extra):
    with tempfile.NamedTemporaryFile(
            "w", suffix=".csv", delete=False, encoding="utf-8") as f:
        f.write(text)
        name = f.name
    return subprocess.run(
        [sys.executable, str(ROOT / "raci_check.py"), name, *extra],
        capture_output=True, text=True)


class ParseTests(unittest.TestCase):
    def test_clean_parses(self):
        roles, tasks = parse(CLEAN)
        self.assertEqual(roles, ["Sponsor", "PM", "Tech"])
        self.assertEqual(len(tasks), 2)

    def test_bom_and_lowercase_letters(self):
        roles, tasks = parse("\ufefftask,A,B\nT,a/r,r\n")
        errors, _ = check(roles, tasks)
        self.assertEqual(errors, [])

    def test_empty_rejected(self):
        with self.assertRaises(ValueError):
            parse("")

    def test_header_only_rejected(self):
        with self.assertRaises(ValueError):
            parse("task,A,B\n")

    def test_wrong_first_header_rejected(self):
        with self.assertRaises(ValueError):
            parse("activity,A,B\nT,A,R\n")

    def test_one_role_rejected(self):
        with self.assertRaises(ValueError):
            parse("task,A\nT,A\n")

    def test_duplicate_role_rejected(self):
        with self.assertRaises(ValueError):
            parse("task,PM,PM\nT,A,R\n")

    def test_blank_role_rejected(self):
        with self.assertRaises(ValueError):
            parse("task,,PM\nT,A,R\n")

    def test_too_many_cells_rejected(self):
        with self.assertRaises(ValueError):
            parse("task,A,B\nT,A,R,extra\n")

    def test_short_row_padded(self):
        roles, tasks = parse("task,A,B\nT,A\n")
        errors, _ = check(roles, tasks)
        self.assertTrue(any("Responsible" in e for e in errors))


class CheckTests(unittest.TestCase):
    def errors(self, text):
        return check(*parse(text))

    def test_two_accountable_is_error(self):
        errors, _ = self.errors("task,A,B\nT,A,A\n")
        self.assertTrue(any("2 Accountable" in e for e in errors))

    def test_no_accountable_is_error(self):
        errors, _ = self.errors("task,A,B\nT,R,C\n")
        self.assertTrue(any("nobody is Accountable" in e for e in errors))

    def test_no_responsible_is_error(self):
        errors, _ = self.errors("task,A,B\nT,A,C\n")
        self.assertTrue(any("nobody is Responsible" in e for e in errors))

    def test_invalid_letter_is_error(self):
        errors, _ = self.errors("task,A,B\nT,A,X\n")
        self.assertTrue(any("'X'" in e for e in errors))

    def test_ar_counts_as_both(self):
        errors, warnings = self.errors("task,A,B\nT,A/R,I\n")
        self.assertEqual(errors, [])

    def test_duplicate_task_is_error_once(self):
        errors, _ = self.errors("task,A,B\nT,A,R\nT,A,R\n")
        self.assertEqual(sum("appears" in e for e in errors), 1)

    def test_blank_task_is_error(self):
        errors, _ = self.errors("task,A,B\n,A,R\n")
        self.assertTrue(any("blank task" in e for e in errors))

    def test_many_consulted_warns(self):
        errors, warnings = self.errors(
            "task,A,B,C,D,E,F\nT,A,R,C,C,C,C\n")
        self.assertEqual(errors, [])
        self.assertTrue(any("Consulted" in w for w in warnings))

    def test_nobody_informed_warns(self):
        _, warnings = self.errors("task,A,B\nT,A,R\n")
        self.assertTrue(any("Informed" in w for w in warnings))

    def test_accountable_overload_warns(self):
        rows = "\n".join(f"T{i},A,R,I" for i in range(6))
        _, warnings = self.errors(f"task,A,B,C\n{rows}\n")
        self.assertTrue(any("Accountable for 6" in w for w in warnings))


class CliTests(unittest.TestCase):
    def test_clean_exit_0(self):
        r = run_cli(CLEAN)
        self.assertEqual(r.returncode, 0)
        self.assertIn("Verdict: READY", r.stdout)

    def test_broken_exit_1(self):
        r = run_cli("task,A,B\nT,A,A\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("NOT READY", r.stdout)

    def test_missing_file_exit_2(self):
        r = subprocess.run(
            [sys.executable, str(ROOT / "raci_check.py"), "/no/such.csv"],
            capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)

    def test_bad_input_exit_2(self):
        self.assertEqual(run_cli("hello\n").returncode, 2)

    def test_json_output(self):
        r = run_cli(CLEAN, "--json")
        data = json.loads(r.stdout)
        self.assertEqual(data["verdict"], "READY")
        self.assertEqual(data["tasks"], 2)

    def test_strict_warnings_exit_1(self):
        r = run_cli("task,A,B\nT,A,R\n", "--strict")
        self.assertEqual(r.returncode, 1)

    def test_report_written(self):
        with tempfile.TemporaryDirectory() as d:
            report = Path(d) / "report.md"
            r = run_cli(CLEAN, "--report", str(report))
            self.assertEqual(r.returncode, 0)
            self.assertIn("READY", report.read_text())

    def test_report_bad_path_exit_2_no_traceback(self):
        r = run_cli(CLEAN, "--report", "/no/such/dir/report.md")
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("Traceback", r.stderr)

    def test_shipped_examples(self):
        clean = subprocess.run(
            [sys.executable, str(ROOT / "raci_check.py"),
             str(ROOT / "examples/clean-raci.csv")],
            capture_output=True, text=True)
        broken = subprocess.run(
            [sys.executable, str(ROOT / "raci_check.py"),
             str(ROOT / "examples/broken-raci.csv")],
            capture_output=True, text=True)
        self.assertEqual(clean.returncode, 0)
        self.assertEqual(broken.returncode, 1)
        self.assertIn("8", broken.stdout)

    def test_demo_script(self):
        r = subprocess.run(["sh", str(ROOT / "examples/demo.sh")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        self.assertIn("READY", r.stdout)
        self.assertIn("NOT READY", r.stdout)

    def test_wrapper_via_python(self):
        r = subprocess.run(
            [sys.executable, str(ROOT / "raci-check"),
             str(ROOT / "examples/clean-raci.csv")],
            capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(r.returncode, 0)

    def test_help(self):
        r = subprocess.run(
            [sys.executable, str(ROOT / "raci_check.py"), "--help"],
            capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        self.assertIn("--strict", r.stdout)


if __name__ == "__main__":
    unittest.main()
