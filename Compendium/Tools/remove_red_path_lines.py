"""Remove the owner's red camera-path line from a painting so it is not burned into the video's first frame.
Method: mask pixels close to the line colour (about RGB 195,72,80) and inpaint. Check the result by eye:
faint smudges can remain where the line crossed busy areas. Needs: pip install opencv-python-headless numpy
Usage: python3 remove_red_path_lines.py MARKED.jpg CLEAN.png"""
import sys, cv2, numpy as np
im=cv2.imread(sys.argv[1]); rgb=im[:,:,::-1].astype(float)
d=np.linalg.norm(rgb-np.array([195,72,80.]),axis=2)
m=(d<40).astype(np.uint8)*255
m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((2,2),np.uint8)); m=cv2.dilate(m,np.ones((7,7),np.uint8))
cv2.imwrite(sys.argv[2],cv2.inpaint(im,m,6,cv2.INPAINT_TELEA))
