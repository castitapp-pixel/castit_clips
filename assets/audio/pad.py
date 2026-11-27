import numpy as np, wave, subprocess
SR=44100; D=29.0; N=int(SR*D); t=np.arange(N)/SR
bpm=72; beat=60/bpm; bar=4*beat
def nf(m): return 440*2**((m-69)/12)
# D major worship loop: D  A  Bm  G (each one bar)
chords=[[50,57,62,66],[45,57,61,64],[47,54,59,62],[43,55,59,62]]
arp=[[62,66,69,74,69,66,62,66],[61,64,69,73,69,64,61,64],[62,66,71,74,71,66,62,66],[59,62,67,71,67,62,59,62]]
out=np.zeros(N)
nbar=int(np.ceil(D/bar))
for b in range(nbar):
    s=b*bar; ci=b%4
    seg=(t>=s)&(t<s+bar+1.2)
    tt=t[seg]-s
    # pad: soft sines with slow attack and long release
    env=np.minimum(1,tt/0.9)*np.exp(-np.maximum(0,tt-bar)*2.5)
    for m in chords[ci]:
        for det in (-0.4,0.4):
            f=nf(m)*2**(det/100)
            out[seg]+=0.05*np.sin(2*np.pi*f*tt)*env
        out[seg]+=0.02*np.sin(2*np.pi*nf(m)*2*tt)*env
    # arpeggio: soft plucks on eighth notes
    for k,m in enumerate(arp[ci]):
        st=s+k*beat/2
        if st>=D: break
        sg=(t>=st)&(t<st+2.0); u=t[sg]-st
        e=np.minimum(1,u/0.01)*np.exp(-u*3.2)
        f=nf(m+12 if k%2==0 else m)
        out[sg]+=0.075*(np.sin(2*np.pi*f*u)+0.3*np.sin(2*np.pi*2*f*u)*np.exp(-u*4))*e
# gentle swell
out*=0.75+0.25*np.sin(2*np.pi*t/(bar*4)-1.2)
out*=np.minimum(1,t/2.0)*np.minimum(1,(D-t)/2.5)
out/=max(1e-6,np.abs(out).max())/0.6
x=(out*32767).astype(np.int16)
w=wave.open("raw.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes()); w.close()
