import sys,os,time,subprocess,socket
def start():
    env=dict(os.environ,GAME=os.path.abspath('work/k.cue'),PORT='46700')
    subprocess.Popen([sys.executable,'tools/host.py'],env=env,stdout=open('work/host.log','w'),stderr=subprocess.STDOUT,creationflags=0x08000000)
    for i in range(60):
        try: socket.create_connection(('127.0.0.1',46700)).close();return
        except Exception: time.sleep(1)
if __name__=='__main__': start()
