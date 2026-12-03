import sys,re
d=open(sys.argv[1],'rb').read()
pat=re.compile(rb'(?:[\x81-\x9f\xe0-\xef][\x40-\x7e\x80-\xfc]){6,}')
hits=[(m.start(),m.group()) for m in pat.finditer(d)]
print(len(hits))
import collections
b=collections.Counter(h[0]>>20 for h in hits)
print(sorted(b.items())[:60])
for o,s in hits[:int(sys.argv[2])]:
    try: print(hex(o),s.decode('cp932')[:60])
    except: pass
