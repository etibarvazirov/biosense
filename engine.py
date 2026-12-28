import cv2 as cv, numpy as np, tempfile, subprocess, imageio_ffmpeg
from pathlib import Path
from scipy.signal import detrend, butter,sosfiltfilt
cv.setNumThreads(1)
FF=imageio_ffmpeg.get_ffmpeg_exe()
def run(data,hand,progress,box=None,preview_only=False):
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'input';p.write_bytes(data)
        out=p.with_suffix('.mp4')
        progress[0]=5
        subprocess.run([FF,'-loglevel','error','-i',str(p),'-an','-t','42','-vf','fps=10,scale=480:270:force_original_aspect_ratio=decrease,pad=480:270:(ow-iw)/2:(oh-ih)/2,setsar=1','-c:v','libx264','-pix_fmt','yuv420p','-preset','veryfast',str(out)],check=True,timeout=100)
        cap=cv.VideoCapture(str(out));frames=[]
        while True:
            ok,f=cap.read()
            if not ok:break
            frames.append(f)
        cap.release()
        length=150 if hand else 300
        if len(frames)<length:raise ValueError('duration')
        start=min(20 if hand else 50,(len(frames)-length)//2)
        frames=frames[start:start+length]
        progress[0]=15
        if preview_only:
            return {'image':cv.imencode('.jpg',frames[0])[1].tobytes()}
        return analyze(frames,hand,progress,start,out,box)
def analyze(frames,hand,progress,start,out,box=None):
    import mediapipe as mp
    rgb=cv.cvtColor(frames[0],cv.COLOR_BGR2RGB)
    H,W=rgb.shape[:2];Y,X=np.indices((H,W),dtype=np.float32)
    mask=np.zeros((H,W),np.uint8)
    if box is not None:
        x1,y1,x2,y2=box
        if not (0<=x1<=x2-32 and x2<=W and 0<=y1<=y2-32 and y2<=H):
            raise ValueError('ROI')
        mask[y1:y2,x1:x2]=1
        bg=(Y<H*.37) if hand else (X<W*.16)
    elif hand:
        with mp.solutions.hands.Hands(static_image_mode=True,max_num_hands=1,min_detection_confidence=.35) as model:
            result=model.process(rgb)
            if result.multi_hand_landmarks:
                pt=result.multi_hand_landmarks[0].landmark[8]
                cv.circle(mask,(int(pt.x*W),int(pt.y*H)),46,1,-1)
        bg=Y<H*.37
    else:
        with mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=0) as model:
            seg=(model.process(rgb).segmentation_mask>.55).astype('uint8')
        n,l,stats,_=cv.connectedComponentsWithStats(seg)
        if n>1:
            m=(l==1+stats[1:,4].argmax()).astype('uint8')
            d=cv.distanceTransform(np.pad(m,1),cv.DIST_L2,5)[1:-1,1:-1]
            y,x=np.unravel_index(d.argmax(),d.shape)
            if d.max()>24:cv.circle(mask,(int(x),int(y)),int(.75*d.max()),1,-1)
        bg=X<W*.16
    ai=bool(mask.any())
    if not ai:cv.circle(mask,(int(.57*W),int(.77*H)) if hand else (W//2,H//2),50 if hand else 77,1,-1)
    bg &= mask==0
    preview=rgb.copy()
    for a,color in [(bg,(255,193,77)),(mask,(56,245,175))]:
        cv.drawContours(preview,cv.findContours(a.astype('uint8'),cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)[0],-1,color,2)
    ref=cv.cvtColor(rgb,cv.COLOR_RGB2GRAY)
    pts=[];ids=[]
    for j in range(144):
        y,x=divmod(j,16);x*=30;y*=30
        v=cv.goodFeaturesToTrack(ref[y:y+30,x:x+30],14,.01,4)
        if v is not None:pts.extend(v[:,0]+[x,y]);ids.extend([j]*len(v))
    p=np.float32(pts).reshape(-1,1,2);ids=np.array(ids)
    if len(p)<25:raise ValueError('points')
    x,y=p[:,0].astype(int).T;roi=mask[y,x]>0;base=bg[y,x]
    rows=[];field=[]
    for i,f in enumerate(frames):
        g=cv.cvtColor(f,cv.COLOR_BGR2GRAY)
        q,s,_=cv.calcOpticalFlowPyrLK(ref,g,p,None)
        b,u,_=cv.calcOpticalFlowPyrLK(g,ref,q,None)
        good=(s[:,0]>0)&(u[:,0]>0)&(np.linalg.norm(b[:,0]-p[:,0],axis=1)<1)
        V=(q-p)[:,0]
        if (good&base).sum()<10 or (good&roi).sum()<8:raise ValueError('tracking')
        V-=np.median(V[good&base],axis=0)
        rows.append(np.percentile(np.linalg.norm(V[good&roi],axis=1),95) if hand else np.median(V[good&roi,1]))
        V[~good]=np.nan;field.append(V)
        if hand:ref=g
        progress[0]=18+int(62*i/len(frames))
    z=np.array(rows);F=np.array(field);heat=np.full(144,np.nan);t=np.arange(len(z))/10
    if hand:
        value=t[z.argmax()]+start/10;curve=np.cumsum(z)*0
    else:
        z=detrend(z);power=abs(np.fft.rfft(z*np.hanning(len(z))))**2
        k=3+power[3:19].argmax()
        value=2*k if np.ptp(z)>.35 and power[k-1:k+2].sum()>.55*power[3:19].sum() else None
        curve=sosfiltfilt(butter(2,[.1,.6],fs=10,btype='bandpass',output='sos'),z)
    for j in range(144):
        a=F[:,ids==j];ok=np.isfinite(a[:,:,0]).sum(1)>=4
        if ok.mean()<.95:continue
        v=np.nanmedian(a[ok],axis=1)
        if hand:heat[j]=np.max(np.linalg.norm(v,axis=1))
        else:
            w=2*np.pi*t[ok]/3
            heat[j]=np.linalg.norm(np.linalg.lstsq(np.c_[np.ones(len(w)),w,np.sin(w),np.cos(w)],v,rcond=None)[0][-2:])
    progress[0]=85
    weight=cv.distanceTransform(mask,cv.DIST_L2,5)
    weight=np.clip(weight/(weight.max()*.65),0,1)
    proc=subprocess.Popen([FF,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','960x270','-r','10','-i','-','-an','-c:v','libx264','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
    with proc:
        for f,a in zip(frames,curve):
            if hand:
                x,y,w,h=cv.boundingRect(mask)
                scale=min(W/w,H/h)
                tw,th=max(1,round(w*scale)),max(1,round(h*scale))
                sim=np.zeros_like(f)
                ox,oy=(W-tw)//2,(H-th)//2
                sim[oy:oy+th,ox:ox+tw]=cv.resize(f[y:y+h,x:x+w],(tw,th),interpolation=cv.INTER_CUBIC)
            else:sim=cv.remap(f,X,Y-np.float32(np.clip(a*5,-18,18))*weight,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT)
            proc.stdin.write(np.hstack((f,sim)).tobytes())
    if proc.returncode:raise ValueError('encode')
    return dict(box=box,image=cv.imencode(".jpg",frames[0])[1].tobytes(),ai=ai and box is None,preview=preview,heat=heat,time=t+start/10,z=z,value=value,video=out.read_bytes(),hand=hand)
