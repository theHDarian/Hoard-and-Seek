"""Offline Appraisal protocol and camera lifecycle tests. No real camera or judge."""
import pathlib
import socket
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "Host"))
import colours as c


def status(phase, request=0, submit=0):
    return bytes([phase, 0, 26, request, 0, submit] + [0] * 9)


class Protocol(unittest.TestCase):
    def test_only_confirmed_square_reaches_judge(self):
        game = c.Colours()
        rgb = bytes((195, 17, 22)) * (384**2)
        game.status = status(c.FRAME)
        with patch.object(socket, "socket") as sock, patch.object(game, "inspect") as inspect:
            sock.recv.side_effect = [status(c.REVIEW), status(c.FRAME), status(c.REVIEW),
                                     status(c.INSPECT, 1, 1), rgb[:9], rgb[9:]]
            game.exchange(sock, 1, (0, bytes(c.SIZE)))
            self.assertIsNotNone(game.frozen)
            game.exchange(sock, 2)
            self.assertIsNone(game.frozen)
            game.exchange(sock, 1, (20, rgb))
            self.assertEqual(game.frozen, rgb)
            inspect.assert_not_called()
            game.exchange(sock, 1)
            game.worker.join(1)
            inspect.assert_called_once_with(1, 0, rgb)
            self.assertIsNone(game.frozen)

    def test_unexpected_images(self):
        game = c.Colours()
        with patch.object(socket, "socket") as sock:
            self.assertRaises(ValueError, game.exchange, sock, 1, (0, bytes(c.SIZE)))
            game.status = status(c.FRAME)
            self.assertRaises(ValueError, game.exchange, sock, 1, (451, bytes(c.SIZE)))
            self.assertRaises(ValueError, game.exchange, sock, 1, (0, b"bad"))
            sock.recv.return_value = status(c.INSPECT, 1, 1)
            self.assertRaises(ValueError, game.exchange, sock, 2)

    def test_only_frame_opens_the_eye(self):
        game = c.Colours()
        events = []
        phases = iter([c.GATHER, c.BRIEF, c.DEPART, c.HUNT, c.FRAME, c.REVIEW, c.FRAME, c.REVIEW,
                       c.INSPECT, c.WAIT, c.REUNION, c.PODIUM, c.RESULT])

        def step(sock, command, live, answer):
            phase = next(phases)
            game.status = status(phase)
            if phase == c.RESULT:
                game.stop.set()
            return game.status

        with patch.object(game, "exchange", step), patch.object(game.eye, "start", lambda: events.append("on")), \
                patch.object(game.eye, "stop", lambda: events.append("off")):
            game.loop(None)
        self.assertEqual(events, ["on", "off", "on", "off"])

    def test_failure_is_not_a_miss(self):
        game = c.Colours()
        with patch.object(game.judge, "evaluate", side_effect=TimeoutError()):
            game.inspect(50, 1, bytes(c.SIZE))
        self.assertEqual(game.results.get_nowait(), (5, 0, 50))

    def test_cutout_does_not_supersede_grade_or_mix_requests(self):
        game = c.Colours()
        rgba = bytes((102, 87, 13, 255)) * (384**2)
        game.status = status(c.INSPECT, 8)
        with patch.object(socket, "socket") as sock:
            sock.recv.return_value = status(c.INSPECT, 8)
            game.portraits.put((8, rgba))
            game.exchange(sock, observation=(3, 1, 8))
            sock.sendall.assert_called_with(bytes([0, c.INSPECT, 0, 0, 0, 3, 1, 8, 0]))
            game.exchange(sock)
            sock.sendall.assert_called_with(bytes([0, c.INSPECT, 2, 0, 0, 0, 0, 8, 0])+rgba)
            game.portraits.put((7, rgba))
            game.exchange(sock)
            self.assertEqual(len(sock.sendall.call_args.args[0]), 9)
            game.status = status(c.PODIUM, 8)
            game.portraits.put((8, rgba))
            game.exchange(sock)
            self.assertEqual(len(sock.sendall.call_args.args[0]), 9)

    def test_cutout_error_keeps_token(self):
        game = c.Colours()
        with patch.object(game, "cutter") as model:
            model.podium.side_effect = RuntimeError()
            game.cut(4, bytes(c.SIZE))
        self.assertTrue(game.portraits.empty())
        self.assertTrue(game.results.empty())

    def test_unclear_requires_explicit_retry(self):
        game = c.Colours()
        game.status = status(c.INSPECT)
        steps = iter([c.FRAME, c.FRAME, c.FRAME, c.REVIEW, c.WAIT])

        def step(sock, command, live, answer):
            game.status = status(next(steps))
            if game.retry:
                camera.assert_not_called()
                game.commands.put((c.FRAME, 1))
            if game.status[0] == c.WAIT:
                game.stop.set()
            return game.status

        with patch.object(game, "exchange", step), patch.object(game.eye, "start") as camera:
            game.loop(None)
            camera.assert_called_once()


if __name__ == "__main__":
    unittest.main()
