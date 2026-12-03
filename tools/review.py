import sys,json,pickle,collections,numpy as np;sys.path.insert(0,'tools')
from PIL import Image,ImageDraw,ImageFont
keys,occ=pickle.load(open('work/glyphs.pkl','rb'))
r=json.load(open('work/ocr.json',encoding='utf8'))
cnt=collections.Counter(k for _,_,l in occ for k in l)
order=[k for k,_ in cnt.most_common()]+[i for i in range(len(keys)) if i not in cnt]
json.dump(order,open('work/order.json','w'))
S=r'C:/Users/Jay/AppData/Local/Temp/claude/fd282cac11a9dc31/827be03f-b420-4642-8307-737dd2d0fd30/scratchpad'
F=ImageFont.truetype('C:/Windows/Fonts/YuGothM.ttc',22)
def sheet(n,per=100,cols=10):
    sub=order[n*per:(n+1)*per]
    CW,CH=96,62
    im=Image.new('RGB',(cols*CW,((len(sub)+cols-1)//cols)*CH),'white');d=ImageDraw.Draw(im)
    for j,k in enumerate(sub):
        w,h,b=keys[k];a=np.frombuffer(b,np.uint8).reshape(h,w)
        g=Image.fromarray((255-np.clip(14-a.astype(int),0,14)*255//14).astype(np.uint8)).crop((0,0,w,28)).resize((w*4,56),Image.LANCZOS)
        x,y=(j%cols)*CW,(j//cols)*CH
        im.paste(g,(x+2,y+3));d.text((x+58,y+4),r[str(k)][0][0],font=F,fill='blue')
        d.text((x+58,y+36),str(n*per+j),fill='red');d.rectangle((x,y,x+CW-1,y+CH-1),outline='#ccc')
    im.save(S+'/rv%02d.png'%n)
if __name__=='__main__':
    for n in map(int,sys.argv[1:]): sheet(n)
