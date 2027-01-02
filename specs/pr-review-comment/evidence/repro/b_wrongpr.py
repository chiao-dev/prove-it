from h import *
w=t.World(); patch(w,'"issues/7/comments" and payload','"issues/8/comments" and payload'); patch(w,"issues/7/comments?","issues/8/comments?")
r=w.prepared(); c,o=t.run([str(t.GATES/"pr-review"),"post",w.spec,"--pr","8"],w.cwd,w.env,json.dumps(t.report(r,t.finding())))
print(c,o,w.writes()); done(w.writes()==[],"prepare 是 #7,post 到 #8 不該貼出去")
