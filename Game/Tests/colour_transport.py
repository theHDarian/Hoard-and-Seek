"""Offline Appraisal protocol and camera lifecycle tests. No real camera or judge."""
import json
import pathlib
import socket
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "Host"))
import colours as c
import outlines
from duel import gem
from judges import Result, png


def status(phase, request=0, submit=0):
    return bytes([phase, 0, 26, request, 0, submit] + [0] * 13)


class Protocol(unittest.TestCase):
    def test_knight_interpretation(self):
        game = c.Colours(knight=True)
        self.assertEqual(game.protocol, "QUEST")
        self.assertEqual(game.extras, ("--ei", "tinyKnight", "1"))
        with patch.object(game.judge, "infer") as infer:
            game.inspect(1, c.SHIELD, bytes([127])*c.SIZE)
            infer.assert_not_called()
            self.assertEqual(game.results.get_nowait(), (1, 0, 1, 0))
            for shape, body, use in (("broad", "filled", 1), ("broad", "open", 2),
                                     ("slender", "unknown", 3), ("unclear", "filled", 0),
                                     ("broad", "unknown", 0)):
                data = dict(shape=shape, body=body, tip="unknown")
                infer.return_value = (json.dumps(data), .5)
                game.inspect(2, c.SHIELD, gem(1))
                self.assertEqual(game.results.get_nowait(), (1, use, 2, 0))
                self.assertNotIn("shield", infer.call_args.args[1].lower())
            infer.return_value = ('{"points":100}', .5)
            game.inspect(3, c.SHIELD, gem(0))
            self.assertEqual(game.results.get_nowait(), (5, 0, 3, 0))

    def test_printed_ring_and_unresolved_middle(self):
        game = c.Colours(knight=True)
        def broad(body):
            return json.dumps(dict(shape="broad", body=body, tip="no")), .4
        with patch.object(game.judge, "infer") as infer:
            for centre, expected in (("filled", 1), ("open", 2), ("unknown", 0)):
                infer.side_effect = [broad("open"), broad(centre)]
                game.inspect(4, c.SHIELD, gem(0))
                self.assertEqual(game.results.get_nowait(), (1, expected, 4, 0))
                self.assertEqual(infer.call_args_list[-1].args[0], infer.call_args_list[-2].args[0])

    def test_knight_protocol_and_recap(self):
        game = c.Colours(knight=True)
        result = bytearray(status(c.RESULT))
        result[1] = c.SHIELD
        result[10:13] = (56, 91, 2)
        with patch.object(socket, "socket") as sock:
            sock.recv.return_value = bytes(result)
            state = game.exchange(sock, observation=(1, 3, 257, 0))
            sock.sendall.assert_called_once_with(bytes([0, c.GATHER, 0, 0, 0, 1, 3, 1, 1, 0]))
            self.assertIn("Shield  40/80\nSpeed  +16", c.totals(state))
            self.assertRaises(ValueError, c.Colours().exchange, sock)
            sock.recv.return_value = status(c.GATHER)
            self.assertRaises(ValueError, game.exchange, sock)
            result[12] = 6
            self.assertIn("Passed", c.totals(result))

    def test_same_crop_independent_grades_across_pairs(self):
        game = c.Colours()
        rgb = gem(1)
        encoded = png(rgb)
        self.assertEqual(len(c.PAIRS), 8)
        for index, (hue, shape) in enumerate(c.PAIRS, len(c.SINGLES)):
            with patch.object(game.judge, "infer", return_value=(
                    '{"framing":"whole","outline":"rectangle","dominant":"red"}', 1)) as shape_check, \
                    patch.object(game.judge, "evaluate", return_value=Result("partial", 1, "", "blue")) as colour_check:
                game.inspect(29, index, rgb)
                shape_check.assert_called_once_with(encoded, outlines.PROMPT, outlines.SCHEMA)
                colour_check.assert_called_once_with(encoded, hue, revised=True)
                self.assertEqual(game.results.get_nowait(), (2, 2, 29, 3 if shape == "RECTANGULAR" else 1))

    def test_pair_retry_and_failure_are_atomic(self):
        game = c.Colours()
        with patch.object(game.judge, "evaluate") as hue:
            game.inspect(1, 6, bytes(c.SIZE))
            self.assertEqual(game.results.get_nowait(), (4, 0, 1, 0))
            hue.assert_not_called()
            with patch.object(outlines, "evaluate", return_value=Result("strong", 1, "circle")):
                hue.return_value = Result("retry", 1, "")
                game.inspect(2, 6, gem(0))
                self.assertEqual(game.results.get_nowait(), (4, 0, 2, 0))
                hue.side_effect = TimeoutError()
                game.inspect(3, 6, gem(0))
                self.assertEqual(game.results.get_nowait(), (5, 0, 3, 0))

    def test_pair_wire_order_and_recap(self):
        game = c.Colours()
        game.status = status(c.INSPECT)
        result = bytearray(status(c.RESULT))
        result[1] = 6
        result[10:13] = (54, 74, 2)
        result[15:] = (40, 0, 40, 20)
        with patch.object(socket, "socket") as sock:
            sock.recv.return_value = bytes(result)
            state = game.exchange(sock, observation=(3, 1, 257, 1))
            sock.sendall.assert_called_once_with(bytes([0, c.INSPECT, 0, 0, 0, 3, 1, 1, 1, 1]))
            self.assertIn("Red  40/40\nRound  0/40\nSpeed  +14", c.totals(state))
            result[12] = 6
            self.assertNotIn("/40", c.totals(result))

    def test_outline_grades_are_target_blind_until_scoring(self):
        game = c.Colours()
        rgb = gem(1)
        with patch.object(game.judge, "infer") as infer:
            for label, expected in (("circle", (3, 1)), ("near_circle", (2, 1)),
                                    ("rectangle", (1, 3)), ("near_rectangle", (1, 2)),
                                    ("other", (1, 1)), ("unclear", (4, 4))):
                infer.return_value = (json.dumps({"framing": "whole", "outline": label, "dominant": "blue"}), 1)
                for index, grade in enumerate(expected, len(c.COLOURS)):
                    game.inspect(11, index, rgb)
                    self.assertEqual(game.results.get_nowait(), (grade, 2, 11, 0))
                self.assertEqual(infer.call_args_list[-1], infer.call_args_list[-2])

    def test_incomplete_view_does_not_score_a_guessed_shape(self):
        for framing in ("empty", "clipped"):
            raw = json.dumps({"framing": framing, "outline": "circle", "dominant": "red"})
            self.assertEqual(outlines.decode(raw, "ROUND", 1).grade, "retry")
        game = c.Colours()
        with patch.object(game.judge, "infer") as infer:
            game.inspect(17, c.PROMPTS.index("ROUND"), bytes((132, 134, 154)) * (384**2))
            infer.assert_not_called()
            self.assertEqual(game.results.get_nowait(), (4, 0, 17, 0))

    def test_edge_check_handles_all_sides(self):
        bg, ink = bytes((113, 122, 155)), bytes((214, 51, 21))
        square = bg*64 + ink*256 + bg*64
        edge = bg*384*64
        self.assertFalse(outlines.missing_edge(edge + square*256 + edge))
        for pixels in (edge + square*320, square*320 + edge,
                       edge + (ink*320 + bg*64)*256 + edge, edge + (bg*64 + ink*320)*256 + edge):
            self.assertTrue(outlines.missing_edge(pixels))

    def test_invalid_outline_is_a_service_failure(self):
        game = c.Colours()
        good = {"framing": "whole", "outline": "circle", "dominant": "red"}
        for data in (None, {}, {**good, "outline": "triangle"}, {**good, "points": 100},
                     {**good, "framing": "guess"}):
            with patch.object(game.judge, "infer", return_value=(json.dumps(data), 1)):
                game.inspect(7, c.PROMPTS.index("ROUND"), gem(1))
                self.assertEqual(game.results.get_nowait(), (5, 0, 7, 0))
        self.assertRaises(ValueError, outlines.decode, json.dumps(good), "RED", 0)
        duplicate = '{"outline":"circle",' + json.dumps(good)[1:]
        self.assertRaises(ValueError, outlines.decode, duplicate, "ROUND", 0)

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
        self.assertEqual(game.results.get_nowait(), (5, 0, 50, 0))

    def test_cutout_does_not_supersede_grade_or_mix_requests(self):
        game = c.Colours()
        rgba = bytes((102, 87, 13, 255)) * (384**2)
        game.status = status(c.INSPECT, 8)
        with patch.object(socket, "socket") as sock:
            sock.recv.return_value = status(c.INSPECT, 8)
            game.portraits.put((8, rgba))
            game.exchange(sock, observation=(3, 1, 8, 0))
            sock.sendall.assert_called_with(bytes([0, c.INSPECT, 0, 0, 0, 3, 1, 8, 0, 0]))
            game.exchange(sock)
            sock.sendall.assert_called_with(bytes([0, c.INSPECT, 2, 0, 0, 0, 0, 8, 0, 0])+rgba)
            game.portraits.put((7, rgba))
            game.exchange(sock)
            self.assertEqual(len(sock.sendall.call_args.args[0]), 10)
            game.status = status(c.PODIUM, 8)
            game.portraits.put((8, rgba))
            game.exchange(sock)
            self.assertEqual(len(sock.sendall.call_args.args[0]), 10)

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
