import os,sys,csv,threading,subprocess,traceback,urllib.request
from datetime import datetime
import tkinter as tk
from tkinter import ttk,messagebox,filedialog
ROOT=os.path.dirname(sys.executable if getattr(sys,"frozen",False) else os.path.abspath(__file__))
TOOLS=os.path.join(ROOT,"tools"); OUT=os.path.join(ROOT,"Descargas")
LOG=os.path.join(ROOT,"errores_descarga.log"); HIST=os.path.join(ROOT,"historial_descargas.csv")
def log(s):
    with open(LOG,"a",encoding="utf-8") as f:f.write(f"\n[{datetime.now():%Y-%m-%d %H:%M:%S}]\n{s}\n")
class App:
 def __init__(self,r):
    self.r=r;r.title("Descargador multimedia 2.1");r.geometry("880x650")
    self.mode=tk.StringVar(value="mp3");self.vq=tk.StringVar(value="best");self.aq=tk.StringVar(value="192");self.folder=tk.StringVar(value=OUT);self.status=tk.StringVar(value="Listo")
    self.items=[];self.busy=False;os.makedirs(OUT,exist_ok=True);self.ui();self.history()
 def ui(self):
    p=ttk.Frame(self.r,padding=12);p.pack(fill="both",expand=True)
    ttk.Label(p,text="DESCARGADOR MULTIMEDIA 2.1",font=("Segoe UI",16,"bold")).pack(anchor="w")
    ttk.Label(p,text="Diagnóstico técnico, registro de errores y actualización de yt-dlp.").pack(anchor="w",pady=(2,8))
    n=ttk.Notebook(p);n.pack(fill="both",expand=True);self.tabs=[ttk.Frame(n,padding=10) for _ in range(3)]
    for t,name in zip(self.tabs,["Descargar","Cola","Historial"]):n.add(t,text=name)
    f=self.tabs[0];ttk.Label(f,text="URL (una por línea):").pack(anchor="w")
    self.urls=tk.Text(f,height=7);self.urls.pack(fill="both",expand=True,pady=5)
    row=ttk.Frame(f);row.pack(fill="x")
    ttk.Radiobutton(row,text="MP4",variable=self.mode,value="mp4").pack(side="left")
    ttk.Radiobutton(row,text="MP3",variable=self.mode,value="mp3").pack(side="left",padx=10)
    ttk.Label(row,text="Video:").pack(side="left");ttk.Combobox(row,textvariable=self.vq,values=["best","1080p","720p","480p"],state="readonly",width=9).pack(side="left",padx=4)
    ttk.Label(row,text="Audio kbps:").pack(side="left");ttk.Combobox(row,textvariable=self.aq,values=["320","256","192","128"],state="readonly",width=8).pack(side="left",padx=4)
    row=ttk.Frame(f);row.pack(fill="x",pady=8);ttk.Entry(row,textvariable=self.folder).pack(side="left",fill="x",expand=True);ttk.Button(row,text="Examinar",command=self.choose).pack(side="left",padx=5)
    row=ttk.Frame(f);row.pack(fill="x")
    ttk.Button(row,text="Agregar a cola",command=self.add).pack(side="left")
    self.go=ttk.Button(row,text="Iniciar cola",command=self.start);self.go.pack(side="left",padx=5)
    ttk.Button(row,text="Abrir descargas",command=self.openout).pack(side="left")
    ttk.Button(row,text="Diagnóstico",command=self.diagnose).pack(side="left",padx=5)
    ttk.Button(row,text="Actualizar yt-dlp",command=self.update).pack(side="left")
    f=self.tabs[1];self.q=ttk.Treeview(f,columns=("url","fmt","state"),show="headings")
    for c,h,w in [("url","URL",590),("fmt","Formato",80),("state","Estado",110)]:self.q.heading(c,text=h);self.q.column(c,width=w)
    self.q.pack(fill="both",expand=True)
    row=ttk.Frame(f);row.pack(fill="x",pady=6);ttk.Button(row,text="Quitar seleccionada",command=self.remove).pack(side="left");ttk.Button(row,text="Limpiar cola",command=self.clear).pack(side="left",padx=6)
    f=self.tabs[2];self.h=ttk.Treeview(f,columns=("date","title","fmt","quality","result"),show="headings")
    for c,h,w in [("date","Fecha",145),("title","Título / URL",340),("fmt","Formato",70),("quality","Calidad",90),("result","Resultado",90)]:self.h.heading(c,text=h);self.h.column(c,width=w)
    self.h.pack(fill="both",expand=True);row=ttk.Frame(f);row.pack(fill="x",pady=6)
    ttk.Button(row,text="Actualizar historial",command=self.history).pack(side="left");ttk.Button(row,text="Abrir errores_descarga.log",command=self.openlog).pack(side="left",padx=6)
    ttk.Separator(p).pack(fill="x",pady=7);ttk.Label(p,textvariable=self.status).pack(anchor="w")
    self.pb=ttk.Progressbar(p,mode="indeterminate");self.pb.pack(fill="x",pady=5)
 def choose(self):
    x=filedialog.askdirectory(initialdir=self.folder.get())
    if x:self.folder.set(x)
 def openout(self):
    os.makedirs(self.folder.get(),exist_ok=True);os.startfile(self.folder.get())
 def openlog(self):
    if not os.path.exists(LOG):log("No se han registrado errores todavía.")
    os.startfile(LOG)
 def paths(self):return os.path.join(TOOLS,"yt-dlp.exe"),os.path.join(TOOLS,"ffmpeg.exe")
 def add(self):
    us=[x.strip() for x in self.urls.get("1.0","end").splitlines() if x.strip().startswith(("http://","https://"))]
    if not us:messagebox.showwarning("URL","Pega una o varias URL válidas.");return
    for u in us:
      fmt=self.mode.get().upper();quality=self.vq.get() if fmt=="MP4" else self.aq.get()+" kbps"
      self.items.append({"url":u,"fmt":fmt,"quality":quality,"state":"Pendiente"});self.q.insert("","end",values=(u,fmt,"Pendiente"))
    self.urls.delete("1.0","end");self.status.set(f"{len(us)} URL agregadas.")
 def remove(self):
    if self.busy:return
    for iid in reversed(self.q.selection()):
      i=self.q.index(iid);self.q.delete(iid);self.items.pop(i)
 def clear(self):
    if self.busy:return
    self.items=[]
    for i in self.q.get_children():self.q.delete(i)
 def diagnose(self):
    y,ff=self.paths();res=[]
    for x in (y,ff):
      res.append(os.path.basename(x)+(": encontrado" if os.path.isfile(x) else ": NO ENCONTRADO"))
      if os.path.isfile(x):
       try:
        p=subprocess.run([x,"--version" if x==y else "-version"],capture_output=True,text=True,timeout=20)
        res.append((p.stdout or p.stderr).splitlines()[0])
       except Exception as e:res.append("Error versión: "+repr(e))
    try:
      with urllib.request.urlopen("https://www.youtube.com",timeout=12) as x:res.append("HTTPS YouTube: HTTP "+str(x.status))
    except Exception as e:res.append("HTTPS YouTube FALLÓ: "+repr(e))
    s="\n".join(res);log("DIAGNÓSTICO\n"+s);messagebox.showinfo("Diagnóstico",s+"\n\nDetalle guardado en errores_descarga.log")
 def update(self):
    y,_=self.paths()
    if self.busy:messagebox.showwarning("En proceso","Espera que termine la cola.");return
    if not os.path.isfile(y):messagebox.showerror("yt-dlp","No se encontró tools\\yt-dlp.exe");return
    self.go.configure(state="disabled");self.status.set("Actualizando yt-dlp...")
    threading.Thread(target=self._update,args=(y,),daemon=True).start()
 def _update(self,y):
    try:
      p=subprocess.run([y,"-U"],capture_output=True,text=True,timeout=180);s=(p.stdout or "")+"\n"+(p.stderr or "");log("UPDATE yt-dlp\n"+s)
      self.r.after(0,lambda:messagebox.showinfo("yt-dlp",s[-1800:] or "Proceso terminado."))
    except Exception:log(traceback.format_exc())
    self.r.after(0,lambda:self.go.configure(state="normal"));self.r.after(0,lambda:self.status.set("Actualización terminada."))
 def start(self):
    if self.busy:return
    if not self.items:messagebox.showinfo("Cola","Agrega primero una URL.");return
    y,ff=self.paths()
    if not os.path.isfile(y) or not os.path.isfile(ff):messagebox.showerror("Herramientas","Falta yt-dlp.exe o ffmpeg.exe en tools.");return
    self.busy=True;self.go.configure(state="disabled");self.pb.start(10);threading.Thread(target=self.worker,args=(y,),daemon=True).start()
 def worker(self,y):
    for i,it in enumerate(self.items):
      if it["state"]!="Pendiente":continue
      self.r.after(0,self.setstate,i,"Descargando")
      cmd=[y,"--verbose","--newline","--ffmpeg-location",TOOLS,"--windows-filenames","--no-playlist","-o",os.path.join(self.folder.get(),"%(title)s.%(ext)s")]
      if it["fmt"]=="MP3":cmd+=["-x","--audio-format","mp3","--audio-quality",it["quality"].split()[0]+"K"]
      else:
       q=it["quality"];fmt="bv*+ba/b" if q=="best" else f"bv*[height<={q[:-1]}]+ba/b[height<={q[:-1]}]";cmd+=["-f",fmt,"--merge-output-format","mp4"]
      cmd.append(it["url"])
      try:
       p=subprocess.run(cmd,capture_output=True,text=True,encoding="utf-8",errors="replace")
       details=f"URL: {it['url']}\nEXIT CODE: {p.returncode}\n--- STDOUT ---\n{p.stdout}\n--- STDERR ---\n{p.stderr}"
       log("DOWNLOAD "+details);ok=p.returncode==0;title=it["url"]
       for line in p.stdout.splitlines():
        if "Destination:" in line:title=line.split("Destination:",1)[-1].strip()
      except Exception:
       details=traceback.format_exc();log(details);ok=False;title=it["url"]
      it["state"]="Correcto" if ok else "Fallido"
      self.savehist(it,title,details)
      self.r.after(0,self.setstate,i,it["state"])
    self.r.after(0,self.finish)
 def setstate(self,i,s):
    rows=self.q.get_children()
    if i<len(rows):
      v=list(self.q.item(rows[i],"values"));v[2]=s;self.q.item(rows[i],values=v)
 def savehist(self,it,title,details):
    exists=os.path.exists(HIST)
    with open(HIST,"a",newline="",encoding="utf-8-sig") as f:
      w=csv.writer(f)
      if not exists:w.writerow(["Fecha","Titulo","URL","Formato","Calidad","Resultado","Detalle"])
      w.writerow([datetime.now().strftime("%Y-%m-%d %H:%M:%S"),title,it["url"],it["fmt"],it["quality"],it["state"],details[-1200:]])
    self.r.after(0,self.history)
 def history(self):
    if not hasattr(self,"h"):return
    for i in self.h.get_children():self.h.delete(i)
    if os.path.exists(HIST):
      with open(HIST,encoding="utf-8-sig",newline="") as f:
       for x in list(csv.DictReader(f))[-500:][::-1]:self.h.insert("","end",values=(x.get("Fecha"),x.get("Titulo"),x.get("Formato"),x.get("Calidad"),x.get("Resultado")))
 def finish(self):
    self.busy=False;self.pb.stop();self.go.configure(state="normal");self.status.set("Proceso terminado. Consulta errores_descarga.log si hubo fallos.")
    messagebox.showinfo("Descargas","Proceso terminado. Si hay fallos, abre errores_descarga.log.")
if __name__=="__main__":
 r=tk.Tk();App(r);r.mainloop()
