import UnityPy,glob,os,sys,json,shutil
G=r"C:\Program Files (x86)\Steam\steamapps\common\Here Comes Niko\Here Comes Niko!_Data\StreamingAssets\aa\StandaloneWindows64"
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'original')
idx={}
for f in sorted(glob.glob(G+'\*.bundle')):
    try:e=UnityPy.load(f)
    except:continue
    for o in e.objects:
        if o.type.name=='TextAsset':
            d=o.read()
            if d.m_Name.startswith('Text') and d.m_Name.endswith(('_en','_jpn')):
                t=d.m_Script if isinstance(d.m_Script,str) else bytes(d.m_Script).decode('utf8')
                n=d.m_Name+'.json'
                p=os.path.join(OUT,n)
                if not os.path.exists(p): open(p,'w',encoding='utf8',newline='').write(t)
                idx.setdefault(d.m_Name,[]).append(os.path.basename(f))
json.dump(idx,open(os.path.join(OUT,'_bundles.json'),'w'),indent=1)
print(idx)
