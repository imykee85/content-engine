import sys,os,cv2,numpy as np,importlib.util as u
i,o,n=sys.argv[1:4];sys.argv=['x','a','b'];os.chdir('../chase');sp=u.spec_from_file_location('f','finish_film.py');m=u.module_from_spec(sp);sp.loader.exec_module(m)
a=cv2.imread(i);t=o+'.t.png';cv2.imwrite(t,(np.clip((a/255.)**.9,0,1)*255).astype('u1'));m.track(t,o,int(n));os.remove(t)
