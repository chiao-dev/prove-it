import sys,os,pathlib,tempfile,json,importlib.util,importlib.machinery
sys.dont_write_bytecode=True
P=str(pathlib.Path(__file__).resolve().parents[4]/"scripts/gates/tests/test_pr_review")
l=importlib.machinery.SourceFileLoader("t",P);s=importlib.util.spec_from_loader("t",l);t=importlib.util.module_from_spec(s);l.exec_module(t)
os.environ.update(GIT_CONFIG_GLOBAL=os.devnull,GIT_CONFIG_NOSYSTEM="1",PYTHONDONTWRITEBYTECODE="1",GIT_AUTHOR_NAME="t",GIT_AUTHOR_EMAIL="t@t",GIT_COMMITTER_NAME="t",GIT_COMMITTER_EMAIL="t@t")
_td=tempfile.TemporaryDirectory(); t.TMP=pathlib.Path(_td.name).resolve()
# 只改替身:環境變數 LOOKUP_FAIL_AFTER_POST / 支援多個 PR
def patch(w,old,new):
    p=w.base/"bin/gh"; s=p.read_text(); assert old in s,old; p.write_text(s.replace(old,new))
def done(ok,msg=""):
    print("綠" if ok else "紅",msg); sys.exit(0 if ok else 1)
