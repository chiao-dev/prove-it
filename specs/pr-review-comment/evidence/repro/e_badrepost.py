from h import *
w=t.World(); w.posted(t.finding()); w.post("not json"); _,s,_=w.set_s13(); print(s,w.state()); done("必修 1 條" in s,"已貼上的結果被第二次壞報告蓋掉")
