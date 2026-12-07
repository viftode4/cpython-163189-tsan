# Does Buffered*.detach() racing close()/flush()/write() crash a free-threaded build with no patches?  usage: detach_close.py MODE SECONDS
import io, os, sys, threading, time, tempfile, sys
mode = sys.argv[1]; dur = float(sys.argv[2])
d = tempfile.mkdtemp(); p = os.path.join(d, 'f')
open(p, 'wb').write(b'x' * 4096)
mk = {'writer': lambda: io.BufferedWriter(io.FileIO(p, 'r+')),
      'reader': lambda: io.BufferedReader(io.FileIO(p, 'r')),
      'random': lambda: io.BufferedRandom(io.FileIO(p, 'r+'))}[mode.split(':')[0]]
ops = mode.split(':')[1].split(',')   # e.g. close,detach  or close,write
slot = [mk()]
end = time.time() + dur
def w(op):
    while time.time() < end:
        o = slot[0]
        try:
            if op == 'close': o.close()
            elif op == 'detach': o.detach()
            elif op == 'write': o.write(b'abc')
            elif op == 'read': o.read(10)
            elif op == 'flush': o.flush()
            elif op == 'seek': o.seek(0)
        except Exception: pass
        if op in ('close', 'detach'):
            slot[0] = mk()
ts = [threading.Thread(target=w, args=(o,)) for o in ops for _ in range(2)]
[t.start() for t in ts]; [t.join() for t in ts]
print('ok')
