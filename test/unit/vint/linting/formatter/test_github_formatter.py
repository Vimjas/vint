import unittest
from pathlib import Path

from test.asserting.formatter import FormatterAssertion
from vint.linting.formatter.github_formatter import GitHubFormatter
from vint.linting.level import Level


class TestGitHubFormatter(FormatterAssertion, unittest.TestCase):
    def test_format_violations(self):
        formatter = GitHubFormatter()

        violations = [
            {
                'name': 'ProhibitSomethingDangerous',
                'level': Level.ERROR,
                'description': 'this code is tooooo dangerous',
                'reference': 'you',
                'position': {
                    'line': 11,
                    'column': 21,
                    'path': Path('path', 'to', 'file2')
                },
            },
            {
                'name': 'ProhibitSomethingEvil',
                'level': Level.WARNING,
                'description': 'this code is tooooo evil',
                'reference': 'me',
                'position': {
                    'line': 1,
                    'column': 2,
                    'path': Path('path', 'to', 'file1')
                },
            },
        ]

        expected_output = """\
::warning file=path/to/file1,line=1,col=2,title=ProhibitSomethingEvil::this code is tooooo evil (see me)
::error file=path/to/file2,line=11,col=21,title=ProhibitSomethingDangerous::this code is tooooo dangerous (see you)\
"""

        self.assertFormattedViolations(formatter, violations, expected_output)


    def test_format_violations_with_style_problem_and_escaped_values(self):
        formatter = GitHubFormatter()

        violations = [
            {
                'name': 'Prohibit,Something:Stylish',
                'level': Level.STYLE_PROBLEM,
                'description': 'first line\nsecond line with 100%',
                'reference': 'guide, section: 1',
                'position': {
                    'line': 7,
                    'column': 9,
                    'path': 'path,to/file:one'
                },
            },
        ]

        expected_output = """\
::notice file=path%2Cto/file%3Aone,line=7,col=9,title=Prohibit%2CSomething%3AStylish::first line%0Asecond line with 100%25 (see guide, section: 1)\
"""

        self.assertFormattedViolations(formatter, violations, expected_output)


if __name__ == '__main__':
    unittest.main()
