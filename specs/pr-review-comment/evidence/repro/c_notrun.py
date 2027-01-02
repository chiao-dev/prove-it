from h import *
w=t.World(); b=w.posted(unverified=["/code-review 跑不起來:沒有這個 skill,沒有審查結果"],review_ran=False); _,o,_=w.set_s13(); print(b,o)
done(w.state()["verdict"]!="可合併" or "⚠" in o,"審查沒跑成卻標可合併、S13 沒有 ⚠")
