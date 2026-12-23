# -*- coding: utf-8 -*-
"""给缺音频的例句批量合成日语语音：edge-tts 合成 -> PyAV 压到 24kbps mono 存进 v\\"""
import asyncio, io, json, os, sys, time
import edge_tts, av

VOICE = 'ja-JP-NanamiNeural'
V = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'v')
LIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'miss_sents.json')
BITRATE = 24000


def h36(s):
    # 与 app 的 h36 一致：按 UTF-16 码元遍历（生僻字是非 BMP，不能按码点算）
    b = s.encode('utf-16-le')
    units = [b[i] | (b[i + 1] << 8) for i in range(0, len(b), 2)]
    h = 2166136261
    for u in units:
        h = (h ^ u) & 0xFFFFFFFF
        h = (h * 16777619) & 0xFFFFFFFF
    x = h
    d = '0123456789abcdefghijklmnopqrstuvwxyz'
    if x == 0:
        return '0'
    o = ''
    while x:
        o = d[x % 36] + o
        x //= 36
    return o


def transcode(data, out):
    inp = av.open(io.BytesIO(data), 'r')
    tmp = out + '.tmp'
    ob = av.open(tmp, 'w', format='mp3')
    st = ob.add_stream('libmp3lame', rate=24000)
    st.bit_rate = BITRATE
    st.layout = 'mono'
    for fr in inp.decode(audio=0):
        fr.pts = None
        for p in st.encode(fr):
            ob.mux(p)
    for p in st.encode(None):
        ob.mux(p)
    ob.close()
    inp.close()
    os.replace(tmp, out)


async def one(text, sem, stat):
    out = os.path.join(V, h36(text) + '.mp3')
    if os.path.exists(out) and os.path.getsize(out) > 500:
        stat['skip'] += 1
        return
    async with sem:
        for attempt in range(4):
            try:
                data = b''
                async for ch in edge_tts.Communicate(text, VOICE).stream():
                    if ch['type'] == 'audio':
                        data += ch['data']
                if not data:
                    raise RuntimeError('empty audio')
                transcode(data, out)
                stat['ok'] += 1
                stat['bytes'] += os.path.getsize(out)
                return
            except Exception as e:
                if attempt == 3:
                    stat['fail'] += 1
                    with open(os.path.join(os.path.dirname(LIST), 'voice_fail.txt'), 'a', encoding='utf-8') as f:
                        f.write(text + '\t' + repr(e) + '\n')
                else:
                    await asyncio.sleep(1.2 * (attempt + 1))


async def main():
    sents = json.load(io.open(LIST, encoding='utf-8'))
    lim = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    if lim:
        sents = sents[:lim]
    sem = asyncio.Semaphore(8)
    stat = {'ok': 0, 'skip': 0, 'fail': 0, 'bytes': 0}
    t0 = time.time()
    tasks = [asyncio.create_task(one(s, sem, stat)) for s in sents]
    done = 0
    for t in asyncio.as_completed(tasks):
        await t
        done += 1
        if done % 100 == 0:
            print('  %d/%d ok=%d fail=%d %.1fKB avg %.0fs' % (
                done, len(sents), stat['ok'], stat['fail'],
                stat['bytes'] / 1024.0, time.time() - t0), flush=True)
    print('DONE', stat, 'files', len(os.listdir(V)), '%.1fs' % (time.time() - t0))


asyncio.run(main())
