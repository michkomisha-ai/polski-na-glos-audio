import pathlib, json, os, sys, hashlib, subprocess, re, time
import numpy as np
import onnxruntime as ort
from piper import PiperVoice, SynthesisConfig
from piper.config import PiperConfig
root=pathlib.Path("dist")
root.mkdir(exist_ok=True)
def load(name):
    f="voices/"+name+"-medium.onnx"
    config=PiperConfig.from_dict(json.load(open(f+'.json')))
    so=ort.SessionOptions()
    so.intra_op_num_threads=2
    so.inter_op_num_threads=1
    return PiperVoice(config=config,session=ort.InferenceSession(f,so,providers=['CPUExecutionProvider']))
voices=[load("pl_PL-darkman"),load("ru_RU-denis")]
def say(line,lang):
    syn=SynthesisConfig(length_scale=1.07 if lang==0 else 1.0,noise_scale=.55,noise_w_scale=.65)
    a=np.concatenate([x.audio_int16_array.reshape(-1) for x in voices[lang].synthesize(line,syn_config=syn)])
    nz=np.flatnonzero(np.abs(a.astype(np.int32))>210)
    if len(nz)<300 or len(a)>22050*28:raise ValueError(line)
    return a[max(0,nz[0]-1500):nz[-1]+2600].astype('<i2').tobytes()
def make(title,rows,group,tag):
    pcm=bytearray()
    cues=[]
    for i,pair in enumerate(rows):
        for lang,text in enumerate(pair.split('|')):
            raw=say(text,lang)
            pcm.extend(bytes(22050))
            start=round(len(pcm)/44.1)+46
            pcm.extend(raw)
            cues.append([start,round(len(pcm)/44.1)+46,text,('pl','ru')[lang],i+1])
            pcm.extend(bytes(8820))
    mp3=subprocess.run(['ffmpeg','-v','error','-f','s16le','-ar','22050','-ac','1','-i','-','-ar','24000','-c:a','libmp3lame','-b:a','64k','-reservoir','0','-id3v2_version','0','-write_xing','0','-f','mp3','-'],input=pcm,stdout=subprocess.PIPE,check=True).stdout
    assert len(cues)==50 and len(mp3)%192==0 and len(mp3)//8>cues[-1][1]
    audio=subprocess.check_output(['ffmpeg','-v','error','-xerror','-i','-','-ar','16000','-ac','1','-f','s16le','-'],input=mp3)
    for a,b,*_ in cues:assert np.max(np.abs(np.frombuffer(audio[a*32:b*32],dtype='<i2')))>500
    key=hashlib.sha256(mp3).hexdigest()
    (root/(key+'.mp3')).write_bytes(mp3)
    return [title,rows,group,cues,key,len(mp3),tag]
if __name__=='__main__':
    source=json.load(open('phrases.json'))
    part=int(sys.argv[1]);count=int(sys.argv[2])
    for i in range(part,len(source),count):
        title,rows,group=source[i]
        print(i,title,flush=True)
        assert len(rows)==len(set(rows))==25 and all(x.count('|')==1 for x in rows)
        result=make(title,rows,group,os.environ.get('AUDIO_TAG','audio-v1'))
        (root/('%03d.json'%i)).write_text(json.dumps(result,ensure_ascii=False))
