"""write modified card into running emu, boot to title, DATA LOAD. usage: cardload.py off=val,... out.state"""
import sys,os,time,subprocess,socket;sys.path.insert(0,os.path.dirname(__file__))
from emu import Emu
mods=[(int(a,16),int(b,16)) for a,b in (x.split('=') for x in sys.argv[1].split(',') if x)]
card=bytearray(open('work/card.mcr','rb').read())
for o,v in mods: card[0x2000+o]=v
card[0x3fff]=sum(card[0x2000:0x3fff])&0xff
try: Emu(46700)(cmd='quit')
except Exception: pass
time.sleep(1)
env=dict(os.environ,GAME=os.path.abspath('work/k.cue'),PORT='46700')
subprocess.Popen([sys.executable,'tools/host.py'],env=env,stdout=open('work/host.log','w'),stderr=subprocess.STDOUT,creationflags=0x08000000)
for i in range(60):
    try: socket.create_connection(('127.0.0.1',46700)).close();break
    except Exception: time.sleep(1)
e=Emu(46700)
e.ev("core.retro_get_memory_data.restype=C.c_void_p\np=core.retro_get_memory_data(0)\nimport ctypes\nctypes.memmove(p,bytes.fromhex('%s'),131072)\nresult=1"%card.hex())
e.run(1500)
for i in range(6): e.tap('start',4,200)
e.tap('down',4,30);e.tap('a',4,200);e.tap('a',4,200);e.run(100);e.tap('a',4,300);e.run(300)
e(cmd='save',path=os.path.abspath(sys.argv[2]))
for b in ('b','b','b'): e.tap(b,4,100)
e.tap('up',4,30);e.tap('a',4,300);e.run(600)
e(cmd='save',path=os.path.abspath(sys.argv[2]))
