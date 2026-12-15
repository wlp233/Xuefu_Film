from grounds import *
from town import skyline
def build(s):
 school_set();grounds();skyline(s not in ['drone','track','rise','coda','library','hoop'])
 from details import fine
 from sport import sport,track_cam
 if s in ['drone','hoop','rise','coda','track','courtyard','library']:sport(s)
 fine(s)
 from life import landscape
 landscape(s)
 from memory import extra
 extra(s)
 if s=='gate':
  sky(-59,37,7.3,1.05,.23,'ffe5be',soft=1.43)
  def cam(u):
   t=.47*u+.53*smooth(u);p=path(t,(-16.46,-17.469,3.49),(-11.608,-12.264,3.175),(-6.702,-9.763,2.577),(-3.536,-6.762,2.009));b=path(t,(-1.452,1.92,3.941),(-3.41,1.47,3.741),(-4.691,1.649,3.42),(-1.697,8.92,3.276));return p,b,27.4-3.663*t,-1.526+2.084*sin(3.098*t),4.2,0
 elif s=='arch':
  sky(-53,42,7.86,1.17,.14,'ffe0b7',soft=1.73)
  def cam(u):
   t=u*.72+smooth(u)*.28;p=path(t,(-4.881,7.842,1.476),(-2.472,10.727,1.523),(-.48,13.285,1.578),(1.019,17.591,2.049));b=path(t,(.24,26.775,3.135),(.31,26.917,3.469),(-.093,26.758,3.679),(-.61,26.99,4.626));return p,b,30.569-5.236*t,.762-1.311*t,4.2,0
 elif s=='library':
  sky(-27,32,7.654,1.053,.084,'ffdfb5',soft=1.331,haze=1186)
  def cam(u):
   t=.333*smooth(u)+.667*u;a=path(t,(8.652,39.847,11.8),(10.295,47.474,15.673),(8.715,55.479,21.606));b=path(t,(-14.95,56.985,14.024),(-16.822,59.145,15.894),(-17.979,60.164,17.481));return a,b,27.337-4.13*t,2.025-3.547*t,5.51,0
 elif s=='courtyard':
  sky(-41,29,8.116,.871,.126,'ffdfa9',soft=1.21)
  def cam(u):
   t=u*.91+smooth(u)*.09;a=path(t,(-.398,76.267,1.485),(5.27,84.383,2.244),(11.186,90.833,3.774),(16.372,97.56,7.052));b=path(t,(6.7,135.06,9.135),(7.031,135.477,9.562),(7.148,136.634,11.346));return a,b,28.643-4.18*t,1.616*cos(pi*t),5.8,0
 elif s=='swoop':
  sky(47,38,7.84,1.075,.15,'ffe6c7',soft=1.656)
  def cam(u):
   t=u*.73+smooth(u)*.27;a=path(t,(7.107,49.23,3.344),(3.011,46.511,2.851),(-1.904,44.746,2.188));b=path(t,(1.23,28,3.998),(0,27.815,4.153),(-.41,28.193,3.997));return a,b,35.233+.866*t,-1.152+.993*t,4.35,0
 else:
  cam=track_cam(s)
 newcam(s,cam)
