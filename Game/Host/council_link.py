"""Local court display. No raw observations, drafts, screenshots or photos on this wire."""
from dataclasses import dataclass
import textwrap

from lab_link import Cabinet
from play import BASE, prepare
from council import REQUESTS


@dataclass(frozen=True)
class PublicCard:
    index: int
    stage: int
    line: str
    match: int | None = None
    statement: str = ""

    def pages(self):
        # World-space text uses a fixed font. The separate audience window retains full text.
        lines = []
        if self.statement:
            plain = self.statement.replace("<","(").replace(">",")")
            for chunk in textwrap.wrap(plain,38):
                # Keep each UTF-8 packet comfortably inside the Unity buffer.
                while len(chunk.encode())>90:
                    cut = 22
                    lines.append((7,None,chunk[:cut]))
                    chunk = chunk[cut:]
                if chunk:
                    lines.append((7,None,chunk))
        return lines+[(self.stage,self.match,self.line)]

    def packet(self, page=0):
        pages = self.pages()
        stage, match, text = pages[page % len(pages)]
        data = text.encode("utf-8")
        if (not 0<=self.index<len(REQUESTS) or not 0<=stage<=7 or
                match is not None and not 0<=match<=80 or not 1<=len(data)<=90 or
                not text.isprintable() or "<" in text):
            raise ValueError("Invalid audience card")
        return bytes((self.index,stage,255 if match is None else match,len(data)))+data


class CouncilLink(Cabinet):
    protocol = "COURT"
    package = "com.hoardseek.council"
    guest_port = 38495

    def __init__(self):
        super().__init__()
        self.card = PublicCard(0,6,"Opening the council chamber...").packet()

    def start(self):
        try:
            prepare(BASE/"Builds/HoardCouncil1.apk",1,self.package)
            if not self.stop.is_set():
                self.run()
        except Exception:
            self.connection = "PICO offline  /  PC only"
