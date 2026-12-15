"""Aplicación de escritorio: elige libros, genera sus grafos y ábrelos en el navegador."""
import os
import queue
import subprocess
import sys
import threading
import webbrowser
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from tkinter.scrolledtext import ScrolledText

from . import __version__
from .lectores import EXTENSIONES, leer_seguro, resumen_estructura
from .proceso import procesar_libro

CARPETA_DEFECTO = os.path.join(os.path.expanduser("~"), "Documents", "Grafos de libros")


def abrir_ruta(ruta):
    if sys.platform.startswith("win"):
        os.startfile(ruta)  # noqa: S606 — abrir carpeta o archivo con la aplicación del sistema
    elif sys.platform == "darwin":
        subprocess.run(["open", ruta])
    else:
        subprocess.run(["xdg-open", ruta])


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Grafos de libros %s" % __version__)
        self.geometry("880x660")
        self.minsize(720, 540)
        self.cola = queue.Queue()
        self.hilo = None
        self.cancelar = threading.Event()
        self.ultimo_html = None
        self._construir()
        self.after(100, self._vaciar_cola)

    # ------------------------------------------------------------ interfaz
    def _construir(self):
        estilo = ttk.Style(self)
        if "vista" in estilo.theme_names():
            estilo.theme_use("vista")
        raiz = ttk.Frame(self, padding=12)
        raiz.pack(fill="both", expand=True)

        # Libros
        marco = ttk.LabelFrame(raiz, text="1. Libros (PDF, EPUB, DOCX, TXT, MD, HTML; MOBI/AZW/RTF/FB2/ODT con Calibre)",
                               padding=8)
        marco.pack(fill="both", expand=False)
        self.lista = tk.Listbox(marco, height=7, selectmode="extended", activestyle="none")
        self.lista.pack(side="left", fill="both", expand=True)
        barra = ttk.Scrollbar(marco, orient="vertical", command=self.lista.yview)
        barra.pack(side="left", fill="y")
        self.lista.config(yscrollcommand=barra.set)
        botones = ttk.Frame(marco, padding=(8, 0, 0, 0))
        botones.pack(side="left", fill="y")
        ttk.Button(botones, text="Añadir libros…", command=self._anadir).pack(fill="x", pady=2)
        ttk.Button(botones, text="Añadir carpeta…", command=self._anadir_carpeta).pack(fill="x", pady=2)
        ttk.Button(botones, text="Quitar", command=self._quitar).pack(fill="x", pady=2)
        ttk.Button(botones, text="Vaciar", command=lambda: self.lista.delete(0, "end")).pack(fill="x", pady=2)
        ttk.Button(botones, text="Ver estructura", command=self._ver_estructura).pack(fill="x", pady=(10, 2))

        # Salida
        marco = ttk.LabelFrame(raiz, text="2. Carpeta de salida", padding=8)
        marco.pack(fill="x", pady=(10, 0))
        self.salida = tk.StringVar(value=CARPETA_DEFECTO)
        ttk.Entry(marco, textvariable=self.salida).pack(side="left", fill="x", expand=True)
        ttk.Button(marco, text="Elegir…", command=self._elegir_salida).pack(side="left", padx=(8, 0))
        ttk.Button(marco, text="Abrir", command=lambda: self._abrir_carpeta()).pack(side="left", padx=(4, 0))

        # Modo
        marco = ttk.LabelFrame(raiz, text="3. Cómo generar el grafo", padding=8)
        marco.pack(fill="x", pady=(10, 0))
        self.modo = tk.StringVar(value="local")
        ttk.Radiobutton(marco, text="Local, sin IA: gratis y sin conexión (estructura del índice + conceptos "
                                    "por frecuencia)", variable=self.modo, value="local",
                        command=self._modo_cambiado).grid(row=0, column=0, columnspan=4, sticky="w")
        ttk.Radiobutton(marco, text="Con Claude: resúmenes, ideas clave y prerrequisitos mucho más ricos "
                                    "(usa créditos de la API de Anthropic)", variable=self.modo, value="ia",
                        command=self._modo_cambiado).grid(row=1, column=0, columnspan=4, sticky="w")
        from .ia import MODELOS, MODELO_POR_DEFECTO
        self.modelos = MODELOS
        ttk.Label(marco, text="Modelo:").grid(row=2, column=0, sticky="w", padx=(22, 4), pady=(6, 0))
        self.modelo = ttk.Combobox(marco, state="readonly", width=38,
                                   values=[v[0] for v in MODELOS.values()])
        self.modelo.set(MODELOS[MODELO_POR_DEFECTO][0])
        self.modelo.grid(row=2, column=1, sticky="w", pady=(6, 0))
        ttk.Label(marco, text="Clave de API:").grid(row=3, column=0, sticky="w", padx=(22, 4), pady=(4, 0))
        self.clave = tk.StringVar(value="")
        self.campo_clave = ttk.Entry(marco, textvariable=self.clave, show="•", width=40)
        self.campo_clave.grid(row=3, column=1, sticky="w", pady=(4, 0))
        ttk.Label(marco, text="vacía = usar ANTHROPIC_API_KEY o `ant auth login`", foreground="#666").grid(
            row=3, column=2, sticky="w", padx=6, pady=(4, 0))
        self._modo_cambiado()

        # Acciones
        acciones = ttk.Frame(raiz)
        acciones.pack(fill="x", pady=(10, 0))
        self.boton_generar = ttk.Button(acciones, text="Generar grafos", command=self._generar)
        self.boton_generar.pack(side="left")
        self.boton_cancelar = ttk.Button(acciones, text="Cancelar", command=self._cancelar, state="disabled")
        self.boton_cancelar.pack(side="left", padx=6)
        self.boton_ver = ttk.Button(acciones, text="Abrir último grafo", command=self._abrir_ultimo,
                                    state="disabled")
        self.boton_ver.pack(side="left")
        self.estado = ttk.Label(acciones, text="")
        self.estado.pack(side="right")
        self.barra = ttk.Progressbar(raiz, mode="determinate")
        self.barra.pack(fill="x", pady=(8, 0))

        self.log = ScrolledText(raiz, height=12, state="disabled", wrap="word", font=("Consolas", 9))
        self.log.pack(fill="both", expand=True, pady=(8, 0))
        self._escribir("Añade libros, elige el modo y pulsa «Generar grafos». Cada libro produce una carpeta "
                       "con el grafo interactivo (.html), los datos (.json), CSV, GraphML y un README.\n")

    def _modo_cambiado(self):
        estado = "readonly" if self.modo.get() == "ia" else "disabled"
        self.modelo.config(state=estado)
        self.campo_clave.config(state="normal" if self.modo.get() == "ia" else "disabled")

    # ------------------------------------------------------------ lista de libros
    def _rutas(self):
        return list(self.lista.get(0, "end"))

    def _meter(self, rutas):
        ya = set(self._rutas())
        for r in rutas:
            if r not in ya and os.path.splitext(r)[1].lower() in EXTENSIONES:
                self.lista.insert("end", r)
                ya.add(r)

    def _anadir(self):
        tipos = [("Libros", " ".join("*" + e for e in EXTENSIONES)), ("Todos", "*.*")]
        self._meter(filedialog.askopenfilenames(title="Elegir libros", filetypes=tipos))

    def _anadir_carpeta(self):
        carpeta = filedialog.askdirectory(title="Elegir carpeta con libros")
        if carpeta:
            self._meter(sorted(os.path.join(carpeta, f) for f in os.listdir(carpeta)))

    def _quitar(self):
        for i in reversed(self.lista.curselection()):
            self.lista.delete(i)

    def _ver_estructura(self):
        sel = self.lista.curselection()
        if not sel:
            messagebox.showinfo("Ver estructura", "Selecciona un libro de la lista.")
            return
        ruta = self.lista.get(sel[0])

        def tarea():
            self._log("Estructura de %s" % os.path.basename(ruta))
            libro = leer_seguro(ruta, self._log)
            if libro:
                self._log("  «%s» — %s. %s" % (libro.titulo, libro.autor or "autor desconocido",
                                                 resumen_estructura(libro)))
                for c in libro.capitulos:
                    self._log("   • %s%s (%d secciones)" % (("[%s] " % c.parte) if c.parte else "", c.titulo,
                                                            len(c.secciones)))
        threading.Thread(target=tarea, daemon=True).start()

    def _elegir_salida(self):
        c = filedialog.askdirectory(title="Carpeta donde guardar los grafos", initialdir=self.salida.get())
        if c:
            self.salida.set(c)

    def _abrir_carpeta(self, ruta=None):
        ruta = ruta or self.salida.get()
        os.makedirs(ruta, exist_ok=True)
        abrir_ruta(ruta)

    def _abrir_ultimo(self):
        if self.ultimo_html:
            webbrowser.open("file:///" + self.ultimo_html.replace("\\", "/"))

    # ------------------------------------------------------------ generación
    def _generar(self):
        rutas = self._rutas()
        if not rutas:
            messagebox.showinfo("Generar", "Primero añade al menos un libro.")
            return
        modo = "local"
        modelo = None
        if self.modo.get() == "ia":
            modelo = next(k for k, v in self.modelos.items() if v[0] == self.modelo.get())
            modo = "ia:" + modelo
            if not messagebox.askokcancel(
                    "Usar la API de Anthropic",
                    "Se enviará el texto de %d libro(s) a la API de Anthropic con %s y se cobrará a tu cuenta. "
                    "Antes de cada libro verás el coste estimado en el registro.\n\n¿Continuar?"
                    % (len(rutas), self.modelos[modelo][0])):
                return
        self.cancelar.clear()
        self.boton_generar.config(state="disabled")
        self.boton_cancelar.config(state="normal")
        self.barra.config(value=0, maximum=100)
        salida, clave = self.salida.get(), self.clave.get().strip() or None
        self.hilo = threading.Thread(target=self._trabajo, args=(rutas, salida, modo, clave), daemon=True)
        self.hilo.start()

    def _trabajo(self, rutas, salida, modo, clave):
        hechos, fallos = 0, 0
        for k, ruta in enumerate(rutas):
            if self.cancelar.is_set():
                break
            self.cola.put(("estado", "Libro %d de %d" % (k + 1, len(rutas))))

            def progreso(a, b, k=k):
                self.cola.put(("barra", 100.0 * (k + a / max(b, 1)) / len(rutas)))
            res = procesar_libro(ruta, salida, modo, clave=clave, registro=self._log, progreso=progreso,
                                 cancelado=self.cancelar.is_set)
            if res:
                hechos += 1
                self.cola.put(("html", res["html"]))
            else:
                fallos += 1
            self.cola.put(("barra", 100.0 * (k + 1) / len(rutas)))
        self.cola.put(("fin", (hechos, fallos, self.cancelar.is_set())))

    def _cancelar(self):
        self.cancelar.set()
        self._log("Cancelando… (termina la llamada en curso)")

    # ------------------------------------------------------------ registro y cola
    def _log(self, texto):
        self.cola.put(("log", texto))

    def _escribir(self, texto):
        self.log.config(state="normal")
        self.log.insert("end", texto + "\n")
        self.log.see("end")
        self.log.config(state="disabled")

    def _vaciar_cola(self):
        try:
            while True:
                tipo, dato = self.cola.get_nowait()
                if tipo == "log":
                    self._escribir(dato)
                elif tipo == "barra":
                    self.barra.config(value=dato)
                elif tipo == "estado":
                    self.estado.config(text=dato)
                elif tipo == "html":
                    self.ultimo_html = dato
                    self.boton_ver.config(state="normal")
                elif tipo == "fin":
                    hechos, fallos, cancelado = dato
                    self.boton_generar.config(state="normal")
                    self.boton_cancelar.config(state="disabled")
                    self.estado.config(text="Cancelado" if cancelado else "Listo")
                    self._escribir("\n%s: %d grafo(s) generado(s), %d con error. Carpeta: %s\n" % (
                        "Cancelado" if cancelado else "Terminado", hechos, fallos, self.salida.get()))
        except queue.Empty:
            pass
        self.after(100, self._vaciar_cola)


def main():
    App().mainloop()


if __name__ == "__main__":
    main()
