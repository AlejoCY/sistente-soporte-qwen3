"""Interfaz de escritorio para la demostración del asistente."""

from queue import Empty, Queue
from threading import Thread
import tkinter as tk
from tkinter import ttk
from tkinter.scrolledtext import ScrolledText

from asistente import AsistenteError, MODEL, responder


class Ventana:
    def __init__(self, root):
        self.root = root
        root.title("Asistente de soporte")
        root.geometry("820x650")
        root.minsize(560, 500)
        panel = ttk.Frame(root, padding=20)
        panel.pack(fill="both", expand=True)
        ttk.Label(panel, text="Asistente de soporte", font=("Segoe UI", 19, "bold")).pack(anchor="w")
        ttk.Label(panel, text="Demo académica · tienda ficticia").pack(anchor="w", pady=(2, 15))

        ttk.Label(panel, text="Tu consulta").pack(anchor="w")
        self.question = ScrolledText(panel, height=4, wrap="word", font=("Segoe UI", 11))
        self.question.pack(fill="x", pady=(5, 8))
        self.question.insert("1.0", "Mi pedido todavía no llega, ¿cómo puedo consultar su estado?")
        actions = ttk.Frame(panel)
        actions.pack(fill="x", pady=(0, 12))
        self.use_bitext = tk.BooleanVar(value=True)
        self.context = ttk.Checkbutton(actions, text="Usar ejemplos de Bitext", variable=self.use_bitext)
        self.context.pack(side="left")
        self.submit = ttk.Button(actions, text="Generar respuesta", command=self.enviar)
        self.submit.pack(side="right")

        self.tabs = ttk.Notebook(panel)
        self.tabs.pack(fill="both", expand=True)
        self.answer = self.agregar_pestana(self.tabs, "Respuesta de Qwen")
        self.trace = self.agregar_pestana(self.tabs, "Consulta y ejemplos")
        self.status = tk.StringVar(value=f"Modelo local {MODEL}")
        ttk.Label(panel, textvariable=self.status).pack(anchor="w", pady=(8, 0))
        self.resultados = Queue()

    @staticmethod
    def agregar_pestana(tabs, text):
        panel = ttk.Frame(tabs, padding=6)
        tabs.add(panel, text=text)
        output = ScrolledText(panel, wrap="word", state="disabled", font=("Segoe UI", 11))
        output.pack(fill="both", expand=True)
        return output

    @staticmethod
    def mostrar(output, text):
        output.configure(state="normal")
        output.delete("1.0", "end")
        output.insert("1.0", text)
        output.configure(state="disabled")

    def enviar(self):
        question = self.question.get("1.0", "end-1c").strip()
        use_bitext = self.use_bitext.get()
        self.submit.state(["disabled"])
        self.context.state(["disabled"])
        self.mostrar(self.answer, "")
        self.mostrar(self.trace, "")
        self.tabs.select(0)
        self.status.set("Generando con Qwen. La primera respuesta puede tardar…")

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

        self.submit.state(["!disabled"])
        self.context.state(["!disabled"])
        if isinstance(result, Exception):
            message = str(result) if isinstance(result, AsistenteError) else (
                f"Error al generar la respuesta ({type(result).__name__}). {result}"
            )
            self.status.set("Generación interrumpida")
            self.mostrar(self.answer, message)
            return

        self.status.set(f"{result.modelo} · {result.segundos:.1f} s")
        self.mostrar(self.answer, result.respuesta)
        trace = [f"Consulta\n{question}"]
        if result.ejemplos:
            trace.append(f"Intención de Bitext\n{result.intencion}")
            for example in result.ejemplos:
                trace.append(f"{example['id']}\n{example['instruction']}\n\n{example['response']}")
        elif use_bitext:
            trace.append("No se seleccionaron ejemplos para esta consulta.")
        else:
            trace.append("Ejemplos de Bitext desactivados.")
        self.mostrar(self.trace, "\n\n".join(trace))


if __name__ == "__main__":
    root = tk.Tk()
    Ventana(root)
    root.mainloop()
