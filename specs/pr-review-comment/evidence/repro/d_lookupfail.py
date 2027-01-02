from h import *
# POST 成功但連線斷,補查也失敗
w=t.World(); r=w.prepared(); w.set_gh(post="timeout"); patch(w,'    done({"login": "me"})','    done({"login": "me"}) if not data["comments"] else done(code=1, err="gh: timeout")')
c,o=w.post(t.report(r,t.finding())); _,s,_=w.set_s13(); print(c,o,s,len(w.gh()["comments"])); done("沒貼上" not in s,"留言其實在 PR 上,S13 卻斷言沒貼上")
