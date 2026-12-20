from base import *
import tarfile
def mri():
    for name in ['cortex','deep']:
        with tarfile.open('assets/'+name+'.tar.bz2','r|bz2') as tar:
            for member in tar:
                if not member.isfile():continue
                label=member.name.split('/')[-1][:-4]
                raw=tar.extractfile(member).read()
                p=np.fromstring(b' '.join(re.findall(rb'^v (.*)',raw,re.M)),sep=' ').reshape(-1,3)
                f=np.fromstring(b' '.join(re.findall(rb'^f (.*)',raw,re.M)),sep=' ',dtype='i4').reshape(-1,3)-1
                yield label,p,f
if __name__=='__main__':
 for label,p,f in mri():
    print(label,len(p),p.min(0).round(),p.max(0).round(),p.mean(0).round(),f.max())
    np.savez('work/'+label+'.npz',p=p,f=f)
