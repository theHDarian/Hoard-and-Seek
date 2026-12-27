"""Integration against Play Guest Practice. Two loopback ports, no camera or external link."""
import http.client
import json
import time
import uuid
from room import call


def mode(port):
    c=http.client.HTTPConnection("127.0.0.1",port,timeout=3)
    try:
        c.request("GET","/mode")
        res=c.getresponse()
        assert res.status==200 and "camera=()" in res.getheader("Permissions-Policy")
        return json.loads(res.read())
    finally:c.close()


def guest(action,*args,**kw):
    return call(action,*args,port=38497,**kw)


def run():
    assert mode(38496)==dict(guest=False,practice=True)
    assert mode(38497)==dict(guest=True,practice=True)
    guest("create",status=403)
    a=call("create")
    code=a["state"]["code"]
    b=guest("join",code=code)
    assert b["state"]["seat"]==1
    host,friend=[dict(code=code,token=c["key"]) for c in (a,b)]
    end=time.monotonic()+240
    while (v:=call("view",host)["vision"])=="loading" and time.monotonic()<end:time.sleep(1)
    assert v=="ready",v
    guest("join",code=code,status=409)
    guest("view",host,status=403)
    guest("swatch",friend,item=1,status=403)
    for send,seat in ((guest,friend),(call,host)):
        send("photo",seat,frame=bytes(384*384*3),status=403)
    print("Guest joins only, seat isolation and both upload blocks passed.",flush=True)
    def wait(phase):
        until=time.monotonic()+18
        while time.monotonic()<until:
            s=call("view",host)["state"]
            if s["phase"]==phase:return s
            time.sleep(.12)
        raise TimeoutError(phase)
    for number in range(2):
        call("ready",host,round=number)
        guest("ready",friend,round=number)
        s=wait("hunt")
        assert s["prompt"]==guest("view",friend)["state"]["prompt"]==("Red","Blue")[number]
        if number==0:
            call("swatch",host,round=1,item=0)
            time.sleep(.5)
            p=guest("view",friend)["state"]["players"][0]
            assert p["locked"] and not p["pending"] and not p["offering"] and not p["bank"]
            # Re-submit the same ID as if the client lost its response.
            move=dict(round=1,item=1,id=str(uuid.uuid4()))
            guest("sample",friend,**move)
            guest("sample",friend,**move)
            reveal=wait("reveal")["players"]
            assert reveal[0]["offering"] and not reveal[1]["offering"]
            assert all(not p["bank"] for p in reveal)
        else:
            call("pass",host,round=2)
            guest("pass",friend,round=2)
        # Guest stops polling through reveal and rejoins on a new connection.
        players=wait("award")["players"]
        assert players==guest("view",friend)["state"]["players"]
        if number==0:
            assert [p["offering"]["match"] for p in players]==[80,40]
            bank=[p["bank"] for p in players]
        assert [p["bank"] for p in players]==bank
        print(s["prompt"],"identical banks after reconnect",bank,flush=True)


if __name__=="__main__":run()
