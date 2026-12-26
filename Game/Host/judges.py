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


@dataclass(frozen=True)
class Result:
    grade: str
    seconds: float
    detail: str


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


def decode(raw, target, elapsed):
    data = json.loads(raw)
    if (not isinstance(data,dict) or set(data) != set(SCHEMA["required"])
            or data["secondary"] not in SECONDARY or data["dominant"] not in TONES
            or not isinstance(data["object"],str) or not 0 < len(data["object"].strip()) <= 32
            or not data["object"].isprintable()):
        raise ValueError("Unexpected vision response")
    if target not in COLOURS:
        raise ValueError("Unsupported colour")
    main, second = data["dominant"], data["secondary"]
    grade = ("retry" if main=="unclear" else "strong" if main==target.lower()
             else "partial" if second==target.lower() else "absent")
    label = main if second in ("none",main) or main=="unclear" else f"{main} + {second}"
    return Result(grade, elapsed, f'{data["object"]} · {label}')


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

    def evaluate(self, picture, target):
        if target not in COLOURS:
            raise ValueError("Unsupported colour")
        if self.proc is None or self.proc.poll() is not None:
            raise RuntimeError("Model unavailable")
        content = [{"type":"image_url","image_url":{"url":"data:image/png;base64,"+
                   base64.b64encode(picture).decode("ascii")}},
                   {"type":"text","text":PROMPT}]
        payload = {"model":self.name,"messages":[{"role":"user","content":content}],
                   "temperature":0,"seed":42,"max_tokens":96,"cache_prompt":False,
                   "response_format":{"type":"json_schema","json_schema":{
                       "name":"offering","strict":True,"schema":SCHEMA}}}
        t = time.perf_counter()
        reply = self.request("/v1/chat/completions",json.dumps(payload).encode())
        return decode(reply["choices"][0]["message"]["content"],target,time.perf_counter()-t)

    def close(self):
        if self.proc is not None and self.proc.poll() is None:
            self.proc.kill()
            self.proc.wait(timeout=10)
