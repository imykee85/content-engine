from PIL import Image,ImageDraw,ImageFont
F=lambda s:ImageFont.truetype('Inter-Bold.otf',s)
a=Image.new('RGB',(1600,1340),(9,9,10));d=ImageDraw.Draw(a);d.polygon([(760,840),(1240,300),(1240,840)],fill=(150,14,16));d.polygon([(0,840),(120,705),(120,840)],fill=(150,14,16))
for i in range(5):d.line([(300,980+i*26),(300+[260,300,220,280,180][i],980+i*26)],fill=(70,70,72),width=6)
d.line([(0,150),(1600,150)],fill=(110,110,112),width=5);d.line([(0,1160),(1600,1160)],fill=(110,110,112),width=5);a.save('tex/can.png')
a=Image.new('RGB',(4096,240),(12,12,13));d=ImageDraw.Draw(a)
for x,s in((300,'24'),(620,'28'),(960,'35'),(1360,'50'),(1760,'70')):
    for o in(0,2048):d.text(((x+o)%4096,96),s,font=F(74),fill=(214,214,210),anchor='mm');d.line([((x+o)%4096,160),((x+o)%4096,215)],fill=(214,214,210),width=7)
a.save('tex/lensnum.png')
