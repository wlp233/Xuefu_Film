from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'assets'/'decal';im=Image.new('RGB',(2100,490),'#f1e8da');draw=ImageDraw.Draw(im);font=ImageFont.truetype('C:/Windows/Fonts/STKAITI.TTF',23);texts=['学而时习之不亦说乎有朋自远方来不亦乐乎','温故而知新可以为师矣','学而不思则罔思而不学则殆','知之为知之不知为不知是知也','敏而好学不耻下问','知之者不如好之者好之者不如乐之者','三人行必有我师焉择其善者而从之其不善者而改之','逝者如斯夫不舍昼夜','岁寒然后知松柏之后凋也','博学而笃志切问而近思仁在其中矣','君子和而不同小人同而不和','己所不欲勿施于人','见贤思齐焉见不贤而内自省也','人无远虑必有近忧','工欲善其事必先利其器','君子求诸己小人求诸人','君子不器','不患人之不己知患不知人也','德不孤必有邻','仁者不忧知者不惑勇者不惧','三军可夺帅也匹夫不可夺志也','不愤不启不悱不发举一隅不以三隅反则不复也','士不可以不弘毅任重而道远','智者乐水仁者乐山','君子成人之美不成人之恶','当仁不让于师','人而无信不知其可也','其身正不令而行其身不正虽令不从','不义而富且贵于我如浮云','松柏后凋','朝闻道夕死可矣'];x=2043
for t in texts:
 for i,a in enumerate(t):
  if i>0 and i%16==0:x-=36
  draw.text((x,37+26*(i%16)),a,'#893f34',font=font)
 x-=52
draw.rectangle((9,8,2091,481),outline='#925949',width=4);im.save(p/'plaque.png')
