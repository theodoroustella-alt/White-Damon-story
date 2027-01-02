import sys,os,urllib.request,subprocess
subprocess.run([sys.executable,'-m','pip','install','-q','kokoro-onnx','soundfile'],check=False)
base='https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'
for f in ['kokoro-v1.0.onnx','voices-v1.0.bin']:
    if not os.path.exists(f): urllib.request.urlretrieve(base+f,f)
import soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin')
L=["Two eggs. One white. One black.","From the white egg came a black dragon.","She carried a small light, and a black dragon over her head.","Then the black dragon moved beside her. And her sky opened.","In the darkest cave, a small coal began to wake.","One by one, the torches lit again.","His light shows the dark in others. It never stains her.","The villagers did not come to care for her. They sent their light to her sky.","She had never been half. See both."]
L.insert(7,"In his rage, he became a fireball and crossed her sky. He never moved. The earth did."); L[3]="Then the black dragon moved beside her. And her whole sky opened."
for i,l in enumerate(L):
    a,sr=k.create(l,voice='bf_emma',speed=.92,lang='en-gb'); sf.write(f'v{i}.wav',a,sr); print(i,len(a)/sr)
