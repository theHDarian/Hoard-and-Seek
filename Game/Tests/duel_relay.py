"""Loopback relay checks. Neither Unity nor a physical camera is required."""
import json
import pathlib
import struct
import sys
import unittest
from unittest.mock import Mock,patch

sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"Host"))
import duel


class TestRelay(unittest.TestCase):
    def setUp(self):
        self.state={"code":"TEST","round":3,"players":[{"offering":None},{"offering":None}]}
        with patch.object(duel,"Client") as client:
            self.game=duel.Duel()
            self.game.client.state=self.state
            self.game.client.practice=False
            self.game.client.auth={"token":"secret"}
            self.game.client.send.reset_mock()
        self.game.last_poll=float("inf")
        self.peer=Mock()

    def test_room_frame(self):
        self.peer.recv.return_value=struct.pack("<BBBBiii",1,0,0,0,3,80,45)
        self.game.step(self.peer,1,(20,self.game.gems[0]))
        raw=self.peer.sendall.call_args.args[0]
        cmd,phase,frame,age,n=struct.unpack("<BBBHH",raw[:7])
        self.assertEqual((cmd,phase,frame,age),(1,0,1,20))
        self.assertNotIn(b"secret",raw)
        self.assertEqual(raw[7+n:],self.game.gems[0])
        self.assertFalse(json.loads(raw[7:7+n])["players"][0]["shown"])
        self.game.client.send.assert_not_called()

    def test_only_confirmed_square(self):
        self.peer.recv.side_effect=[struct.pack("<BBBBiii",3,3,0,0,3,0,0),self.game.gems[2]]
        self.game.step(self.peer)
        self.game.client.send.assert_called_once_with("photo",self.game.gems[2],round=3)

    def test_pass_without_frame(self):
        self.peer.recv.return_value=struct.pack("<BBBBiii",3,2,0,0,3,0,0)
        self.game.step(self.peer)
        self.game.client.send.assert_called_once_with("pass",None,round=3)

    def test_disconnect_during_offer(self):
        self.peer.recv.side_effect=[struct.pack("<BBBBiii",3,3,0,0,3,0,0),b"x",b""]
        with self.assertRaises(ConnectionError):self.game.step(self.peer)
        self.game.client.send.assert_not_called()

    def test_sample_only(self):
        self.game.client.practice=True
        offer=struct.pack("<BBBBiii",3,3,0,0,3,0,0)
        self.peer.recv.side_effect=[offer,self.game.gems[2],offer,bytes(duel.SIZE)]
        self.game.step(self.peer)
        self.game.client.send.assert_called_once_with("swatch",item=2,round=3)
        with self.assertRaises(ValueError):self.game.step(self.peer)
        self.assertEqual(self.game.client.send.call_count,1)

    def test_advice(self):
        self.assertTrue(duel.light_hint(bytes([60])*duel.SIZE))
        for gem in self.game.gems:self.assertFalse(duel.light_hint(gem))
        result=dict(status="Partial",colour="blue",match=40,speed=17,gold=57)
        self.assertIn("blue with red",duel.feedback(result,"Red"))
        self.assertIn("57 gold",duel.feedback(result,"Red"))
        self.assertIn("PICO",duel.feedback(None,"Red"))


if __name__=="__main__":unittest.main()
