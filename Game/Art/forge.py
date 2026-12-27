"""Build the portable, rigged festival cast from the adjacent sources."""
from pathlib import Path
import struct
from dragons import Dragon, PALETTES
from performance import rehearse
from regalia import props


def models():
    for name in PALETTES:
        yield rehearse(Dragon(name))
    yield from props()


def main():
    path=Path(__file__).resolve().parents[1]/"Assets/Resources/Menagerie.bytes"
    with path.open("wb") as file:
        file.write(b"HSD1\0")
        count=0
        for model in models():
            model.save(file)
            count+=1
        file.seek(4)
        file.write(struct.pack("B",count))
    print(path.name,path.stat().st_size,"bytes")


if __name__=="__main__":main()
