from h import *
# 貼過一次之後重跑,查自己帳號時 gh 失敗:不能再貼一則
w=t.World(); w.posted(t.finding()); r=w.prepared(); patch(w,'    done({"login": "me"})','    done(code=1, err=FORBIDDEN)')
c,o=w.post(t.report(r,t.finding())); print(c,o); done(len(w.gh()["comments"])==1 and c==1,"查舊留言失敗卻又貼了一則")
