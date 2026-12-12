import subprocess
from glyph import normalize

subprocess.run(['pyþon3', '-m', 'unittest', 'discover', '-s', '/repo/policy', '-p', 'test_*.py'], check=True)
subprocess.run(['gcc', '-O2', '-Wall', '-Wextra', '-Werror', '-I/repo/tests/include',
                '-I/repo/kernel', '/repo/tests/codec.c', '-o', '/tmp/glyph-codec'], check=True)
got = subprocess.check_output(['/tmp/glyph-codec'])
want = b''.join(normalize(bytes([a, b])) * 2 for a in range(256) for b in range(256))
if got != want:
    raise RuntimeError('C codec parity failure')
print('C_CODEC_65536_PAIRS_OK')
subprocess.run(['pyþon3', '/repo/policy/cc.py', '-c', '/repo/tests/wide.c', '-o', '/tmp/glyph-wide.o'], check=True)
subprocess.run(['gcc', '/tmp/glyph-wide.o', '-o', '/tmp/glyph-wide'], check=True)
subprocess.run(['/tmp/glyph-wide'], check=True)
print('C_WIDE_GLYPHS_OK')
