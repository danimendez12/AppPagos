import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
from tkinter import filedialog
import pandas as pd
import os
from datetime import datetime
from Models import DatosOficio, DatosEstudiante, TablaEstudiantes
from Utils import preparar_tabla, validaciones, normalizar_cuenta_bancaria
from PIL import Image, ImageTk
from Models import Bancos, TipoPersona
from pathlib import Path

def get_desktop_path():
    desktop = Path.home() / "Desktop"
    if desktop.exists():
        return desktop

    escritorio = Path.home() / "Escritorio"
    if escritorio.exists():
        return escritorio

    return Path.home()


desktop_path = get_desktop_path()





class GeneradorApp:

    def __init__(self, root):
        self.base_path = os.path.dirname(os.path.abspath(__file__))
        self.root = root
        self.root.title("Generador de Pagos")

        # --- Tamaño y centrado ---
        w, h = 1200, 780
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.root.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")
        self.root.resizable(True, True)
        self.root.minsize(900, 600)
        self.root.configure(bg="#f0f2f5")

        # Datos
        self.datosGenerales = DatosOficio()
        self.datos = TablaEstudiantes()
        self.estudiante = DatosEstudiante()

        # Modo modificar
        self.modificando = False
        self.fila_modificando = None
        self.ident_modificando = None
        self.idx_fila_modificando = None

        # --- Estilos globales ---
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview",
            background="#ffffff", foreground="#222222",
            rowheight=26, fieldbackground="#ffffff",
            font=("Segoe UI", 10))
        style.configure("Treeview.Heading",
            background="#2c3e50", foreground="white",
            font=("Segoe UI", 10, "bold"), relief="flat")
        style.map("Treeview",
            background=[("selected", "#2980b9")],
            foreground=[("selected", "white")])

        LABEL_FONT  = ("Segoe UI", 10)
        TITLE_FONT  = ("Segoe UI", 11, "bold")
        ENTRY_W     = 28
        PAD         = {"padx": 6, "pady": 4}

        def mk_btn(parent, text, cmd, color, **kw):
            return tk.Button(parent, text=text, command=cmd,
                             bg=color, fg="white", relief="flat",
                             activebackground=color, activeforeground="white",
                             cursor="hand2", font=("Segoe UI", 10), **kw)

        # ======================================================
        # LAYOUT RAÍZ: header + contenido (paneles + tabla)
        # ======================================================
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=0)   # paneles: tamaño fijo, no crece
        self.root.rowconfigure(2, weight=1)   # tabla: ocupa el espacio restante

        # --- Header con logo ---
        frame_header = tk.Frame(self.root, bg="#2c3e50", pady=8)
        frame_header.grid(row=0, column=0, sticky="ew")
        frame_header.columnconfigure(1, weight=1)

        ruta_imagen = os.path.join(self.base_path, "Logo Tec.png")
        img_raw = Image.open(ruta_imagen)
        # Redimensionar logo a altura fija
        logo_h = 55
        ratio = logo_h / img_raw.height
        img_raw = img_raw.resize((int(img_raw.width * ratio), logo_h), Image.LANCZOS)
        self.img = ImageTk.PhotoImage(img_raw)
        tk.Label(frame_header, image=self.img, bg="#2c3e50").grid(row=0, column=0, padx=16)
        tk.Label(frame_header, text="Generador de Pagos — TEC",
                 font=("Segoe UI", 14, "bold"), bg="#2c3e50", fg="white").grid(row=0, column=1, sticky="w")

        # --- Contenedor de paneles ---
        frame_paneles = tk.Frame(self.root, bg="#f0f2f5")
        frame_paneles.grid(row=1, column=0, sticky="ew", padx=20, pady=(14, 0))
        frame_paneles.columnconfigure(0, weight=1)   # oficio: angosto
        frame_paneles.columnconfigure(1, weight=3)   # estudiante: ancho

        # ======================================================
        # PANEL IZQUIERDO — Datos de Oficio + Acciones globales
        # ======================================================
        frame_oficio = tk.LabelFrame(frame_paneles, text="  Datos del Oficio  ",
                                     font=TITLE_FONT, bg="#ffffff",
                                     relief="groove", bd=1, padx=16, pady=12)
        frame_oficio.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        def lbl(parent, text, row, col=0):
            tk.Label(parent, text=text, font=LABEL_FONT,
                     bg="#ffffff", anchor="w").grid(row=row, column=col, sticky="w", **PAD)

        def entry(parent, row):
            e = tk.Entry(parent, width=ENTRY_W, font=LABEL_FONT, relief="solid", bd=1)
            e.grid(row=row, column=1, sticky="ew", **PAD)
            return e

        lbl(frame_oficio, "Centro Funcional:", 0)
        self.entry_CentroFuncional = entry(frame_oficio, 0)

        lbl(frame_oficio, "Objeto de Gasto:", 1)
        self.entry_ObjetoGasto = entry(frame_oficio, 1)

        lbl(frame_oficio, "Número de Oficio:", 2)
        self.entry_NumeroOficio = entry(frame_oficio, 2)

        # Separador visual
        ttk.Separator(frame_oficio, orient="horizontal").grid(
            row=3, column=0, columnspan=2, sticky="ew", pady=10)

        # Subgrupo: acciones sobre archivo
        tk.Label(frame_oficio, text="Archivo Excel", font=TITLE_FONT,
                 bg="#ffffff").grid(row=4, column=0, columnspan=2, sticky="w", **PAD)

        self.btn_seleccionar = mk_btn(frame_oficio, "📂  Cargar y validar archivo",
                                      self.seleccionar_archivo, "#546e7a", width=26)
        self.btn_seleccionar.grid(row=5, column=0, columnspan=2, sticky="ew", **PAD)

        self.label_archivo = tk.Label(frame_oficio, text="Ningún archivo seleccionado",
                                      font=("Segoe UI", 9, "italic"),
                                      bg="#ffffff", fg="#777777", wraplength=260, anchor="w")
        self.label_archivo.grid(row=6, column=0, columnspan=2, sticky="w", padx=6)

        ttk.Separator(frame_oficio, orient="horizontal").grid(
            row=7, column=0, columnspan=2, sticky="ew", pady=10)

        # Subgrupo: acciones sobre tabla
        tk.Label(frame_oficio, text="Acciones", font=TITLE_FONT,
                 bg="#ffffff").grid(row=8, column=0, columnspan=2, sticky="w", **PAD)

        self.btn_generar = mk_btn(frame_oficio, "💾  Generar archivo Excel",
                                   self.generar_archivo, "#1565c0", width=26)
        self.btn_generar.grid(row=9, column=0, columnspan=2, sticky="ew", **PAD)

        self.btn_limpiar = mk_btn(frame_oficio, "🗑  Limpiar tabla",
                                   self.limpiar_tabla, "#b71c1c", width=26)
        self.btn_limpiar.grid(row=10, column=0, columnspan=2, sticky="ew", **PAD)

        # ======================================================
        # PANEL DERECHO — Formulario Estudiante
        # ======================================================
        frame_estudiante = tk.LabelFrame(frame_paneles, text="  Datos del Estudiante  ",
                                         font=TITLE_FONT, bg="#ffffff",
                                         relief="groove", bd=1, padx=16, pady=12)
        frame_estudiante.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        frame_estudiante.columnconfigure(1, weight=1)  # entries se expanden
        frame_estudiante.columnconfigure(2, minsize=130)  # columna botones fija

        def lbl_e(text, row):
            tk.Label(frame_estudiante, text=text, font=LABEL_FONT,
                     bg="#ffffff", anchor="w").grid(row=row, column=0, sticky="w", **PAD)

        def entry_e(row):
            e = tk.Entry(frame_estudiante, width=ENTRY_W, font=LABEL_FONT, relief="solid", bd=1)
            e.grid(row=row, column=1, sticky="ew", **PAD)
            return e

        def combo_e(values, row):
            c = ttk.Combobox(frame_estudiante, values=values, state="readonly", width=ENTRY_W - 2)
            c.grid(row=row, column=1, sticky="ew", **PAD)
            return c

        lbl_e("Apellido 1:", 0);        self.entry_Apellido1    = entry_e(0)
        lbl_e("Apellido 2:", 1);        self.entry_Apellido2    = entry_e(1)
        lbl_e("Nombre:", 2);            self.entry_Nombre       = entry_e(2)
        lbl_e("Tipo de Persona:", 3);   self.combo_TipoPersona  = combo_e([t.value for t in TipoPersona], 3)
        lbl_e("Identificación:", 4);    self.entry_Identificacion = entry_e(4)
        lbl_e("Carné:", 5);             self.entry_Carne        = entry_e(5)
        lbl_e("Correo:", 6);            self.entry_Correo       = entry_e(6)
        lbl_e("Celular:", 7);           self.entry_Celular      = entry_e(7)
        lbl_e("Banco:", 8);             self.combo_Banco        = combo_e([b.value for b in Bancos], 8)
        lbl_e("Cuenta:", 9);            self.entry_Cuenta       = entry_e(9)
        lbl_e("Monto:", 10);            self.entry_Monto        = entry_e(10)

        # Separador vertical entre campos y botones
        ttk.Separator(frame_estudiante, orient="vertical").grid(
            row=0, column=2, rowspan=11, sticky="ns", padx=(12, 8))

        # Botones apilados verticalmente en columna 3
        frame_btns = tk.Frame(frame_estudiante, bg="#ffffff")
        frame_btns.grid(row=0, column=3, rowspan=11, sticky="ns", padx=(0, 4))

        self.btn_agregar = mk_btn(frame_btns, "✚  Agregar",
                                   self.agregar_estudiante, "#2e7d32", width=16)
        self.btn_agregar.pack(fill="x", pady=(0, 6))

        self.btn_modificar = mk_btn(frame_btns, "✎  Modificar",
                                     self.modificar_seleccion, "#e65100", width=16)
        self.btn_modificar.pack(fill="x", pady=(0, 6))

        self.btn_eliminar = mk_btn(frame_btns, "✖  Eliminar",
                                    self.eliminar_seleccion, "#c62828", width=16)
        self.btn_eliminar.pack(fill="x")

        # ======================================================
        # TABLA
        # ======================================================
        frame_tabla = tk.LabelFrame(self.root, text="  Registros  ",
                                    font=TITLE_FONT, bg="#ffffff",
                                    relief="groove", bd=1, padx=10, pady=8)
        frame_tabla.grid(row=2, column=0, sticky="nsew", padx=20, pady=12)
        frame_tabla.rowconfigure(0, weight=1)
        frame_tabla.columnconfigure(0, weight=1)

        self.columnas_base = list(self.datos.Datos.columns)
        self.columnas_vista = self.columnas_base + ["Observación"]

        self.tabla = ttk.Treeview(frame_tabla, columns=self.columnas_vista,
                                   show="headings", selectmode="browse")

        for col in self.columnas_vista:
            self.tabla.heading(col, text=col)
            w_col = 220 if col == "Observación" else 110
            anc   = "w"  if col in ("Correo", "Cuenta", "Observación") else "center"
            self.tabla.column(col, width=w_col, anchor=anc, minwidth=80)

        self.tabla.tag_configure("invalid", background="#fff3cd", foreground="#7d4e00")
        self.tabla.tag_configure("valid",   background="#ffffff")
        self.tabla.tag_configure("odd",     background="#f4f6f9")

        scroll_y = ttk.Scrollbar(frame_tabla, orient="vertical",   command=self.tabla.yview)
        scroll_x = ttk.Scrollbar(frame_tabla, orient="horizontal",  command=self.tabla.xview)
        self.tabla.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

        self.tabla.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")

    # =========================
    # HELPERS
    # =========================
    def seleccionar_archivo(self):
        archivo = filedialog.askopenfilename(
            filetypes=[("Archivos Excel", "*.xlsx *.xls")]
        )

        if archivo:
            self.archivo_path = archivo
            self.label_archivo.config(text=os.path.basename(archivo))
            self.cargar_archivo(self.archivo_path)

    def cargar_archivo(self, path):
        try:
            df = pd.read_excel(path)
            self.datos = preparar_tabla(df, self.datos)


            self.actualizar_tabla()

            messagebox.showinfo("Éxito", "Archivo cargado correctamente.")

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar el archivo:\n{str(e)}")


    def _crear_campo(self, frame, texto, row):
        tk.Label(frame, text=texto).grid(row=row, column=0, sticky="w")
        entry = tk.Entry(frame, width=30)
        entry.grid(row=row, column=1, pady=5)
        return entry

    def obtener_datos_estudiante(self):
        banco = self.combo_Banco.get()
        cuenta_raw = self.entry_Cuenta.get().strip()
        cuenta_normalizada = normalizar_cuenta_bancaria(
            banco,
            cuenta_raw
        )
            
        return {
            "Apellido1": self.entry_Apellido1.get().strip(),
            "Apellido2": self.entry_Apellido2.get().strip(),
            "Nombre": self.entry_Nombre.get().strip(),
            "TipoPersona": self.combo_TipoPersona.get(),
            "Identificacion": self.entry_Identificacion.get().strip(),
            "Carne": self.entry_Carne.get().strip(),
            "Correo": self.entry_Correo.get().strip(),
            "Celular": self.entry_Celular.get().strip(),
            "Banco": self.combo_Banco.get(),
            "Cuenta": cuenta_normalizada,
            "Monto": self.entry_Monto.get().strip(),
            "CentroFuncional": self.entry_CentroFuncional.get().strip(),
            "ObjetoDeGasto": self.entry_ObjetoGasto.get().strip(),
            "NumeroDeOficio": self.entry_NumeroOficio.get().strip()
        }
    def eliminar_seleccion(self):
        seleccion = self.tabla.selection()

        if not seleccion:
            messagebox.showwarning("Atención", "Seleccione una fila.")
            return

        # Índice en el Treeview
        item = seleccion[0]
        index = self.tabla.index(item)

        # Eliminar del Treeview
        self.tabla.delete(item)

        # Eliminar del DataFrame
        self.datos.Datos = self.datos.Datos.drop(index).reset_index(drop=True)

        messagebox.showinfo("Éxito", "Fila eliminada.")

    def limpiar_tabla(self):
        confirm = messagebox.askyesno(
            "Confirmar",
            "¿Seguro que desea eliminar todos los registros?"
        )

        if not confirm:
            return

        # Limpiar Treeview
        for item in self.tabla.get_children():
            self.tabla.delete(item)

        # Limpiar DataFrame
        self.datos.Datos = self.datos.Datos.iloc[0:0]

        messagebox.showinfo("Éxito", "Tabla limpiada.")


    def modificar_seleccion(self):
        seleccion = self.tabla.selection()

        if not seleccion:
            messagebox.showwarning("Atención", "Seleccione una fila.")
            return

        item = seleccion[0]
        values = self.tabla.item(item)["values"]

        # Guardar el índice de la fila en el Treeview (posición visual = posición en DataFrame)
        self.idx_fila_modificando = self.tabla.index(item)

        # Buscar fila real en DataFrame por índice numérico
        row = self.datos.Datos.iloc[self.idx_fila_modificando]

        # Guardar ident solo para referencia
        self.ident_modificando = str(row["Identificacion"])

        # Llenar formulario
        self.entry_Apellido1.delete(0, tk.END)
        self.entry_Apellido1.insert(0, row["Apellido1"])

        self.entry_Apellido2.delete(0, tk.END)
        self.entry_Apellido2.insert(0, row["Apellido2"])

        self.entry_Nombre.delete(0, tk.END)
        self.entry_Nombre.insert(0, row["Nombre"])

        self.combo_TipoPersona.set(row["TipoPersona"])

        self.entry_Identificacion.delete(0, tk.END)
        self.entry_Identificacion.insert(0, row["Identificacion"])

        self.entry_Carne.delete(0, tk.END)
        self.entry_Carne.insert(0, row["Carne"])

        self.entry_Correo.delete(0, tk.END)
        self.entry_Correo.insert(0, row["Correo"])

        self.entry_Celular.delete(0, tk.END)
        self.entry_Celular.insert(0, row["Celular"])

        self.combo_Banco.set(row["Banco"])

        self.entry_Cuenta.delete(0, tk.END)
        self.entry_Cuenta.insert(0, row["Cuenta"])

        self.entry_Monto.delete(0, tk.END)
        self.entry_Monto.insert(0, row["Monto"])

        # Oficio
        self.entry_CentroFuncional.delete(0, tk.END)
        self.entry_CentroFuncional.insert(0, row["CentroFuncional"])

        self.entry_ObjetoGasto.delete(0, tk.END)
        self.entry_ObjetoGasto.insert(0, row["ObjetoDeGasto"])

        self.entry_NumeroOficio.delete(0, tk.END)
        self.entry_NumeroOficio.insert(0, row["NumeroDeOficio"])

        self.modificando = True
        self.btn_agregar.config(text="Guardar cambios")


    def limpiar_formulario(self):
        for entry in [
            self.entry_Apellido1,
            self.entry_Apellido2,
            self.entry_Nombre,
            self.entry_Identificacion,
            self.entry_Carne,
            self.entry_Correo,
            self.entry_Celular,
            self.entry_Cuenta,
            self.entry_Monto
        ]:
            entry.delete(0, tk.END)

        self.combo_TipoPersona.set("")
        self.combo_Banco.set("")

        self.modificando = False
        self.fila_modificando = None
        self.ident_modificando = None
        self.idx_fila_modificando = None
        self.btn_agregar.config(text="Agregar estudiante")
    
    def actualizar_tabla(self):
        self.tabla.delete(*self.tabla.get_children())
        def clean(v):
            if pd.isna(v):
                return ""
            return str(v).strip()

        df = self.datos.Datos

        ident_dup = df["Identificacion"].duplicated(keep=False)
        carne_dup = df["Carne"].duplicated(keep=False)

        for i, (_, row) in enumerate(df.iterrows()):

            data = {col: clean(row[col]) for col in self.columnas_base}

            errores = []

            try:
                banco = data["Banco"]
                cuenta = data["Cuenta"]
                data["Cuenta"] = normalizar_cuenta_bancaria(banco, cuenta)
                validaciones(data)
            except ValueError as e:
                errores.append(str(e))

            

            observacion = "Válido" if not errores else " | ".join(errores)
            tag = ('invalid',) if errores else ()

            values = [data[col] for col in self.columnas_base] + [observacion]

            self.tabla.insert("", "end", values=values, tags=tag)


    # =========================
    # ACCIONES
    # =========================
    def agregar_estudiante(self):
        try:
            data = self.obtener_datos_estudiante()

            banco = data["Banco"]
            cuenta = data["Cuenta"]
            data["Cuenta"] = normalizar_cuenta_bancaria(banco, cuenta)

            validaciones(data)

            if self.modificando:

                df_idx = self.datos.Datos.index[self.idx_fila_modificando]

                # Validar duplicados excluyendo la fila actual por índice
                df = self.datos.Datos
                otras = df.index != df_idx

                is_ident_dup = (df.loc[otras, "Identificacion"].astype(str) == str(data["Identificacion"])).any()
                is_carne_dup = (df.loc[otras, "Carne"].astype(str) == str(data["Carne"])).any()

                if is_ident_dup or is_carne_dup:
                    messagebox.showerror("Error", "Identificación o Carné duplicado.")
                    return

                for key in data:
                    self.datos.Datos.at[df_idx, key] = data[key]

                self.ident_modificando = str(data["Identificacion"])

                self.actualizar_tabla()

                messagebox.showinfo("Éxito", "Estudiante modificado correctamente.")
                self.limpiar_formulario()

            else:
                estudiante = DatosEstudiante()

                for key in data:
                    setattr(estudiante, key, data[key])

                

                self.datos.agregar(estudiante)

                self.actualizar_tabla()

                messagebox.showinfo("Éxito", "Estudiante agregado correctamente.")
                self.limpiar_formulario()

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def generar_archivo(self):

        # No permitir exportar con errores
        for item in self.tabla.get_children():
            if "invalid" in self.tabla.item(item, "tags"):
                messagebox.showerror(
                    "Error",
                    "No se puede generar el archivo porque existen registros inválidos."
                )
                return

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        self.datos.ordenar_tabla()

        default_name = f"Reporte_Pagos_Estudiantes_{timestamp}.xlsx"

        save_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Archivos Excel", "*.xlsx")],
            initialdir=desktop_path,
            initialfile=default_name,
            title="Guardar archivo de pagos"
        )

        if not save_path:
            return

        try:
            df_export = self.datos.Datos.copy()

            df_export["Cuenta"] = df_export.apply(
                lambda row: normalizar_cuenta_bancaria(
                    str(row["Banco"]).strip(),
                    str(row["Cuenta"]).strip()
                ),
                axis=1
            )

            df_export.to_excel(save_path, index=False)

            messagebox.showinfo(
                "Éxito",
                f"Archivo generado:\n{save_path}"
            )

        except Exception as e:
            messagebox.showerror("Error", str(e))
    
if __name__ == "__main__":
    root = tk.Tk()
    app = GeneradorApp(root)
    root.mainloop()