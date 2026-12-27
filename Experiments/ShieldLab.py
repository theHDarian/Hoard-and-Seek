"""Standalone PS3 Eye still-image rehearsal. No file or network output."""
import sys
import time
import tkinter as tk
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import onnxruntime as ort
from PIL import Image, ImageDraw, ImageTk

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'Game' / 'Host'))
from play import Eye

HOME = Path(sys.prefix)
N = 384


class Segmenter:
    def __init__(self):
        options = ort.SessionOptions()
        options.intra_op_num_threads = 4
        def model(name):
            return ort.InferenceSession(str(HOME / (name+'.onnx')), options,
                                        providers=['CPUExecutionProvider'])
        self.encoder = model('vision_encoder')
        self.decoder = model('prompt_encoder_mask_decoder')

    def encode(self, image):
        pixels = np.asarray(image.resize((1024,1024), Image.Resampling.BILINEAR),
                            dtype=np.float32)/255
        pixels -= (.485,.456,.406)
        pixels /= (.229,.224,.225)
        return self.encoder.run(None, {'pixel_values':pixels.transpose(2,0,1)[None]})

    def masks(self, features, points):
        coords = np.array([p[:2] for p in points],np.float32)*1024/N
        scores, masks = self.decoder.run(None, {
            'input_points':coords[None,None],
            'input_labels':np.array([[ [p[2] for p in points] ]],np.int64),
            'image_embeddings':features[0], 'image_positional_embeddings':features[1]})
        out = []
        for i in scores[0,0].argsort()[::-1]:
            field = Image.fromarray(masks[0,0,i]).resize((N,N),Image.Resampling.BILINEAR)
            out.append(Image.fromarray((np.asarray(field)>0).astype(np.uint8)*255))
        return out


def backdrop(light):
    y,x = np.indices((N,N))
    tile = ((x//24 + y//24)%2)[...,None]
    return Image.fromarray(((np.array([232,228,216]) if light else
                             np.array([25,36,54])) + tile*12).astype(np.uint8))


class Lab:
    def __init__(self,w):
        self.w = w
        self.eye = Eye()
        self.pool = ThreadPoolExecutor(1)
        self.token = 0
        self.light = False
        self.ready = False
        self.deadline = None
        self.model = Segmenter()
        w.title('Hoard & Seek   /   PS3 Eye cutout study')
        w.configure(bg='#101827',padx=22,pady=16)
        w.resizable(False,False)
        def label(text,size=11,color='#f2f4fa'):
            a=tk.Label(w,text=text,fg=color,bg='#101827',font=('Segoe UI',size),anchor='w')
            a.pack(fill='x')
            return a
        label('A shield for a tiny knight',18)
        label('PS3 Eye    /    Local only    /    Camera stops on capture    /    No photos saved',10,'#8adfcf')
        stage=tk.Frame(w,bg='#101827')
        stage.pack(pady=9)
        self.panels=[]
        for i,name in enumerate(['Original   ·   Aim at the centre','Cutout   ·   Check the edges']):
            tk.Label(stage,text=name,font=('Segoe UI',10),fg='#ccd4df',bg='#101827').grid(row=0,column=i,sticky='w',padx=6)
            a=tk.Canvas(stage,width=N,height=N,highlightthickness=0,bg='#1b283d')
            a.grid(row=1,column=i,padx=6)
            self.panels.append(a)
        self.status=label('',11,'#ffdc95')
        label('Frozen original: left-click to keep, right-click to exclude. Shift-click to replace the centre point.',10)
        bar=tk.Frame(w,bg='#101827')
        bar.pack(pady=(12,0))
        self.buttons={}
        for key,func in [('Start Eye',self.start),('Capture (3s)',self.timer),('Freeze',self.freeze),
                         ('Undo',self.undo),('Other mask',self.cycle),('Backdrop',self.toggle),('Clear / Stop',self.clear)]:
            b=tk.Button(bar,text=key,command=func,relief='flat',font=('Segoe UI',10),
                        padx=10,pady=5,bg='#86e4ca' if key in ('Start Eye','Capture (3s)') else '#d6e2ef')
            b.pack(side='left',padx=3)
            self.buttons[key]=b
        self.panels[0].bind('<Button-1>',lambda e:self.point(e,1))
        self.panels[0].bind('<Button-3>',lambda e:self.point(e,0))
        w.bind('<Escape>',lambda e:self.clear())
        w.bind('<Return>',lambda e:self.freeze())
        w.protocol('WM_DELETE_WINDOW',self.close)
        self.clear()
        self.poll()

    def state(self,text,enabled=()):
        self.status.config(text=text)
        for k,b in self.buttons.items():
            b.config(state='normal' if k in (*enabled,'Clear / Stop') else 'disabled')

    def draw(self,i,image):
        a=self.panels[i]
        a.delete('all')
        a.photo=ImageTk.PhotoImage(image)
        a.create_image(0,0,anchor='nw',image=a.photo)

    def clear(self):
        self.token+=1
        self.eye.stop()
        self.live=self.ready=False
        self.deadline=self.features=self.original=self.results=None
        self.points=[]
        self.history=[]
        for a in self.panels:
            a.delete('all')
            a.photo=None
        self.draw(1,backdrop(self.light))
        self.state('Camera off. Start the Eye and centre one object. Esc clears both views.', ['Start Eye'])

    def close(self):
        self.clear()
        self.pool.shutdown(wait=False,cancel_futures=True)
        self.w.destroy()

    def start(self):
        self.clear()
        self.eye.start()
        self.live=True
        self.started=time.monotonic()
        self.state('Opening PS3 Eye…')

    def timer(self):
        self.deadline=time.monotonic()+3

    def poll(self):
        if self.live:
            frame=self.eye.get()
            now=time.monotonic()
            if frame:
                self.draw(0,Image.frombytes('RGB',(N,N),frame[1]))
                self.panels[0].create_oval(185,185,199,199,outline='#ffda61',width=2)
                if self.deadline is None:
                    self.state('Live  ·  Put the circle on the object, away from fingers.',['Capture (3s)','Freeze'])
                elif now>=self.deadline:
                    self.freeze()
                else:
                    self.state('Hold still…  %.1f s'%(self.deadline-now),['Freeze'])
                self.started=now
            elif self.eye.error or now-self.started>7:
                self.clear()
                self.state('No fresh PS3 Eye feed. Close other camera apps, check the cable and retry.',['Start Eye'])
            else:
                self.deadline=None
                self.state('Waiting for a fresh frame…')
        self.w.after(70,self.poll)

    def freeze(self):
        frame=self.eye.get() if self.live else None
        if not frame:return
        self.live=False
        self.eye.stop()
        self.original=Image.frombytes('RGB',(N,N),frame[1])
        self.points=[(192,192,1)]
        self.process()

    def process(self):
        self.ready=False
        self.state('Camera off  ·  Separating the object locally…')
        self.draw(0,self.original)
        self.draw(1,backdrop(self.light))
        for x,y,keep in self.points:
            self.panels[0].create_oval(x-5,y-5,x+5,y+5,fill='#38efad' if keep else '#ff5161',outline='#101827')
        token=self.token
        def work(image,features,points):
            t=time.perf_counter()
            if features is None:features=self.model.encode(image)
            return features,self.model.masks(features,points),time.perf_counter()-t
        job=self.pool.submit(work,self.original,self.features,self.points.copy())
        def finish():
            if token!=self.token:return
            if not job.done():
                self.w.after(30,finish)
                return
            try:self.features,self.results,self.elapsed=job.result()
            except Exception:
                self.clear()
                self.state('Processing failed. Camera off. Please retry.',['Start Eye'])
                return
            self.index=0
            self.ready=True
            self.display()
        self.w.after(30,finish)

    def display(self):
        mask=self.results[self.index]
        self.draw(1,Image.composite(self.original,backdrop(self.light),mask))
        mode='Centre only' if not self.history else f'{len(self.history)} edits'
        self.state(f'Camera off  ·  {mode}  ·  Mask {self.index+1}/3  ·  {self.elapsed:.2f} s  ·  Start Eye for another try',
                   ['Start Eye','Other mask','Backdrop']+(['Undo'] if self.history else []))

    def point(self,e,keep):
        if self.ready:
            self.history.append(self.points.copy())
            if keep and e.state & 1:self.points=[(e.x,e.y,1)]
            else:self.points.append((e.x,e.y,keep))
            self.process()

    def undo(self):
        if self.history:
            self.points=self.history.pop()
            self.process()

    def cycle(self):
        self.index=(self.index+1)%3
        self.display()

    def toggle(self):
        self.light=not self.light
        self.display()


if __name__=='__main__':
    root=tk.Tk()
    Lab(root)
    root.mainloop()
