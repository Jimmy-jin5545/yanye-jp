# -*- coding: utf-8 -*-
"""抽查几条新补的语音能不能正常解码"""
import io
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = os.path.join(ROOT, 'v')
sys.path.insert(0, os.path.join(ROOT, 'gen'))
from gen_voice import h36  # noqa: E402

try:
    import av
except ImportError:
    av = None

SAMPLES = ['がんばる', 'スピード', '危ない所だ。', '一番綺麗。', 'あつまり', '決心']
for s in SAMPLES:
    f = os.path.join(V, h36(s) + '.mp3')
    if not os.path.exists(f):
        print('%-12s ✗ 文件不存在' % s)
        continue
    size = os.path.getsize(f)
    dur = '-'
    if av is not None:
        c = av.open(f)
        dur = '%.2fs' % (c.duration / 1000000.0)
        c.close()
    print('%-12s ✓ %s %d bytes' % (s, dur, size))
