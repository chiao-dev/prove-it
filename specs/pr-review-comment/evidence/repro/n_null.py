from h import *
# 前面有一則 user 為 null 的留言:逾時但其實貼上了
w=t.World(); w.set_gh(comments=[{"id":1,"body":"x","html_url":"u","user":None}]); r=w.prepared(); w.set_gh(post="timeout")
c,o=w.post(t.report(r)); print(c,o); done(c==0,"user:null 讓補查整個放棄")
