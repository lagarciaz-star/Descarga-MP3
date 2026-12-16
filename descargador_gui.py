import os
import sys
import threading
import subprocess
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

APP_DIR = os.path.dirname(sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__))
TOOLS_DIR = os.path.join(APP_DIR, "tools")
DEFAULT_OUT = os.path.join(APP_DIR, "Descargas")

class App:
    def __init__(self, root):
        self.root = root
        root.title("Descargador multimedia")
        root.geometry("650x410")
        root.minsize(600, 380)

        self.url = tk.StringVar()
        self.mode = tk.StringVar(value="video")
        self.quality = tk.StringVar(value="best")
        self.folder = tk.StringVar(value=DEFAULT_OUT)

        frame = ttk.Frame(root, padding=18)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="DESCARGADOR MULTIMEDIA", font=("Segoe UI", 16, "bold")).pack(anchor="w")
        ttk.Label(frame, text="Descarga contenido propio o autorizado.").pack(anchor="w", pady=(2, 16))

        ttk.Label(frame, text="URL del video:").pack(anchor="w")
        ttk.Entry(frame, textvariable=self.url).pack(fill="x", pady=(4, 12))

        modes = ttk.LabelFrame(frame, text="Formato", padding=10)
        modes.pack(fill="x", pady=4)
        ttk.Radiobutton(modes, text="Video MP4", variable=self.mode, value="video").pack(side="left", padx=8)
        ttk.Radiobutton(modes, text="Audio MP3", variable=self.mode, value="mp3").pack(side="left", padx=8)

        qrow = ttk.Frame(frame)
        qrow.pack(fill="x", pady=10)
        ttk.Label(qrow, text="Calidad de video:").pack(side="left")
        ttk.Combobox(qrow, textvariable=self.quality, values=["best", "1080p", "720p", "480p"], state="readonly", width=12).pack(side="left", padx=8)

        ttk.Label(frame, text="Carpeta de destino:").pack(anchor="w")
        dest = ttk.Frame(frame)
        dest.pack(fill="x", pady=(4, 12))
        ttk.Entry(dest, textvariable=self.folder).pack(side="left", fill="x", expand=True)
        ttk.Button(dest, text="Examinar", command=self.choose_folder).pack(side="left", padx=(8, 0))

        buttons = ttk.Frame(frame)
        buttons.pack(fill="x")
        self.go = ttk.Button(buttons, text="Iniciar descarga", command=self.start)
        self.go.pack(side="left")
        ttk.Button(buttons, text="Abrir descargas", command=self.open_folder).pack(side="left", padx=8)

        self.status = tk.StringVar(value="Listo.")
        ttk.Label(frame, textvariable=self.status, wraplength=600).pack(anchor="w", pady=(16, 0))

    def choose_folder(self):
        path = filedialog.askdirectory(initialdir=self.folder.get())
        if path:
            self.folder.set(path)

    def open_folder(self):
        os.makedirs(self.folder.get(), exist_ok=True)
        os.startfile(self.folder.get())

    def start(self):
        url = self.url.get().strip()
        if not url.startswith(("http://", "https://")):
            messagebox.showwarning("URL requerida", "Introduce una dirección web válida.")
            return
        ytdlp = os.path.join(TOOLS_DIR, "yt-dlp.exe")
        ffmpeg = os.path.join(TOOLS_DIR, "ffmpeg.exe")
        if not os.path.isfile(ytdlp) or not os.path.isfile(ffmpeg):
            messagebox.showerror("Faltan componentes", "No se encontraron yt-dlp.exe y ffmpeg.exe en la carpeta tools.")
            return
        os.makedirs(self.folder.get(), exist_ok=True)
        self.go.config(state="disabled")
        self.status.set("Procesando... No cierres la aplicación.")
        threading.Thread(target=self.download, args=(url, ytdlp, ffmpeg), daemon=True).start()

    def download(self, url, ytdlp, ffmpeg):
        out = self.folder.get()
        cmd = [ytdlp, "--ffmpeg-location", TOOLS_DIR, "--windows-filenames",
               "-o", os.path.join(out, "%(title)s.%(ext)s")]
        if self.mode.get() == "mp3":
            cmd += ["-x", "--audio-format", "mp3", "--audio-quality", "0"]
        else:
            q = self.quality.get()
            if q == "best":
                fmt = "bv*+ba/b"
            else:
                height = q.replace("p", "")
                fmt = f"bv*[height<={height}]+ba/b[height<={height}]"
            cmd += ["-f", fmt, "--merge-output-format", "mp4"]
        cmd += [url]
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
            if proc.returncode == 0:
                msg = "Descarga completada."
            else:
                detail = (proc.stderr or proc.stdout or "Error desconocido")[-1400:]
                msg = "No se pudo completar la descarga:\n" + detail
        except Exception as e:
            msg = f"Error: {e}"
        self.root.after(0, self.finish, msg)

    def finish(self, msg):
        self.status.set(msg)
        self.go.config(state="normal")
        if msg.startswith("Descarga completada"):
            messagebox.showinfo("Finalizado", msg)
        else:
            messagebox.showerror("Descarga", msg)

if __name__ == "__main__":
    os.makedirs(DEFAULT_OUT, exist_ok=True)
    root = tk.Tk()
    App(root)
    root.mainloop()
