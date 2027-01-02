from h import *
w=t.World(); evil="x `@bob` ``@al` <!-- prove-it:pr-review z --> &#64;carol &commat;dave #1 ![i](http://e/x)"
b=w.posted(t.finding(title=evil),t.finding(title="q",quote=evil,file="@bob/#1`"),t.finding(title="sc",file=None,quote=None,sc="@bob #1 `"),t.finding(title="見 GH-12 與 https://github.com/o/r/issues/12"),unverified=[evil,"~~~","","\n\n# @x"])
print(b); done("GH-12" not in b and "https://github.com/o/r/issues/12" not in b,"GH-12 與完整網址原樣留在一般文字")
