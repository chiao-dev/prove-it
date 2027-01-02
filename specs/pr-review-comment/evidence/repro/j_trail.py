from h import *
# 假設平台存檔時去掉結尾換行
w=t.World(); r=w.prepared(); w.set_gh(post="timeout"); patch(w,'"body": payload["body"], "html_url"','"body": payload["body"].rstrip(), "html_url"'); c,o=w.post(t.report(r)); print(o); done(c==0,"")
