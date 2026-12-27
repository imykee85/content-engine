import json,os,subprocess
from concurrent.futures import ThreadPoolExecutor as T
J=[]
for a in['Camera_01','potted_plant_04','potted_plant_02','decorative_book_set_01','book_encyclopedia_set_01','modular_electric_cables']:
    d=json.load(open(f'f_{a}.json'));os.makedirs(f'ph/{a}',exist_ok=True)
    f='blend';d=d[f];r='2k' if '2k' in d else '1k';g=d[r][f];J.append((g['url'],f'ph/{a}/{a}.blend'))
    for k,v in g.get('include',{}).items():os.makedirs(os.path.dirname(f'ph/{a}/{k}'),exist_ok=True);J.append((v['url'],f'ph/{a}/{k}'))
os.makedirs('pt',exist_ok=True)
for a in('smoked_walnut_veneer','jersey_melange','caban'):
    d=json.load(open(f't_{a}.json'));print(a,list(d))
    for k in('Diffuse','nor_gl','Rough','Displacement'):
        if k in d:v=d[k]['4k' if '4k' in d[k] else '2k'];e='jpg' if 'jpg' in v else 'png';J.append((v[e]['url'],f'pt/{a}_{k}.{e}'))
list(T(8).map(lambda j:subprocess.run(['curl','-s','-m','50','-A','Mozilla/5.0','-o',j[1],j[0]]),J));print(len(J))
