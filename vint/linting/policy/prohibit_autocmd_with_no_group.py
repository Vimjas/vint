import re
from vint.ast.node_type import NodeType
from vint.linting.level import Level
from vint.linting.policy.abstract_policy import AbstractPolicy
from vint.linting.policy_registry import register_policy
from vint.ast.dictionary.autocmd_events import AutoCmdEvents


@register_policy
class ProhibitAutocmdWithNoGroup(AbstractPolicy):
    description = 'autocmd should execute in an augroup or execute with a group'
    reference = ':help :autocmd'
    level = Level.WARNING

    is_inside_of_augroup = False


    def listen_node_types(self):
        return [NodeType.EXCMD]


    def is_valid(self, node, lint_context):
        """ Whether the specified node is valid.

        autocmd family should be called with any groups.
        """

        # https://github.com/Vimjas/vint/issues/359
        path_obj = lint_context.get("path")
        if path_obj and getattr(path_obj, "parts", None):
            if "ftdetect" in path_obj.parts:
                return True

        # noed.ea.cmd is empty when line jump command such as 1
        cmd_name = node['ea']['cmd'].get('name', None)

        is_autocmd = cmd_name == 'autocmd'
        if is_autocmd and not self.is_inside_of_augroup:
            matched = re.match(r'au(?:tocmd)?!?\s+(\S+)', node['str'])

            if not matched:
                # Looks like autocmd with a bang
                return True

            has_group = any(x and x.upper() not in AutoCmdEvents for x in matched.group(1).split(','))
            return has_group

        is_augroup = cmd_name == 'augroup'
        if is_augroup:
            matched = re.match(r'aug(?:roup)?\s+[eE][nN][dD]$', node['str'])
            is_augroup_end = bool(matched)
            self.is_inside_of_augroup = not is_augroup_end

        return True
