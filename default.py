"""Runs a script of the District skin: RunScript(script.district.helper,<script>[,<argument>...])

script: one of SCRIPTS, the module resources/lib/district_<script>.py; its main() gets the arguments.
"""
import importlib
import os
import sys

import xbmc

SCRIPTS = ('choose', 'ground', 'keyboard', 'letter', 'next', 'owncolour', 'reset', 'service', 'slots', 'snow', 'spoiler')

if __name__ == '__main__':
    script = sys.argv[1] if len(sys.argv) > 1 else ''
    if script in SCRIPTS:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'resources', 'lib'))
        importlib.import_module('district_' + script).main(sys.argv[2:])
    else:
        xbmc.log('script.district.helper: no script "%s"' % script, xbmc.LOGWARNING)
