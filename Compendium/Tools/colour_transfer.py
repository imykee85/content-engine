"""Colour transfer (Reinhard, Lab space): give painting B the colour look of picture A without changing its shapes.
Usage: python3 colour_transfer.py REFERENCE.jpg SOURCE.jpg OUT.png
Used for the Tesla lecture scene (reference = photoreal still, source = the painting)."""
import sys, cv2, numpy as np
ref=cv2.imread(sys.argv[1]); src=cv2.imread(sys.argv[2])
lab=lambda i: cv2.cvtColor(i,cv2.COLOR_BGR2LAB).astype(np.float64)
R,S=lab(ref),lab(src); out=S.copy()
for c in range(3):
    out[:,:,c]=(S[:,:,c]-S[:,:,c].mean())*(R[:,:,c].std()/S[:,:,c].std())+R[:,:,c].mean()
cv2.imwrite(sys.argv[3],cv2.cvtColor(np.clip(out,0,255).astype(np.uint8),cv2.COLOR_LAB2BGR))
