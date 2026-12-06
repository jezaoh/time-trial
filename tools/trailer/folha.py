import sys,os
from PIL import Image
for c in sys.argv[1:]:
    fs=sorted(f for f in os.listdir('q/'+c) if f.endswith('.jpg'));n=len(fs);k=8
    pick=[fs[int(i*(n-1)/(k-1))] for i in range(k)]
    m=Image.new('RGB',(4*480,2*270))
    for i,f in enumerate(pick):m.paste(Image.open(f'q/{c}/{f}').resize((480,270)),((i%4)*480,(i//4)*270))
    m.save(f'folha_{c}.jpg',quality=85)
