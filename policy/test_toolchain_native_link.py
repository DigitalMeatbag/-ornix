"""Native link command inventory and serial bounds."""
import asyncio
import unittest
from toolchain_native_link import ADDITIONAL, OBJECTS, FOLDERS, link_plan, probes, rebuild
from glyph import normalize


class Links(unittest.TestCase):
    def test_plan(self):
        objects = sorted(ADDITIONAL | OBJECTS)
        units = [('group', k) for k in objects]
        tools = {name: dict(units=units[:125]) for name in FOLDERS}
        tools['ld'] = dict(units=units[-134:])
        closure = dict(tools=tools, additional=units[125:], missing_maps=[])
        links = link_plan(closure)
        self.assertEqual(links['ld'], objects[-134:])
        self.assertRaises(ValueError, link_plan, dict(closure, missing_maps=['ld']))
        self.assertRaises(ValueError, link_plan, dict(closure, additional=units[124:]))
        commands = []

        async def check(key, cmd, *args):
            self.assertLess(len(cmd.encode()), 925)
            self.assertEqual(normalize(cmd.encode()), cmd.encode())
            self.assertNotIn('\n', cmd)
            commands.append((key, cmd))

        outputs = asyncio.run(rebuild(dict(links=links, resolved={}), check))
        self.assertEqual(outputs, probes.FILES | set(tools) | {'build.log'})
        for tool, selected in links.items():
            pieces = [s for key, s in commands if key == 'ARGS_' + tool]
            self.assertEqual([v for s in pieces for v in s.split() if v[-2:] == '.o'], selected)
            self.assertEqual(sum(key == 'LINK_' + tool for key, _ in commands), 1)
