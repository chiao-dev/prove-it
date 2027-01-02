from h import *
# 去縮排的 quote 在第 3 行與第 8 行都有(去空白後);報告指第 3 行,整行相同的只有第 8 行
w=t.World(); t.write(w.root,"src/a.py","def f(x):\n    if x:\n        return None\n    return 1\n\nif 1:\n  pass\nreturn None\n"); t.commit(w.root,"x"); w.set_gh(head=t.git(w.root,"rev-parse","HEAD"))
b=w.posted(t.finding(line=3,quote="return None")); print(b)
done("src/a.py:8" not in b, "不該把第 3 行的主張標成 src/a.py:8")
