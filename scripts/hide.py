import json,sys
c=json.load(open('content.json')); c['hidden']=sorted(set(c['hidden'])|set(map(int,sys.argv[1:])))
json.dump(c,open('content.json','w'),ensure_ascii=False,indent=1)
