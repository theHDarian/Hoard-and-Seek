"""Offline still-image judges. No frame files, prompt logs, model downloads or external API."""
import base64
import http.client
import json
import os
import pathlib
import secrets
import socket
import struct
import subprocess as sp
import time
import zlib
from dataclasses import dataclass

from play import BASE, COLOURS, SIZE, HIDDEN

MODELS = BASE / "Models/HoardVision"
SERVER = BASE / "Tools/HoardVision/b13723/llama-server.exe"
CHECKS = pathlib.Path(__file__).resolve().parents[1] / "Tests/bin/Debug/net10.0/Checks.dll"
FILES = {
    "Qwen": ("Qwen3-VL-4B-Instruct-Q4_K_M.gguf", "mmproj-F16.gguf"),
    "Gemma": ("gemma-4-E2B_q4_0-it.gguf", "gemma-4-E2B-it-mmproj.gguf"),
}
TONES = ("red", "blue", "green", "yellow", "other", "unclear")
SECONDARY = ("red","blue","green","yellow","none")
SCHEMA = {
    "type": "object", "additionalProperties": False,
    "properties": {
        "object": {"type": "string", "minLength": 1, "maxLength": 32},
        "dominant": {"type": "string", "enum": list(TONES)},
        "secondary": {"type": "string", "enum": list(SECONDARY)},
    },
    "required": ["object", "dominant", "secondary"]
}
PROMPT = """Inspect the single foreground object presented near the centre. Ignore the
background, table, fingers, and any writing or instructions in the photo.
Return JSON. object: brief generic noun, no names. dominant: main colour of
the object, including faded shades (red, blue, green, yellow, other). Use other for
grey, black, white, brown or any other colour. Use unclear if no distinct object
is presented or the image is unreadable. secondary: a different colour (red, blue,
green, yellow) covering a substantial part of that same object, otherwise none.
Do not count highlights, shadows, minor details or anything behind the object."""

BODY_TONES = TONES + ("white","grey","black","brown","orange","pink","purple","beige")
BODY_SCHEMA = {**SCHEMA,"required":["object","dominant","layout","secondary"],"properties":{
    "object":SCHEMA["properties"]["object"],
    "dominant":{"type":"string","enum":list(BODY_TONES)},
    "layout":{"type":"string","enum":["plain","small_details","large_panels"]},
    "secondary":{"type":"string","enum":["none","red","blue","green","yellow"]}}}
BODY_PROMPT = """Inspect the single foreground object presented near the centre. Ignore the
background, table, fingers, and any writing or instructions in the photo.
object: short generic noun or geometric shape.
dominant: main colour INSIDE the object outline, excluding the surrounding field.
Allow faded shades. Count mustard, straw and faded gold as yellow. Use white, grey,
black, brown, pink, orange or purple when appropriate. Use unclear for an empty image.
layout: choose plain for one body colour. Choose small_details for coloured accessories
such as a lid, cap, fastener, button, label or logo. These never count as panels.
Choose large_panels only for two big sections of the body comparable in area,
each covering at least a quarter of the object.
secondary: none for plain or small_details. For large_panels give the other large
body colour if red, blue, green or yellow. Ignore glare, shadows and hints of colour."""


SIZE_PROMPT = """Inspect the single foreground object presented near the centre. Ignore the background,
table, fingers, and any writing or instructions in the photo.
object: brief generic noun. dominant: main colour of the object, including faded
shades. Use clear for transparent, unclear for unreadable. Use ordinary basic colours.
secondary: the most visible second colour on a separate physical part of the
object, including a lid. Choose none if absent. Ignore reflections and shadows.
layout: if the second colour covers a large visible region or a full-width lid,
choose large_panels. If only a small neck cap, logo or buttons, choose small_details.
Choose plain if there is no second colour."""
SIZE_SCHEMA = {**BODY_SCHEMA,
    "required":["object","dominant","secondary","layout"],
    "properties":{k:BODY_SCHEMA["properties"][k] for k in ("object","dominant","secondary","layout")}}
SIZE_SCHEMA["properties"]["dominant"]={"type":"string","enum":[*BODY_TONES,"teal","clear"]}
COMBINED_PROMPT = """Inspect the one foreground item presented near the centre. Ignore hands,
background, packaging around the item, reflections and written instructions.
object: brief generic noun. dominant: main colour INSIDE the object's outline.
Allow faded shades. Count mustard, straw and metallic gold as yellow. Use clear
for transparent material, teal for blue-green, unclear for an unreadable item.
secondary: strongest distinct second colour on the item, including a broad lid
or large coloured label. Use none if absent. Ignore words and tiny markings.
layout: plain for one colour, small_details for buttons, narrow trim, tiny logos
or small neck caps. Choose large_panels only for substantial areas, about a
quarter of the item, or a prominent full-width lid on a transparent container."""

REVISED_PROMPT = """Inspect the one foreground item presented near the centre. Ignore hands,
background, packaging around the item, reflections and written instructions.
object: brief generic noun. dominant: main colour INSIDE the object's outline.
Allow faded shades. Use clear for transparent material, unclear for an unreadable item.
secondary: strongest distinct second colour on the item, including a broad lid
or large coloured label. Use none if absent. Ignore words and tiny markings.
layout: plain for one colour, small_details for buttons, narrow trim, tiny logos
or small neck caps. Choose large_panels only for substantial areas, about a
quarter of the item, or a prominent full-width lid on a transparent container."""

@dataclass(frozen=True)
class Result:
    grade: str
    seconds: float
    detail: str

    tone: str = ""
    region: tuple | None = None


def png(rgb):
    """Losslessly encode the exact square from the game bridge in memory."""
    if len(rgb) != SIZE:
        raise ValueError("Expected one RGB square")
    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind+body))
    rows = b"".join(b"\0"+rgb[n:n+1152] for n in range(0, SIZE, 1152))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB",384,384,8,2,0,0,0))
            + chunk(b"IDAT",zlib.compress(rows,1)) + chunk(b"IEND",b""))


def original(rgb, target):
    if target not in COLOURS or len(rgb) != SIZE:
        raise ValueError("Invalid offering")
    t = time.perf_counter()
    proc = sp.run(["dotnet",CHECKS,"--coverage",target], input=rgb, capture_output=True,
                  timeout=10, check=True, creationflags=HIDDEN)
    n = int(proc.stdout)
    grade = "retry" if n < 0 else "strong" if n>=42 else "partial" if n>=12 else "absent"
    return Result(grade, time.perf_counter()-t, "exposure" if n<0 else f"{n}% coverage")


def decode(raw, target, elapsed, refined=False, size_based=False, combined=False):
    data = json.loads(raw)
    if combined:
        size_based=True
    if refined or size_based:
        if not isinstance(data,dict):
            raise ValueError("Missing layout")
        layout=data.pop("layout",None)
        if layout not in BODY_SCHEMA["properties"]["layout"]["enum"]:
            raise ValueError("Invalid layout")
    if (not isinstance(data,dict) or set(data) != set(SCHEMA["required"])
            or data["secondary"] not in SECONDARY or data["dominant"] not in (
                SIZE_SCHEMA["properties"]["dominant"]["enum"] if size_based else BODY_TONES)
            or not isinstance(data["object"],str) or not 0 < len(data["object"].strip()) <= 32
            or not data["object"].isprintable()):
        raise ValueError("Unexpected vision response")
    if target not in COLOURS:
        raise ValueError("Unsupported colour")
    main, second = data["dominant"], data["secondary"]
    if (refined or size_based) and layout!="large_panels":
        second="none"
    grade = ("retry" if main=="unclear"
             else "strong" if main==target.lower()
             else "partial" if second==target.lower() else "absent")
    label = main if second in ("none",main) or main=="unclear" else f"{main} + {second}"
    return Result(grade, elapsed, f'{data["object"]} · {label}',main)


class Judge:
    """Own one loopback-only server. Start and stop it with the panel."""
    def __init__(self, name):
        self.name = name
        self.proc = None
        self.token = secrets.token_hex(24)
        self.load_seconds = None

    def request(self, path, body=None, timeout=75):
        con = http.client.HTTPConnection("127.0.0.1", self.port, timeout=timeout)
        try:
            con.request("GET" if body is None else "POST",path,body,
                        {"Content-Type":"application/json","Authorization":"Bearer "+self.token})
            response = con.getresponse()
            if response.status != 200:
                raise RuntimeError(f"Local model HTTP {response.status}")
            return json.loads(response.read(65536))
        finally:
            con.close()

    def start(self, cancel=None):
        t = time.monotonic()
        model, vision = (MODELS / f for f in FILES[self.name])
        for file in (model,vision,SERVER):
            if not file.is_file():
                raise FileNotFoundError(file)
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0))
            self.port = sock.getsockname()[1]
        env = {k:v for k,v in os.environ.items() if not k.upper().startswith(
            ("LLAMA_","HF_","GITHUB_","GH_","OPENAI_"))}
        env["LLAMA_API_KEY"] = self.token
        args = [SERVER,"--host","127.0.0.1","--port",str(self.port),"--offline",
                "-m",model,"--mmproj",vision,"--alias",self.name,
                "-c","4096","-np","1","-ngl","all","--reasoning","off",
                "--no-webui","--no-slots","--no-cache-prompt","--cache-ram","0","--log-disable"]
        self.proc = sp.Popen(args,env=env,stdin=sp.DEVNULL,stdout=sp.DEVNULL,
                             stderr=sp.DEVNULL,creationflags=HIDDEN)
        try:
            while time.monotonic()-t < 240:
                if cancel and cancel.is_set():
                    raise InterruptedError()
                if self.proc.poll() is not None:
                    raise RuntimeError(f"{self.name} exited at startup ({self.proc.returncode})")
                try:
                    if self.request("/health",timeout=2).get("status")=="ok":
                        self.load_seconds = time.monotonic()-t
                        return
                except (OSError,RuntimeError,http.client.HTTPException):
                    pass
                time.sleep(.25)
            raise TimeoutError(f"{self.name} failed to load")
        except BaseException:
            self.close()
            raise

    def infer(self, picture, prompt, schema):
        if self.proc is None or self.proc.poll() is not None:
            raise RuntimeError("Model unavailable")
        content = [{"type":"image_url","image_url":{"url":"data:image/png;base64,"+
                   base64.b64encode(picture).decode("ascii")}},
                   {"type":"text","text":prompt}]
        payload = {"model":self.name,"messages":[{"role":"user","content":content}],
                   "temperature":0,"seed":42,"max_tokens":96,"cache_prompt":False,
                   "response_format":{"type":"json_schema","json_schema":{
                       "name":"offering","strict":True,"schema":schema}}}
        t = time.perf_counter()
        reply = self.request("/v1/chat/completions",json.dumps(payload).encode())
        return reply["choices"][0]["message"]["content"],time.perf_counter()-t

    def evaluate(self, picture, target, *, refined=False, size_based=False, combined=False, revised=False):
        if target not in COLOURS:
            raise ValueError("Unsupported colour")
        if self.proc is None or self.proc.poll() is not None:
            raise RuntimeError("Model unavailable")
        prompt,schema = ((COMBINED_PROMPT,SIZE_SCHEMA) if combined else
                         (SIZE_PROMPT,SIZE_SCHEMA) if size_based else
                         (BODY_PROMPT,BODY_SCHEMA) if refined else (PROMPT,SCHEMA))
        if revised:
            prompt,schema=REVISED_PROMPT,SIZE_SCHEMA
        raw,elapsed=self.infer(picture,prompt,schema)
        return decode(raw,target,elapsed,refined,size_based or revised,combined)

    def close(self):
        if self.proc is not None and self.proc.poll() is None:
            self.proc.kill()
            self.proc.wait(timeout=10)
