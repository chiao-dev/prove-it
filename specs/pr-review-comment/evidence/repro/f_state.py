from h import *
w=t.World(); w.state_path().parent.mkdir(parents=True); bad=[]
for x in [b'{"state":"prepare_failed","reason":"\\ud800"}',b'{"state":"posted"}',b'[]',b'',b'{"state":1}',b'['*200000,b'{"state":"posted","must_fix":null,"url":null}',b'{"state":"post_failed","must_fix":1,"reason":["a"]}',b'{"state":"prepare_failed","reason":"a\\nb"}',b'\xff\xfe']:
    w.state_path().write_bytes(x)
    c,o=t.run([str(t.GATES/"runs"),"--set",w.spec,"S13","等你按 merge","--blocked-on","human"],w.cwd,w.env)
    print(c,x[:50],repr(o[-170:]), (w.root/"specs/demo/evidence/status.json").stat().st_size)
    if c: bad.append(x[:50])
t_=w.state_path(); t_.unlink(); t_.mkdir(); c,o=t.run([str(t.GATES/"runs"),"--set",w.spec,"S13","x"],w.cwd,w.env); print(c,"dir",o)
done(not bad and not c,f"失敗的內容:{bad}")
