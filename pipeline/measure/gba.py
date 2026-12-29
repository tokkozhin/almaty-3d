import boot
import subprocess,re,json
u='https://huggingface.co/datasets/zhu-xlab/GBA.LoD1/resolve/main/LoD1/asiawest/e075_n45_e080_n40.json'
def g(a,b):return subprocess.run(['curl','-sL','-m','60','-r',f'{a}-{b}',u],capture_output=True).stdout.decode('utf8','ignore')
h=subprocess.run(['curl','-sIL',u],capture_output=True).stdout.decode();n=max(int(x) for x in re.findall(r'(?i)content-length: (\d+)',h));print('size GB',n/1e9)
print(g(0,900))
for i in range(12):
    s=g(int(n*i/12)+2000,int(n*i/12)+4000);print(i,re.findall(r'\[\s*(-?\d+\.\d+),\s*(-?\d+\.\d+)',s)[:1])
