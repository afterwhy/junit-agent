from pathlib import Path
from unittest import TestCase

from src.junit_agent.infra.gradle import GradleBuildOutcome
from src.junit_agent.infra.gradle import determine_gradle_build_outcome


class Test(TestCase):
    def setUp(self):
        tests_dir = Path(__file__).parent
        self.test_data_dir = tests_dir / "test_data" / "gradle"

    def _read_test_file(self, filename):
        filepath = self.test_data_dir / filename
        self.assertTrue(filepath.exists(), f"Test file {filename} not found")
        return filepath.read_text()

    def _test(self, filepath: str, expected: GradleBuildOutcome):
        # given
        content = self._read_test_file(filepath)
        # when
        result = determine_gradle_build_outcome(content)
        # then
        self.assertEqual(result, expected)

    def test_determine_gradle_build_outcome_success(self):
        self._test("success.txt", GradleBuildOutcome.SUCCESS)

    def test_determine_gradle_build_outcome_failure_compilation(self):
        self._test("compilation_error.txt", GradleBuildOutcome.FAILURE_COMPILATION)

    def test_determine_gradle_build_outcome_test_failure_compilation(self):
        self._test("test_compilation_error.txt", GradleBuildOutcome.FAILURE_TEST_COMPILATION)

    def test_determine_gradle_build_outcome_test_unknown_failure(self):
        self._test("test_unknown_failure.txt", GradleBuildOutcome.FAILURE_UNKNOWN)
