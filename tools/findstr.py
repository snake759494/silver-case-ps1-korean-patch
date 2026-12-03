import mmap,struct,json
BIN='Silver Jiken - The Silver (Japan).bin'
f=open(BIN,'rb');m=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
n=len(m)//2352;movies=[];cur=None;last=-10
for lba in range(n):
    o=lba*2352+24
    if m[o:o+4]==b'\x60\x01\x01\x80':
        fr=struct.unpack_from('<I',m,o+8)[0];w,h=struct.unpack_from('<HH',m,o+16)
        if cur is None or lba-last>40 or fr<cur['last']:
            if cur: movies.append(cur)
            cur={'start':lba,'w':w,'h':h,'frames':0,'last':fr}
        cur['last']=fr;cur['frames']=max(cur['frames'],fr);last=lba;cur['end']=lba
if cur: movies.append(cur)
for mv in movies: print(mv)
json.dump(movies,open('work/movies.json','w'))
