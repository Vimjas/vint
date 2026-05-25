from typing import List, Dict, Any  # noqa: F401
from pathlib import Path

from vint.linting.formatter.abstract_formatter import AbstractFormatter
from vint.linting.level import Level


GITHUB_COMMAND_FOR_LEVEL = {
    Level.ERROR: 'error',
    Level.WARNING: 'warning',
    Level.STYLE_PROBLEM: 'notice',
}


class GitHubFormatter(AbstractFormatter):
    def format_violations(self, violations):  # type: (List[Dict[str, Any]]) -> str
        sorted_violations = _sort_violations(violations)
        formatted_lines = map(self.format_violation, sorted_violations)

        return '\n'.join(formatted_lines)


    def format_violation(self, violation):  # type: (Dict[str, Any]) -> str
        command = GITHUB_COMMAND_FOR_LEVEL[violation['level']]
        properties = _format_properties(violation)
        message = _format_message(violation)

        return '::{command} {properties}::{message}'.format(
            command=command,
            properties=properties,
            message=message,
        )



def _format_properties(violation):
    file_path = Path(violation['position']['path'])
    properties = [
        ('file', file_path),
        ('line', violation['position']['line']),
        ('col', violation['position']['column']),
        ('title', violation['name']),
    ]

    return ','.join([
        '{key}={value}'.format(key=key, value=_escape_property(value))
        for key, value in properties
    ])



def _format_message(violation):
    message = '{description} (see {reference})'.format(
        description=violation['description'],
        reference=violation['reference'],
    )
    return _escape_data(message)



def _escape_property(value):
    return _escape_data(value).replace(':', '%3A').replace(',', '%2C')



def _escape_data(value):
    return _to_command_value(value).replace('%', '%25').replace('\r', '%0D').replace('\n', '%0A')



def _to_command_value(value):
    return '{0}'.format(value)



def _sort_violations(violations):
    return sorted(violations, key=lambda violation: (violation['position']['path'],
                                                     violation['position']['line']))
