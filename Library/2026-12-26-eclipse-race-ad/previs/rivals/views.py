"""sheet pixels (2720 wide) <-> metres for each view. side: y (forward) and z; front/rear: x and z"""
K=2720/1800; J='/home/user/content-engine/Library/2026-12-26-eclipse-race-ad/car-sheet/'
# name: file, box in 1800-px sheet, x0 (px of metre 0), z0 (px of the ground), px per metre, sign (+1 = metres grow to the right)
V=dict(green=dict(file=J+'rival-1-green.png',R=((2,640,598,870),308,853,122.2,1),L=((1202,150,1798,370),1495,353,122.2,-1),F=((90,140,510,395),294.5,379,176,-1),B=((1300,600,1720,900),1503.5,880,172,1)),
 orange=dict(file=J+'rival-2-orange-black.png',R=((612,430,1180,610),880,594,120.4,1),L=((1212,430,1780,615),1508,596,120.4,-1),F=((95,80,500,310),296.5,296,173.5,-1),B=((1290,700,1710,950),1499.5,935,192,1)))
