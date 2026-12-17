import os, sys, csv, threading, subprocess
from datetime import datetime
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

APP_DIR = os.path.dirname(sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__))
TOOLS_DIR = os.path.join(APP_DIR, "tools")
DEFAULT_OUT = os.path.join(APP_DIR, "Descargas")
HISTORY_FILE = os.path.join(APP_DIR, "historial_descargas.csv")

class App:
    def __init__(self, root):
        self.root = root
        root.title("Descargador multimedia 2.0")
        root.geometry("850x610")
        root.minsize(760, 540)
        self.mode = tk.StringVar(value="video")
        self.vquality = tk.StringVar(value="best")
        self.aquality = tk.StringVar(value="192")
        self.folder = tk.StringVar(value=DEFAULT_OUT)
        self.status = tk.StringVar(value="Listo para agregar direcciones.")
        self.items, self.running = [], False
        self.ui()
        os.makedirs(DEFAULT_OUT, exist_ok=True)
        self.load_history()

    def ui(self):
        outer = ttk.Frame(self.root, padding=14); outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="DESCARGADOR MULTIMEDIA 2.0", font=("Segoe UI",16,"bold")).pack(anchor="w")
        ttk.Label(outer, text="Descarga contenido propio o autorizado.").pack(anchor="w", pady=(2,12))
        nb = ttk.Notebook(outer); nb.pack(fill="both", expand=True)
        self.tdownload, self.tqueue, self.thistory = (ttk.Frame(nb,padding=12) for _ in range(3))
        nb.add(self.tdownload,text="Descargar"); nb.add(self.tqueue,text="Cola de descargas"); nb.add(self.thistory,text="Historial")
        self.nb = nb
        f=self.tdownload
        ttk.Label(f,text="Direcciones web (una por línea):").pack(anchor="w")
        self.urls=tk.Text(f,height=8,wrap="word"); self.urls.pack(fill="both",expand=True,pady=(5,12))
        opt=ttk.LabelFrame(f,text="Opciones de descarga",padding=10); opt.pack(fill="x",pady=(0,10))
        r=ttk.Frame(opt); r.pack(fill="x")
        ttk.Radiobutton(r,text="Video MP4",variable=self.mode,value="video",command=self.quality_state).pack(side="left",padx=(0,16))
        ttk.Radiobutton(r,text="Audio MP3",variable=self.mode,value="mp3",command=self.quality_state).pack(side="left")
        r=ttk.Frame(opt); r.pack(fill="x",pady=6)
        ttk.Label(r,text="Calidad video:").pack(side="left")
        self.vcombo=ttk.Combobox(r,textvariable=self.vquality,values=["best","1080p","720p","480p"],state="readonly",width=10); self.vcombo.pack(side="left",padx=(6,20))
        ttk.Label(r,text="Calidad MP3:").pack(side="left")
        self.acombo=ttk.Combobox(r,textvariable=self.aquality,values=["320","256","192","128"],state="readonly",width=10); self.acombo.pack(side="left",padx=6)
        ttk.Label(f,text="Carpeta de destino:").pack(anchor="w")
        d=ttk.Frame(f); d.pack(fill="x",pady=(4,12))
        ttk.Entry(d,textvariable=self.folder).pack(side="left",fill="x",expand=True)
        ttk.Button(d,text="Examinar",command=self.choose).pack(side="left",padx=(8,0))
        b=ttk.Frame(f); b.pack(fill="x")
        ttk.Button(b,text="Agregar a la cola",command=self.add).pack(side="left")
        self.startbtn=ttk.Button(b,text="Iniciar cola",command=self.start); self.startbtn.pack(side="left",padx=8)
        ttk.Button(b,text="Abrir descargas",command=self.open_folder).pack(side="left")
        f=self.tqueue
        ttk.Label(f,text="Las direcciones se procesan una por una.").pack(anchor="w",pady=(0,8))
        self.qt=ttk.Treeview(f,columns=("url","fmt","status"),show="headings")
        for c,h,w in [("url","Dirección",510),("fmt","Formato",85),("status","Estado",130)]:
            self.qt.heading(c,text=h); self.qt.column(c,width=w,anchor="w" if c=="url" else "center")
        self.qt.pack(fill="both",expand=True)
        b=ttk.Frame(f); b.pack(fill="x",pady=10)
        ttk.Button(b,text="Quitar seleccionada",command=self.remove).pack(side="left")
        ttk.Button(b,text="Limpiar cola",command=self.clear).pack(side="left",padx=8)
        f=self.thistory
        self.ht=ttk.Treeview(f,columns=("date","title","fmt","quality","result"),show="headings")
        for c,h,w in [("date","Fecha",145),("title","Archivo / título",300),("fmt","Formato",75),("quality","Calidad",85),("result","Resultado",100)]:
            self.ht.heading(c,text=h); self.ht.column(c,width=w)
        self.ht.pack(fill="both",expand=True)
        b=ttk.Frame(f); b.pack(fill="x",pady=10)
        ttk.Button(b,text="Actualizar historial",command=self.load_history).pack(side="left")
        ttk.Button(b,text="Abrir descargas",command=self.open_folder).pack(side="left",padx=8)
        ttk.Separator(outer).pack(fill="x",pady=(10,6))
        ttk.Label(outer,textvariable=self.status,wraplength=800).pack(anchor="w")
        self.progress=ttk.Progressbar(outer,mode="indeterminate"); self.progress.pack(fill="x",pady=(6,0))
        self.quality_state()

    def quality_state(self):
        self.vcombo.configure(state="readonly" if self.mode.get()=="video" else "disabled")
        self.acombo.configure(state="readonly" if self.mode.get()=="mp3" else "disabled")
    def choose(self):
        p=filedialog.askdirectory(initialdir=self.folder.get())
        if p:self.folder.set(p)
    def open_folder(self):
        p=self.folder.get().strip() or DEFAULT_OUT; os.makedirs(p,exist_ok=True)
        try: os.startfile(p)
        except Exception as e: messagebox.showerror("Carpeta",str(e))
    def add(self):
        urls=[x.strip() for x in self.urls.get("1.0","end").splitlines() if x.strip()]
        urls=[u for u in urls if u.startswith(("https://","http://"))]
        if not urls:
            messagebox.showwarning("Direcciones","Pega al menos una URL válida, una por línea."); return
        fmt="MP4" if self.mode.get()=="video" else "MP3"
        quality=self.vquality.get() if fmt=="MP4" else self.aquality.get()+" kbps"
        for u in urls:
            item={"url":u,"fmt":fmt,"quality":quality,"status":"Pendiente"}
            self.items.append(item); self.qt.insert("","end",values=(u,fmt,"Pendiente"))
        self.urls.delete("1.0","end"); self.status.set(f"{len(urls)} dirección(es) agregada(s)."); self.nb.select(self.tqueue)
    def remove(self):
        if self.running: return
        for iid in reversed(self.qt.selection()):
            idx=self.qt.index(iid); self.qt.delete(iid)
            if idx<len(self.items): self.items.pop(idx)
    def clear(self):
        if self.running: return
        self.items.clear()
        for iid in self.qt.get_children(): self.qt.delete(iid)
        self.status.set("Cola vacía.")
    def start(self):
        if self.running:return
        if not self.items:
            messagebox.showinfo("Cola","Primero agrega una o más direcciones."); return
        y=os.path.join(TOOLS_DIR,"yt-dlp.exe"); ff=os.path.join(TOOLS_DIR,"ffmpeg.exe")
        if not os.path.isfile(y) or not os.path.isfile(ff):
            messagebox.showerror("Componentes","Faltan yt-dlp.exe o ffmpeg.exe en la carpeta tools."); return
        os.makedirs(self.folder.get(),exist_ok=True)
        self.running=True; self.startbtn.configure(state="disabled"); self.progress.start(10)
        threading.Thread(target=self.worker,args=(y,),daemon=True).start()
    def worker(self,ytdlp):
        for i,item in enumerate(self.items):
            if item["status"]!="Pendiente": continue
            self.root.after(0,self.set_status,i,"Descargando")
            self.root.after(0,self.status.set,f"Descargando {i+1} de {len(self.items)}...")
            ok,title,detail=self.download_one(ytdlp,item)
            result="Correcto" if ok else "Fallido"; item["status"]=result
            self.history(item,title,result)
            self.root.after(0,self.set_status,i,result)
            if not ok:self.root.after(0,self.status.set,"Error: "+detail[-220:])
        self.root.after(0,self.finish)
    def download_one(self,ytdlp,item):
        cmd=[ytdlp,"--ffmpeg-location",TOOLS_DIR,"--windows-filenames","--no-playlist",
             "-o",os.path.join(self.folder.get(),"%(title)s.%(ext)s"),
             "--print","after_move:filepath","--print","before_dl:%(title)s"]
        if item["fmt"]=="MP3":
            cmd += ["-x","--audio-format","mp3","--audio-quality",item["quality"].split()[0]+"K"]
        else:
            q=item["quality"]
            fmt="bv*+ba/b" if q=="best" else f"bv*[height<={q[:-1]}]+ba/b[height<={q[:-1]}]"
            cmd += ["-f",fmt,"--merge-output-format","mp4"]
        cmd.append(item["url"])
        try:
            p=subprocess.run(cmd,capture_output=True,text=True,encoding="utf-8",errors="replace")
            lines=[s.strip() for s in (p.stdout or "").splitlines() if s.strip()]
            title=lines[-2] if len(lines)>1 else (lines[-1] if lines else item["url"])
            return p.returncode==0,title,(p.stderr or p.stdout or "Error desconocido")
        except Exception as e:return False,item["url"],str(e)
    def set_status(self,i,s):
        rows=self.qt.get_children()
        if i<len(rows):
            vals=list(self.qt.item(rows[i],"values")); vals[2]=s; self.qt.item(rows[i],values=vals)
    def history(self,item,title,result):
        exists=os.path.isfile(HISTORY_FILE)
        with open(HISTORY_FILE,"a",newline="",encoding="utf-8-sig") as f:
            w=csv.writer(f)
            if not exists:w.writerow(["Fecha","Titulo","URL","Formato","Calidad","Resultado"])
            w.writerow([datetime.now().strftime("%Y-%m-%d %H:%M:%S"),title,item["url"],item["fmt"],item["quality"],result])
        self.root.after(0,self.load_history)
    def load_history(self):
        if not hasattr(self,"ht"):return
        for iid in self.ht.get_children():self.ht.delete(iid)
        if os.path.isfile(HISTORY_FILE):
            try:
                with open(HISTORY_FILE,"r",newline="",encoding="utf-8-sig") as f: rows=list(csv.DictReader(f))
                for r in reversed(rows[-500:]):
                    self.ht.insert("","end",values=(r.get("Fecha",""),r.get("Titulo",""),r.get("Formato",""),r.get("Calidad",""),r.get("Resultado","")))
            except Exception as e:self.status.set("No se pudo leer el historial: "+str(e))
    def finish(self):
        self.running=False; self.progress.stop(); self.startbtn.configure(state="normal")
        self.status.set("Proceso terminado. Revisa los estados y el historial.")
        self.load_history(); messagebox.showinfo("Descargas","La cola ha terminado. Revisa la pestaña Historial.")

if __name__=="__main__":
    root=tk.Tk(); App(root); root.mainloop()
