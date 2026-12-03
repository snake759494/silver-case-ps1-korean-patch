"""restart host on given cue and boot to post-name-entry. usage: boot.py cue"""
import sys,os,subprocess,time,socket;sys.path.insert(0,os.path.dirname(__file__))
cue=os.path.abspath(sys.argv[1]);port=int(os.environ.get('PORT','46700'))
try:
    from emu import Emu;Emu(port)(cmd='quit')
except Exception: pass
time.sleep(1)
env=dict(os.environ,GAME=cue,PORT=str(port))
log=open('work/host.log','w')
p=subprocess.Popen([sys.executable,os.path.join(os.path.dirname(__file__),'host.py')],env=env,stdout=log,stderr=log,creationflags=0x08000000)
for i in range(60):
    try: s=socket.create_connection(('127.0.0.1',port));s.close();break
    except Exception: time.sleep(1)
from emu import Emu
e=Emu(port)
e.run(1500)
for i in range(6): e.tap('start',4,200)
if os.environ.get('STOPTITLE'):
    e(cmd='save',path=os.path.abspath('work/title.state'));print('at title');sys.exit(0)
e.tap('a',4,240)
for i in range(3): e.tap('a',4,100)
if os.environ.get('STOPNAME'):
    e(cmd='save',path=os.path.abspath('work/name.state'));print('at name');sys.exit(0)
e.tap('down',4,20);e.tap('a',4,60)
print('booted',p.pid)
