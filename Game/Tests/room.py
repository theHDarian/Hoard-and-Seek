"""Run against the development host. No camera, no stored credentials or stills."""
import http.client
import json
import sys
import time
import uuid


def call(action, seat=None, frame=None, status=200, *, port=38496, **kw):
    link=http.client.HTTPConnection("127.0.0.1",port,timeout=8)
    body=json.dumps(dict(action=action,id=kw.pop("id",str(uuid.uuid4())),**(seat or {}),**kw))
    headers={"Content-Type":"application/json","X-Council":"1"}
    if frame:
        headers.update({"X-Move":body,"Content-Type":"application/octet-stream"})
    try:
        link.request("POST","/room",frame or body,headers)
        res=link.getresponse()
        assert res.status==status,(action,res.status)
        return json.loads(res.read()) if status==200 else None
    finally:
        link.close()


def test(vision):
    a=call("create")
    code=a["state"]["code"]
    b=call("join",code=code)
    call("join",code=code,status=409)
    seats=[dict(code=code,token=c["key"]) for c in (a,b)]
    call("view",code=code,token="unknown",status=401)
    call("sample",seats[0],round=1,item=0,gold=100,status=400)
    def view(i):
        return call("view",seats[i])["state"]
    def wait(phase,limit=20):
        until=time.monotonic()+limit
        while time.monotonic()<until:
            s=view(0)
            if s["phase"]==phase:return s
            time.sleep(.12)
        raise AssertionError(phase)
    if vision:
        until=time.monotonic()+300
        while (v:=call("view",seats[0])["vision"])=="loading" and time.monotonic()<until:time.sleep(1)
        assert v=="ready",v
    for seat in seats:call("ready",seat,round=0)
    assert wait("hunt")["prompt"]==view(1)["prompt"]=="Red"
    if vision:
        call("photo",seats[0],frame=bytes(384*384*3),round=1)
        assert view(0)["notice"] and not view(0)["players"][0]["locked"]
        row=bytes((140,140,140))*64+bytes((230,37,32))*256+bytes((140,140,140))*64
        edge=bytes((140,140,140))*384*64
        call("photo",seats[0],frame=edge+row*256+edge,round=1)
    else:
        call("sample",seats[0],round=1,item=0)
    for i in range(2):
        card=view(i)["players"][0]
        assert card["locked"] and card["offering"] is None and card["bank"]==0
    call("sample",seats[0],round=1,item=3)
    call("sample",seats[1],round=1,item=1)
    reveal=wait("reveal")
    assert reveal["players"][0]["offering"] and reveal["players"][1]["offering"] is None
    players=wait("award")["players"]
    assert players==view(1)["players"]
    assert [p["offering"]["match"] for p in players]==[80,40],players
    for p in players:
        assert p["bank"]==p["offering"]["gold"]
    print("Shared prompt, sealed offers, staggered reveal and matching banks", [p["bank"] for p in players])
    for seat in seats:call("ready",seat,round=1)
    assert wait("hunt")["prompt"]=="Blue"
    for seat in seats:call("pass",seat,round=2)
    assert [p["bank"] for p in wait("award")["players"]]==[p["bank"] for p in players]
    print("Next round and passes preserve both totals")


if __name__=="__main__":
    test("--vision" in sys.argv)
