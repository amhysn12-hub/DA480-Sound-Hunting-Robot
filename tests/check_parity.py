import pathlib, random, subprocess, sys, tempfile
root=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'webots/controllers/sound_hunter'))
from control import decide
rng=random.Random(123)
rows=[(rng.randrange(0,150),rng.randrange(0,150),rng.randrange(0,150),rng.randrange(-5,400),rng.randrange(2),rng.randrange(2),rng.randrange(2)) for _ in range(5000)]
# Include typical armed cases and thresholds
rows += [(l,f,r,d,1,1,t) for l,f,r in [(0,0,0),(40,60,40),(80,40,20),(20,40,80),(19,20,19)] for d in (24,25,26,120) for t in (0,1)]
with tempfile.TemporaryDirectory() as tmp:
    exe=str(pathlib.Path(tmp)/'parity')
    subprocess.run(['g++','-std=c++17',str(root/'tests/parity.cpp'),'-o',exe],check=True)
    got=subprocess.run([exe],input=''.join(' '.join(map(str,row))+'\n' for row in rows),text=True,capture_output=True,check=True).stdout.splitlines()
expected=[' '.join(map(str,decide(l,f,r,d,bool(v),bool(a),'tuned' if t else 'baseline'))) for l,f,r,d,v,a,t in rows]
assert got==expected
print(f'{len(rows)} C++/Python decisions matched; synthetic inputs only')
