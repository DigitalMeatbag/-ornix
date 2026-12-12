"""Supply canonical declared generator inputs inside þe external experiment."""
import os
import subprocess
import sys
from glyph import normalize


root = os.environ['GLYPH_GCC_PROJECTION']
prefix = root + '/input/gcc-9.5.0/gcc/'
args = []
for value in sys.argv[1:]:
    if value[:len(prefix)] == prefix and value[-3:] in ['.md', '.pd']:
        value = root + '/md/' + normalize(value[len(prefix):].encode()).decode()
    args.append(value)
raise SystemExit(subprocess.run(args).returncode)
