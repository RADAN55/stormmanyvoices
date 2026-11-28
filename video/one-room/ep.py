"""One Room in 90 Seconds — episode builder. © 2026 Richard A. Daniel, M.Ed. · EL Publishing
usage: python3 ep.py episodes.json <room_id> <footage.mp4> <outdir> [music.wav]"""
import json,sys,os,subprocess,textwrap
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
NAVY=(30,39,97);GOLD=(201,162,39);IVORY=(251,248,240);W,H=1920,1080
HERE=os.path.dirname(os.path.abspath(__file__))
FR=os.path.join(HERE,'Fraunces.ttf');SS='/usr/share/fonts/truetype/google-fonts/ofl/sourcesans3/SourceSans3[wght].ttf'
def F(p,s,w):
    f=ImageFont.truetype(p,s)
    try:
        ax=f.get_variation_axes();f.set_variation_by_axes([144,w][-len(ax):] if len(ax)>1 else [w])
    except Exception: pass
    return f
def run(*a): subprocess.run(a,check=True)
def wrap(d,text,font,width):
    words=text.split();lines=[];cur=''
    for w in words:
        t=(cur+' '+w).strip()
        if d.textlength(t,font=font)<=width: cur=t
        else: lines.append(cur);cur=w
    lines.append(cur);return lines
def main():
    eps=json.load(open(sys.argv[1]));rid=sys.argv[2];foot=sys.argv[3];out=sys.argv[4]
    music=sys.argv[5] if len(sys.argv)>5 else None
    e=next(x for x in eps if x['room']==rid);os.makedirs(out,exist_ok=True);tmp=os.path.join(out,'_t');os.makedirs(tmp,exist_ok=True)
    url=f"radan55.github.io/stormmanyvoices/#room-{rid}"
    # stills from footage for backgrounds
    for i,t in enumerate([3,9,11.5,13]):
        run('ffmpeg','-y','-loglevel','error','-ss',str(t),'-i',foot,'-frames:v','1','-vf',f'scale={W}:{H}',f'{tmp}/s{i}.png')
    # title card
    im=Image.new('RGB',(W,H),NAVY);d=ImageDraw.Draw(im)
    d.rectangle([0,H-40,W,H],fill=GOLD)
    d.text((140,250),'ONE ROOM IN 90 SECONDS',font=F(SS,56,700),fill=GOLD)
    d.text((140,330),f"Episode {e['ep']}",font=F(SS,52,500),fill=(233,236,247))
    y=420
    for ln in wrap(d,e['title'],F(FR,150,800),1640): d.text((140,y),ln,font=F(FR,150,800),fill='white');y+=165
    d.text((140,y+30),'Many Voices Academy · a free 3D campus for teachers of English learners',font=F(SS,44,500),fill=(233,236,247))
    d.text((140,H-120),'© 2026 Richard A. Daniel, M.Ed. · EL Publishing',font=F(SS,34,500),fill=(190,196,222))
    im.save(f'{tmp}/title.png')
    # beat cards over blurred stills
    for i,b in enumerate(e['beats']):
        bg=Image.open(f'{tmp}/s{i+1}.png').convert('RGB').filter(ImageFilter.GaussianBlur(14));bg=ImageEnhance.Brightness(bg).enhance(.45)
        ov=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(ov)
        hf,bf=F(FR,92,800),F(SS,52,500)
        hl=wrap(d,b['head'],hf,1400);bl=wrap(d,b['body'],bf,1400)
        ch=80+60+len(hl)*104+24+len(bl)*68+70;top=(H-ch)//2
        d.rounded_rectangle([140,top,W-140,top+ch],radius=40,fill=IVORY+(250,));d.rectangle([140,top,170,top+ch],fill=GOLD)
        d.text((240,top+70),f"{i+1} of 3  ·  {b['kicker'].upper()}",font=F(SS,46,700),fill=(138,109,14))
        y=top+150
        for ln in hl: d.text((240,y),ln,font=hf,fill=NAVY);y+=104
        y+=24
        for ln in bl: d.text((240,y),ln,font=bf,fill=(40,46,80));y+=68
        bg.paste(ov,(0,0),ov);bg.save(f'{tmp}/beat{i}.png')
    # end card
    import qrcode
    q=qrcode.QRCode(border=2,box_size=14);q.add_data('https://'+url);q.make();qi=q.make_image(fill_color='#1E2761',back_color='white').convert('RGB').resize((420,420))
    im=Image.new('RGB',(W,H),NAVY);d=ImageDraw.Draw(im);d.rectangle([0,H-40,W,H],fill=GOLD)
    d.text((140,200),'Walk in yourself',font=F(FR,130,800),fill='white')
    d.text((140,360),url,font=F(SS,44,700),fill=GOLD)
    y=470
    for ln in wrap(d,e['cta'],F(SS,52,500),1000): d.text((140,y),ln,font=F(SS,52,500),fill=(233,236,247));y+=70
    d.text((140,H-190),f"Next time: {e['next']}" if e.get('next') else 'New rooms every week.',font=F(SS,46,600),fill='white')
    d.text((140,H-120),'© 2026 Richard A. Daniel, M.Ed. · EL Publishing · Free, no login',font=F(SS,34,500),fill=(190,196,222))
    im.paste(qi,(W-120-420,(H-420)//2-20));im.save(f'{tmp}/end.png')
    # segments: title 6, footage 14 (+lower third), 3 beats x 18, end 16 = 90
    lt=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(lt)
    d.rectangle([0,H-170,1200,H-60],fill=NAVY+(235,));d.rectangle([0,H-170,14,H-60],fill=GOLD)
    d.text((60,H-152),e['title'],font=F(FR,58,800),fill='white');lt.save(f'{tmp}/lt.png')
    enc=['-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-r','24']
    def still(src,dur,name,zoom=False):
        vf=f"scale={W}:{H},format=yuv420p,fade=in:0:12,fade=out:{int(dur*24)-12}:12"
        if zoom: vf=f"scale={int(W*1.1)}:-2,zoompan=z='1+0.0008*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={int(dur*24)}:s={W}x{H}:fps=24,format=yuv420p,fade=in:0:12,fade=out:{int(dur*24)-12}:12"
        run('ffmpeg','-y','-loglevel','error','-loop','1','-t',str(dur),'-i',src,'-vf',vf,*enc,'-t',str(dur),f'{tmp}/{name}.mp4')
    still(f'{tmp}/title.png',6,'a')
    run('ffmpeg','-y','-loglevel','error','-i',foot,'-i',f'{tmp}/lt.png','-filter_complex',f"[0:v]scale={W}:{H},setpts=PTS[v];[v][1:v]overlay=0:0:enable='between(t,1,6)',fade=in:0:8,fade=out:{14*24-10}:10",*enc,'-t','14',f'{tmp}/b.mp4')
    for i in range(3): still(f'{tmp}/beat{i}.png',18,f'c{i}',zoom=True)
    still(f'{tmp}/end.png',16,'d')
    open(f'{tmp}/list.txt','w').write(''.join(f"file '{n}.mp4'\n" for n in ['a','b','c0','c1','c2','d']))
    vid=f'{tmp}/v.mp4';run('ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',f'{tmp}/list.txt','-c','copy',vid)
    final=os.path.join(out,f"one-room-90-ep{e['ep']:02d}-{rid}.mp4")
    if music:
        run('ffmpeg','-y','-loglevel','error','-i',vid,'-stream_loop','-1','-i',music,'-filter_complex','[1:a]atrim=0:90,afade=in:0:1,afade=out:st=86:d=4,volume=0.8[a]','-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','160k','-t','90',final)
    else: os.replace(vid,final)
    # thumbnail
    th=Image.open(f'{tmp}/s3.png').convert('RGB');ov=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(ov)
    d.rectangle([0,0,1100,H],fill=NAVY+(235,));d.rectangle([1100,0,1116,H],fill=GOLD)
    d.text((90,120),'ONE ROOM',font=F(SS,90,800),fill=GOLD);d.text((90,215),'IN 90 SECONDS',font=F(SS,90,800),fill=GOLD)
    y=400
    for ln in wrap(d,e['thumb'],F(FR,130,800),940): d.text((90,y),ln,font=F(FR,130,800),fill='white');y+=145
    d.text((90,H-110),f"Ep. {e['ep']} · Many Voices Academy",font=F(SS,48,600),fill=(233,236,247))
    th.paste(ov,(0,0),ov);th.resize((1280,720)).save(os.path.join(out,f"one-room-90-ep{e['ep']:02d}-{rid}.jpg"),quality=90)
    print(final)
if __name__=='__main__': main()
