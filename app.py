"""Interfaz de escritorio para la demostración del asistente."""

from queue import Empty, Queue
from threading import Thread
import tkinter as tk
from tkinter import ttk

from asistente import AsistenteError, MODEL, responder


FONDO = "#edf2f8"
PANEL = "#ffffff"
CAMPO = "#f6f8fc"
BORDE = "#d5dfec"
TEXTO = "#162641"
SECUNDARIO = "#4b5e78"
CABECERA = "#132641"
AZUL = "#244db7"
AZUL_ACTIVO = "#1c3e96"
TIPOGRAFIA = "Segoe UI"

CONSULTAS = (
    ("Pedido", "Mi pedido todavía no llega, ¿cómo puedo consultar su estado?"),
    ("Cancelación", "Quiero anular mi compra antes de que salga. ¿Qué puedo hacer?"),
    ("Reembolso", "El producto salió defectuoso. ¿Cómo solicito un reembolso?"),
)


class Ventana:
    def __init__(self, root):
        self.root = root
        self.resultados = Queue()
        root.title("Asistente de soporte")
        root.geometry("1040x620")
        root.minsize(800, 560)
        root.configure(background=FONDO)
        self.configurar_estilos()
        self.crear_cabecera()

        area = ttk.Frame(root, style="Fondo.TFrame", padding=(20, 16, 20, 12))
        area.pack(fill="both", expand=True)
        area.columnconfigure(0, weight=2, minsize=320)
        area.columnconfigure(1, weight=3, minsize=400)
        area.rowconfigure(0, weight=1)

        consulta = self.crear_panel(area, 0)
        resultados = self.crear_panel(area, 1)
        self.crear_consulta(consulta)
        self.crear_resultados(resultados)
        self.crear_estado()
        self.poner_consulta(CONSULTAS[0][1])

    def configurar_estilos(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure(".", font=(TIPOGRAFIA, 11))
        style.configure("Fondo.TFrame", background=FONDO)
        style.configure("Panel.TFrame", background=PANEL)
        style.configure("Panel.TLabel", background=PANEL, foreground=TEXTO)
        style.configure("Titulo.TLabel", background=PANEL, foreground=TEXTO,
                        font=(TIPOGRAFIA, 16, "bold"))
        style.configure("Ayuda.TLabel", background=PANEL, foreground=SECUNDARIO,
                        font=(TIPOGRAFIA, 10))
        style.configure("Estado.TLabel", background=FONDO, foreground=SECUNDARIO,
                        font=(TIPOGRAFIA, 10))
        style.configure("Error.TLabel", background=FONDO, foreground="#9d293c",
                        font=(TIPOGRAFIA, 10, "bold"))
        style.configure("Accion.TButton", background=AZUL, foreground=PANEL,
                        bordercolor=AZUL, lightcolor=AZUL, darkcolor=AZUL,
                        focuscolor=PANEL, padding=(12, 10), font=(TIPOGRAFIA, 11, "bold"))
        style.map("Accion.TButton",
                  background=[("disabled", "#dce5f4"), ("active", AZUL_ACTIVO)],
                  foreground=[("disabled", SECUNDARIO)])
        style.configure("Ejemplo.TButton", background=CAMPO, foreground=AZUL_ACTIVO,
                        bordercolor=BORDE, lightcolor=CAMPO, darkcolor=CAMPO,
                        focuscolor=AZUL, padding=(8, 4), font=(TIPOGRAFIA, 10))
        style.map("Ejemplo.TButton", background=[("active", "#dce8ff")],
                  foreground=[("disabled", SECUNDARIO)])
        style.configure("Contexto.TCheckbutton", background=PANEL,
                        foreground=TEXTO, focuscolor=AZUL)
        style.map("Contexto.TCheckbutton", background=[("active", PANEL)],
                  foreground=[("disabled", SECUNDARIO)])
        style.configure("Resultados.TNotebook", background=PANEL, borderwidth=0)
        style.configure("Resultados.TNotebook.Tab", background=CAMPO,
                        foreground=SECUNDARIO, padding=(12, 8), focuscolor=AZUL,
                        bordercolor=BORDE, lightcolor=CAMPO, darkcolor=CAMPO)
        style.map("Resultados.TNotebook.Tab",
                  background=[("selected", "#e4edff"), ("active", "#eef3ff")],
                  foreground=[("selected", AZUL_ACTIVO)])
        style.configure("Campo.Vertical.TScrollbar", background="#c8d5e7",
                        troughcolor=CAMPO, bordercolor=CAMPO, arrowcolor=SECUNDARIO,
                        lightcolor=CAMPO, darkcolor=CAMPO, arrowsize=11)
        style.configure("Espera.Horizontal.TProgressbar", background=AZUL,
                        troughcolor="#dce5f4", bordercolor="#dce5f4",
                        lightcolor=AZUL, darkcolor=AZUL, thickness=5)

    def crear_cabecera(self):
        cabecera = tk.Frame(self.root, background=CABECERA, padx=22, pady=16)
        cabecera.pack(fill="x")
        marca = tk.Frame(cabecera, background=CABECERA)
        marca.pack(side="left")
        tk.Label(marca, text="Asistente de soporte", background=CABECERA,
                 foreground=PANEL, font=(TIPOGRAFIA, 23, "bold")).pack(anchor="w")
        tk.Label(marca, text="Demostración académica · tienda ficticia", background=CABECERA,
                 foreground="#c2d3eb", font=(TIPOGRAFIA, 11)).pack(anchor="w", pady=(1, 0))

        modelo = tk.Frame(cabecera, background=CABECERA)
        modelo.pack(side="right")
        tk.Label(modelo, text="Qwen3-4B-Instruct-2507", background=CABECERA,
                 foreground=PANEL, font=(TIPOGRAFIA, 11, "bold")).pack(anchor="e")
        tk.Label(modelo, text="Ejecución local con Ollama", background=CABECERA,
                 foreground="#c2d3eb", font=(TIPOGRAFIA, 10)).pack(anchor="e")

    @staticmethod
    def crear_panel(area, columna):
        borde = tk.Frame(area, background=BORDE, padx=1, pady=1)
        borde.grid(row=0, column=columna, sticky="nsew", padx=(0, 8) if columna == 0 else (8, 0))
        panel = ttk.Frame(borde, style="Panel.TFrame", padding=16)
        panel.pack(fill="both", expand=True)
        return panel

    def crear_consulta(self, panel):
        ttk.Label(panel, text="Tu consulta", style="Titulo.TLabel").pack(anchor="w")
        self.question = self.crear_campo(panel, altura=6, margen=(10, 12))
        ttk.Label(panel, text="Consultas de ejemplo", style="Ayuda.TLabel").pack(anchor="w")
        opciones = ttk.Frame(panel, style="Panel.TFrame")
        opciones.pack(fill="x", pady=(5, 14))
        self.ejemplos = []
        for etiqueta, consulta in CONSULTAS:
            boton = ttk.Button(opciones, text=etiqueta, style="Ejemplo.TButton",
                               command=lambda texto=consulta: self.poner_consulta(texto))
            boton.pack(side="left", padx=(0, 6))
            self.ejemplos.append(boton)

        self.use_bitext = tk.BooleanVar(value=True)
        self.context = ttk.Checkbutton(panel, text="Usar ejemplos de Bitext",
                                       variable=self.use_bitext, style="Contexto.TCheckbutton")
        self.context.pack(anchor="w")
        self.submit = ttk.Button(panel, text="Generar respuesta", style="Accion.TButton",
                                 command=self.enviar)
        self.submit.pack(anchor="s", side="bottom", fill="x")

    def crear_resultados(self, panel):
        ttk.Label(panel, text="Resultado", style="Titulo.TLabel").pack(anchor="w")
        self.tabs = ttk.Notebook(panel, style="Resultados.TNotebook")
        self.tabs.pack(fill="both", expand=True, pady=(10, 0))
        self.tabs.enable_traversal()
        self.answer = self.agregar_pestana("Respuesta de Qwen")
        self.trace = self.agregar_pestana("Consulta y ejemplos")
        self.trace.tag_configure("titulo", foreground=AZUL_ACTIVO,
                                 font=(TIPOGRAFIA, 11, "bold"))
        self.mostrar(self.answer, "Aquí aparecerá la respuesta de Qwen.", "ayuda")
        self.mostrar(self.trace, "Aquí podrás ver la consulta enviada y los ejemplos usados.", "ayuda")

    def crear_estado(self):
        barra = ttk.Frame(self.root, style="Fondo.TFrame", padding=(21, 0, 21, 11))
        barra.pack(fill="x")
        barra.columnconfigure(0, weight=1)
        self.status = tk.StringVar(value="Listo para generar")
        self.estado = ttk.Label(barra, textvariable=self.status, style="Estado.TLabel")
        self.estado.grid(row=0, column=0, sticky="w")
        self.progreso = ttk.Progressbar(barra, mode="indeterminate", length=124,
                                       style="Espera.Horizontal.TProgressbar")
        self.progreso.grid(row=0, column=1, sticky="e")
        self.progreso.grid_remove()

    @staticmethod
    def crear_campo(parent, *, altura=1, margen=(0, 0), expandir=False):
        contenedor = tk.Frame(parent, background=BORDE, padx=1, pady=1)
        contenedor.pack(fill="both" if expandir else "x", expand=expandir, pady=margen)
        texto = tk.Text(
            contenedor, height=altura, width=1, wrap="word", background=CAMPO,
            foreground=TEXTO, font=(TIPOGRAFIA, 12), padx=11, pady=9,
            selectbackground="#bacfff", selectforeground=TEXTO,
            insertbackground=TEXTO, relief="flat", borderwidth=0,
            highlightthickness=1, highlightbackground=CAMPO, highlightcolor=AZUL,
            spacing1=1, spacing3=2,
        )
        scroll = ttk.Scrollbar(contenedor, orient="vertical", command=texto.yview,
                               style="Campo.Vertical.TScrollbar")

        def actualizar_scroll(inicio, fin):
            scroll.set(inicio, fin)
            if float(inicio) == 0 and float(fin) == 1:
                scroll.pack_forget()
            elif not scroll.winfo_manager():
                scroll.pack(side="right", fill="y", before=texto)

        texto.configure(yscrollcommand=actualizar_scroll)
        texto.pack(side="left", fill="both", expand=True)
        texto.tag_configure("ayuda", foreground=SECUNDARIO)
        texto.tag_configure("error", foreground="#9d293c")
        return texto

    def agregar_pestana(self, titulo):
        panel = ttk.Frame(self.tabs, style="Panel.TFrame")
        self.tabs.add(panel, text=titulo)
        return self.crear_campo(panel, margen=(8, 0), expandir=True)

    def poner_consulta(self, consulta):
        self.question.delete("1.0", "end")
        self.question.insert("1.0", consulta)
        self.question.focus_set()

    @staticmethod
    def mostrar(output, texto, etiqueta=""):
        output.configure(state="normal")
        output.delete("1.0", "end")
        output.insert("1.0", texto, etiqueta)
        output.see("1.0")
        output.configure(state="disabled")

    def cambiar_estado(self, generando):
        estado = "disabled" if generando else "!disabled"
        for control in (self.submit, self.context, *self.ejemplos):
            control.state([estado])
        self.question.configure(state="disabled" if generando else "normal")
        if generando:
            self.progreso.grid()
            self.progreso.start(12)
        else:
            self.progreso.stop()
            self.progreso.grid_remove()

    def enviar(self):
        question = self.question.get("1.0", "end-1c").strip()
        use_bitext = self.use_bitext.get()
        self.cambiar_estado(generando=True)
        self.tabs.select(0)
        self.mostrar(self.answer, "Qwen está redactando la respuesta…", "ayuda")
        self.mostrar(self.trace, "La consulta está en curso.", "ayuda")
        self.estado.configure(style="Estado.TLabel")
        self.status.set("Generando con Qwen. Puede tardar cerca de un minuto.")

        def worker():
            try:
                result = responder(question, use_bitext)
            except Exception as error:
                self.resultados.put(error)
            else:
                self.resultados.put(result)

        Thread(target=worker, daemon=True).start()
        self.root.after(100, self.recibir, question, use_bitext)

    def recibir(self, question, use_bitext):
        try:
            result = self.resultados.get_nowait()
        except Empty:
            self.root.after(100, self.recibir, question, use_bitext)
            return

        self.cambiar_estado(generando=False)
        if isinstance(result, Exception):
            message = str(result) if isinstance(result, AsistenteError) else (
                f"Error al generar la respuesta ({type(result).__name__}). {result}"
            )
            self.estado.configure(style="Error.TLabel")
            self.status.set("Generación interrumpida")
            self.mostrar(self.answer, message, "error")
            self.mostrar(self.trace, "No se generó una respuesta para esta consulta.", "ayuda")
            return

        if result.ejemplos:
            modo = f"Con Bitext · {len(result.ejemplos)} ejemplos"
        elif use_bitext:
            modo = "Bitext activo · sin coincidencias"
        else:
            modo = "Sin Bitext"
        self.status.set(f"{modo} · {result.segundos:.1f} s")
        self.mostrar(self.answer, result.respuesta)
        self.mostrar_traza(question, result, use_bitext)

    def mostrar_traza(self, question, result, use_bitext):
        secciones = [("Consulta", question)]
        if result.ejemplos:
            secciones.append(("Intención de Bitext", result.intencion))
            for example in result.ejemplos:
                secciones.append((example["id"], f"{example['instruction']}\n\n{example['response']}"))
        elif use_bitext:
            secciones.append(("Bitext", "No se seleccionaron ejemplos para esta consulta."))
        else:
            secciones.append(("Bitext", "Ejemplos de Bitext desactivados."))
        secciones.append(("Modelo", result.modelo or MODEL))

        self.trace.configure(state="normal")
        self.trace.delete("1.0", "end")
        for titulo, contenido in secciones:
            self.trace.insert("end", f"{titulo}\n", "titulo")
            self.trace.insert("end", f"{contenido}\n\n")
        self.trace.see("1.0")
        self.trace.configure(state="disabled")


if __name__ == "__main__":
    root = tk.Tk()
    Ventana(root)
    root.mainloop()
