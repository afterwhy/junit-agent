from pathlib import Path
from unittest import TestCase

from infra.gradle import GradleBuildOutcome
from infra.gradle import determine_gradle_build_outcome
from infra.gradle import extract_gradle_errors


class Test(TestCase):
    def setUp(self):
        tests_dir = Path(__file__).parent
        self.test_data_dir = tests_dir / "test_data" / "gradle"

    def _read_test_file(self, filename) -> str:
        filepath = self.test_data_dir / filename
        self.assertTrue(filepath.exists(), f"Test file {filename} not found")
        return filepath.read_text()

    def _test_determine_gradle_build(self, filepath: str, expected: GradleBuildOutcome):
        # given
        content = self._read_test_file(filepath)
        # when
        result = determine_gradle_build_outcome(content)
        # then
        self.assertEqual(expected, result)

    def test_determine_gradle_build_outcome_success(self):
        self._test_determine_gradle_build("success.txt", GradleBuildOutcome.SUCCESS)

    def test_determine_gradle_build_outcome_failure_compilation(self):
        self._test_determine_gradle_build("compilation_error.txt", GradleBuildOutcome.FAILURE_COMPILATION)

    def test_determine_gradle_build_outcome_test_failure_compilation(self):
        self._test_determine_gradle_build("test_compilation_error.txt", GradleBuildOutcome.FAILURE_TEST_COMPILATION)

    def test_determine_gradle_build_outcome_test_unknown_failure(self):
        self._test_determine_gradle_build("test_unknown_failure.txt", GradleBuildOutcome.FAILURE_UNKNOWN)

    def _test_extract_gradle_errors(self, filepath: str, expected: str):
        # given
        content = self._read_test_file(filepath)
        # when
        result = extract_gradle_errors(content)
        # then
        self.assertEqual(expected, result)

    def test_extract_gradle_errors_success(self):
        expected = self._read_test_file("success.txt")
        self._test_extract_gradle_errors("success.txt", expected)

    def test_extract_gradle_errors_compilation_error(self):
        expected = """Execution failed for task ':compileJava'.
> Compilation failed; see the compiler output below.
  D:\\Programming\\ai\\agents\\junit-agent\\examples\\java-app\\src\\main\\java\\org\\example\\MyService.java:5: error: cannot find symbol
          if (c == 0) {
              ^
    symbol:   variable c
    location: class MyService
  1 error"""
        self._test_extract_gradle_errors("compilation_error.txt", expected)
