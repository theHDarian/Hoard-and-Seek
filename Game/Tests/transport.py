"""Offline controller tests with fake sockets, fixtures and no camera."""
import pathlib
import subprocess
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"Host"))
import play


class Transport(unittest.TestCase):
    def test_preview_pixels_and_discard(self):
        import tkinter as tk
        root = tk.Tk()
        root.withdraw()
        self.addCleanup(root.destroy)
        eye = play.Eye()
        halves = bytes((243,32,18)) * (384*192) + bytes((14,73,239)) * (384*192)
        for side in (192,384):
            preview = play.Preview(root,side)
            with patch("time.monotonic", return_value=50):
                eye.latest = (49.95,halves)
                self.assertFalse(preview.update(play.READY,eye,True))
                self.assertTrue(preview.update(play.HUNT,eye,True))
                self.assertEqual(preview.image.get(0,0),(243,32,18))
                self.assertEqual(preview.image.get(side-1,side-1),(14,73,239))
                self.assertFalse(preview.update(play.REVIEW,eye,True))
                self.assertIsNone(preview.image)
                self.assertIn("Captured", preview.canvas.itemcget(preview.copy,"text"))
                self.assertTrue(preview.update(play.HUNT,eye,True))
                eye.latest = (48,halves)
                self.assertFalse(preview.update(play.HUNT,eye,True))
                self.assertIsNone(preview.image)
                eye.latest = (49.99,halves)
                self.assertFalse(preview.update(play.HUNT,eye,False))

    @unittest.skipUnless(play.FFMPEG.is_file(), "Local FFmpeg unavailable")
    def test_orientation_and_crop(self):
        # Red top left and blue bottom right inside a green border that must be excluded.
        source = ("color=c=green:s=640x480:d=1,"
                  "drawbox=x=128:y=48:w=384:h=192:c=red:t=fill,"
                  "drawbox=x=128:y=240:w=384:h=192:c=blue:t=fill")
        crop = subprocess.check_output([play.FFMPEG, "-nostdin", "-loglevel", "error",
            "-f", "lavfi", "-i", source, "-vf", play.FILTER, "-frames:v", "1",
            "-pix_fmt", "rgb24", "-f", "rawvideo", "pipe:1"], timeout=35)
        self.assertEqual(len(crop),play.SIZE)
        self.assertGreater(crop[0],240)
        self.assertGreater(crop[-1],240)
        self.assertLess(crop[1],10)
        self.assertLess(crop[-2],10)

    def test_fragmented(self):
        with patch("socket.socket") as conn:
            conn.recv.side_effect=[b"ab", b"c", b"d"]
            self.assertEqual(play.read_all(conn,4), b"abcd")
            conn.recv.side_effect=[b"a", b""]
            self.assertRaises(ConnectionError,play.read_all,conn,3)

    def test_frame_age(self):
        with patch("time.monotonic",return_value=10):
            eye=play.Eye()
            eye.latest=(9,b"old")
            self.assertIsNone(eye.get())
            eye.latest=(9.875,b"fresh")
            self.assertEqual(eye.get(),(125,b"fresh"))
            eye.stop()
            self.assertIsNone(eye.latest)

    def test_packet(self):
        game=play.Play(fixture=True)
        with patch("socket.socket") as conn:
            conn.recv.return_value=bytes([play.HUNT,1,0,0,0,0,0])
            game.exchange(conn,1)
            conn.sendall.assert_called_with(bytes([1,play.READY,0,0,0]))
            rgb=bytes(play.SIZE)
            game.exchange(conn,1,(320,rgb))
            conn.sendall.assert_called_with(bytes([1,play.HUNT,1,64,1])+rgb)
            self.assertRaises(ValueError,game.exchange,conn,0,(0,b"short"))

    def test_camera_lifecycle(self):
        game=play.Play()
        events=[]
        phases=iter([play.READY,play.HUNT,play.HUNT,play.REVIEW,play.INSPECT,play.AWARD])
        def exchange(sock,cmd,frame):
            current=next(phases)
            game.status=bytes([current,1,0,0,0,0,0])
            if current==play.AWARD:game.stop.set()
            return game.status
        with patch.object(game,"exchange",exchange), patch.object(game.eye,"start",lambda:events.append("start")), patch.object(game.eye,"stop",lambda:events.append("stop")):
            game.loop(None)
        self.assertEqual(events,["start","stop"])


if __name__=="__main__":
    unittest.main()
