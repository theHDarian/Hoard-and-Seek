"""Optional read-only Unity companion. Send only an index, stage, mark and authored caption."""
from play import BASE, Play, prepare, read_all

APK = BASE / "Builds/HoardLab1.apk"
STAGES = ("ready", "live", "review", "busy", "result", "error", "loading")


def packet(index, stage, score, caption):
    # Unlike the hunt transport, there is no preview or image field.
    data = caption.encode("ascii")
    if not (0 <= index < 6 and score in (None, 0, 40, 80) and
            1 <= len(data) <= 90 and caption.isprintable() and "<" not in caption):
        raise ValueError("Invalid display card")
    return bytes((index, STAGES.index(stage), 255 if score is None else score, len(data))) + data


def send_card(peer, data):
    peer.sendall(data)
    if read_all(peer, 4) != data[:4]:
        raise ValueError("Card acknowledgement mismatch")


class Cabinet(Play):
    protocol = "BOOK1"
    package = "com.hoardseek.lab"
    guest_port = 38494

    def __init__(self):
        super().__init__()
        self.card = packet(0, "loading", None, "Opening the book...")
        self.connection = "PICO connecting"
        self.displayed = None

    def loop(self, peer):
        while not self.stop.is_set():
            current = self.card
            send_card(peer, current)
            self.displayed = current
            self.connection = "PICO connected"
            self.stop.wait(.18)

    def start(self):
        try:
            prepare(APK, 1, self.package)
            if not self.stop.is_set():
                self.run()
        except Exception:
            self.connection = "PICO offline  /  PC only"
