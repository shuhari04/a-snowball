from marks import catalog
jobs={}
for number,kind,_ in catalog:
    jobs[number+'-'+kind]=(kind,True,[(kind+'A',90,66,120),(kind+'B',-90,190,136)])
locks=[('lock',0,86,148),('lock',0,86,107)]
jobs['05-clip']=('clip',False,locks+[('pin',0,128,128),('keeper',0,165,144),('keeper-relaxed',0,165,110)])
for number,size in [('06','M4'),('07','M5'),('08','M6')]:
    jobs[number+'-'+size]=(size,False,locks+[(size+'-sleeve',0,128,147),(size+'-flat',0,128,108),(size+'-flat',0,168,108),(size+'-seat',0,168,147)])
jobs['09-clip-only']=('clips',False,[('keeper',0,112,128),('keeper-relaxed',0,144,128)])
jobs['10-face-only']=('face',True,[('skullA',90,128,128)])
