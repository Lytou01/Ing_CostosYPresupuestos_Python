import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
import csv

from ..modelos.modelos import Caso, Producto, PartidaCIF
from ..calculos.calculos import calcular_todo
from ..datos.caso_joaa import crear_caso_joaa
from ..persistencia.persistencia import guardar_caso, cargar_caso


ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

# Paleta naranja profesional
CLR_FONDO = "#FFF7F0"
CLR_FONDO_CARD = "#FFFFFF"
CLR_TITULO = "#BF360C"
CLR_ACCENT = "#E65100"
CLR_ACCENT_HOVER = "#BF360C"
CLR_TABLA_HDR = "#D84315"
CLR_TABLA_EVEN = "#FBE9E7"
CLR_TABLA_ODD = "#FFFFFF"
CLR_BORDE = "#E0C8B0"
CLR_GREEN = "#2E7D32"
CLR_RED = "#C62828"
CLR_HELP = "#8D6E63"
CLR_HELP_BG = "#FFF3E0"
CLR_SUB = "#A1887F"
CLR_GREY = "#6B7280"
CLR_GREY_HOVER = "#4B5563"
CLR_STEP_OFF = "#C2A99A"
CLR_SECONDARY = "#5D4037"
CLR_SEC_HOVER = "#4E342E"

F_TITULO = ("Segoe UI", 27, "bold")
F_SUBTITULO = ("Segoe UI", 17)
F_ENCABEZADO = ("Segoe UI", 17, "bold")
F_NORMAL = ("Segoe UI", 15)
F_TABLA = ("Segoe UI", 14)
F_TABLA_B = ("Segoe UI", 14, "bold")
F_PEQ = ("Segoe UI", 13)
F_CARD_TITLE = ("Segoe UI", 18, "bold")
F_BIG_TITLE = ("Segoe UI", 32, "bold")


def f_soles(valor: float) -> str:
    return f"S/. {valor:,.2f}"


def f_num(valor: float) -> str:
    if valor == int(valor):
        return f"{int(valor):,}"
    return f"{valor:,.2f}"


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Sistema de Costeo ABC")
        self.geometry("1300x880")
        self.minsize(1100, 750)
        self.configure(fg_color=CLR_FONDO)
        self.caso: Caso = Caso()
        self.paso_actual = 0
        self.es_ejemplo = False
        self.pasos = ["Inicio", "Productos", "CIF Tradicional", "Actividades", "Consumos", "Resultados"]
        self.frame_contenido = ctk.CTkFrame(self, fg_color=CLR_FONDO)
        self.frame_contenido.pack(fill="both", expand=True, padx=15, pady=15)
        self._tabla_labels = {}
        self._tabla_head_labels = {}
        self.mostrar_paso(0)

    # ------------------------------------------------------------------
    # validacion de entrada
    # ------------------------------------------------------------------
    @staticmethod
    def _filtro_decimal(action, new_value, change_char):
        if action != "1":
            return True
        if new_value == "":
            return True
        if change_char == "":
            return True
        allowed = set("0123456789.")
        if change_char not in allowed:
            return False
        if new_value.count(".") > 1:
            return False
        for c in new_value:
            if c not in allowed:
                return False
        return True

    @staticmethod
    def _filtro_entero(action, new_value, change_char):
        if action != "1":
            return True
        if new_value == "":
            return True
        return new_value.isdigit()

    def _crear_entry_decimal(self, parent, **kwargs):
        e = ctk.CTkEntry(parent, **kwargs)
        vcmd = (self.register(self._filtro_decimal), "%d", "%P", "%S")
        e._entry.configure(validate="key", validatecommand=vcmd)
        return e

    def _crear_entry_entero(self, parent, **kwargs):
        e = ctk.CTkEntry(parent, **kwargs)
        vcmd = (self.register(self._filtro_entero), "%d", "%P", "%S")
        e._entry.configure(validate="key", validatecommand=vcmd)
        return e

    def _crear_entry_texto(self, parent, **kwargs):
        return ctk.CTkEntry(parent, **kwargs)

    # ------------------------------------------------------------------
    # Navegacion
    # ------------------------------------------------------------------
    def mostrar_paso(self, indice: int):
        for w in self.frame_contenido.winfo_children():
            w.destroy()
        self.paso_actual = indice
        {0: self._mostrar_inicio, 1: self._mostrar_productos, 2: self._mostrar_tradicional,
         3: self._mostrar_actividades, 4: self._mostrar_consumos, 5: self._mostrar_resultados}[indice]()

    def _cabecera_paso(self, titulo: str, descripcion: str):
        frame = ctk.CTkFrame(self.frame_contenido, fg_color="transparent")
        frame.pack(fill="x", padx=5, pady=(5, 8))
        ctk.CTkLabel(frame, text=titulo, font=F_TITULO, text_color=CLR_TITULO).pack(anchor="w")
        ctk.CTkLabel(frame, text=descripcion, font=F_SUBTITULO, text_color=CLR_SUB).pack(anchor="w", pady=(2, 0))
        steps = ctk.CTkFrame(frame, fg_color="transparent")
        steps.pack(anchor="w", pady=(8, 0))
        for i, nombre in enumerate(self.pasos):
            color = CLR_TITULO if i == self.paso_actual else CLR_STEP_OFF
            peso = "bold" if i == self.paso_actual else "normal"
            dot = "●" if i == self.paso_actual else "○"
            ctk.CTkLabel(steps, text=f"  {dot}  {nombre}  ",
                        font=("Segoe UI", 12, peso), text_color=color).pack(side="left", padx=1)

    def _botones_navegacion(self, frame_padre, texto_siguiente="Siguiente >",
                            comando_siguiente=None, mostrar_anterior=True, mostrar_siguiente=True):
        nav = ctk.CTkFrame(frame_padre, fg_color="transparent")
        nav.pack(fill="x", padx=10, pady=(10, 5), side="bottom")
        ctk.CTkButton(nav, text="  Inicio", font=F_NORMAL, width=110,
                     fg_color=CLR_SECONDARY, hover_color=CLR_SEC_HOVER,
                     command=lambda: self.mostrar_paso(0)).pack(side="left", padx=4)
        if mostrar_anterior:
            ctk.CTkButton(nav, text="< Anterior", font=F_NORMAL, width=130,
                         fg_color=CLR_GREY, hover_color=CLR_GREY_HOVER,
                         command=lambda: self.mostrar_paso(self.paso_actual - 1)).pack(side="left", padx=4)
        if mostrar_siguiente:
            cmd = comando_siguiente or (lambda: self.mostrar_paso(self.paso_actual + 1))
            ctk.CTkButton(nav, text=texto_siguiente, font=F_NORMAL, width=170,
                         fg_color=CLR_ACCENT, hover_color=CLR_ACCENT_HOVER,
                         command=cmd).pack(side="right", padx=4)

    # =====================================================================
    # INICIO
    # =====================================================================
    def _mostrar_inicio(self):
        self.es_ejemplo = False
        outer = ctk.CTkFrame(self.frame_contenido, fg_color="transparent")
        outer.pack(fill="both", expand=True)

        # Header institucional
        hdr_frame = ctk.CTkFrame(outer, fg_color=CLR_TITULO, corner_radius=0, height=130)
        hdr_frame.pack(fill="x")
        hdr_frame.pack_propagate(False)

        ctk.CTkLabel(hdr_frame, text="UNIVERSIDAD NACIONAL FEDERICO VILLARREAL",
                    font=("Segoe UI", 19, "bold"), text_color="#FFFFFF").pack(pady=(20, 2))
        ctk.CTkLabel(hdr_frame, text="Facultad de Ingenieria Industrial y de Sistemas",
                    font=("Segoe UI", 14), text_color="#FFCCBC").pack()
        ctk.CTkLabel(hdr_frame, text="Escuela Profesional de Ingenieria de Sistemas",
                    font=("Segoe UI", 14), text_color="#FFCCBC").pack()

        main = ctk.CTkFrame(outer, fg_color="transparent")
        main.pack(fill="both", expand=True, padx=40, pady=25)

        # Left: app info
        left = ctk.CTkFrame(main, fg_color=CLR_FONDO_CARD, corner_radius=14,
                           border_width=1, border_color=CLR_BORDE)
        left.pack(side="left", fill="both", expand=True, padx=(0, 10))

        ctk.CTkLabel(left, text="Sistema de Costeo ABC",
                    font=("Segoe UI", 26, "bold"), text_color=CLR_TITULO).pack(pady=(25, 3))
        ctk.CTkLabel(left, text="Costeo Basado en Actividades",
                    font=("Segoe UI", 16), text_color=CLR_ACCENT).pack()

        desc = ("Asigne los Costos Indirectos de Fabricacion (CIF)\n"
                "identificando las actividades que consumen recursos.\n"
                "Compare el costo unitario y margen de rentabilidad\n"
                "entre el metodo tradicional y el ABC.")
        ctk.CTkLabel(left, text=desc, font=F_NORMAL,
                    text_color="#6D4C41", justify="center").pack(pady=(15, 15))

        sep = ctk.CTkFrame(left, fg_color=CLR_BORDE, height=1)
        sep.pack(fill="x", padx=40, pady=5)

        ctk.CTkLabel(left, text="Curso: Ingenieria de Costos y Presupuestos",
                    font=("Segoe UI", 14, "bold"), text_color=CLR_SECONDARY).pack(pady=(12, 2))
        ctk.CTkLabel(left, text="Docente: Ing. Jose Orlando Alvarado Alvarado",
                    font=F_NORMAL, text_color="#6D4C41").pack()

        ctk.CTkButton(left, text="Crear nuevo caso de costeo",
                     font=("Segoe UI", 17, "bold"), height=52, width=340,
                     fg_color=CLR_ACCENT, hover_color=CLR_ACCENT_HOVER,
                     corner_radius=10, command=self._nuevo_caso).pack(pady=(20, 5))

        ctk.CTkButton(left, text="Cargar caso de ejemplo (Empresa JOAA)",
                     font=F_NORMAL, height=48, width=340,
                     fg_color=CLR_SECONDARY, hover_color=CLR_SEC_HOVER,
                     corner_radius=10, command=self._cargar_joaa).pack(pady=5)

        # Right: integrantes
        right = ctk.CTkFrame(main, fg_color=CLR_FONDO_CARD, corner_radius=14,
                            border_width=1, border_color=CLR_BORDE)
        right.pack(side="right", fill="both", padx=(10, 0))

        ctk.CTkLabel(right, text="Integrantes", font=F_CARD_TITLE,
                    text_color=CLR_TITULO).pack(pady=(25, 15))

        integrantes = [
            "Donayre Aguilar, Fabrizio Julio Roberto",
            "Saavedra Crispin, Leonardo Jesus",
            "Chavez Curihuaman, Michael Jaren",
            "Corimanya Vera, Iro Louis",
            "Huamantalla Huaranca, John Samuel",
        ]
        for nombre in integrantes:
            row = ctk.CTkFrame(right, fg_color="transparent")
            row.pack(fill="x", padx=25, pady=6)
            ctk.CTkLabel(row, text=">", font=("Segoe UI", 16, "bold"),
                        text_color=CLR_ACCENT, width=25).pack(side="left")
            ctk.CTkLabel(row, text=nombre, font=F_NORMAL,
                        text_color="#4E342E").pack(side="left")

    def _cargar_joaa(self):
        self.caso = crear_caso_joaa()
        self.es_ejemplo = True
        self._siguiente_consumos_iniciales()
        calcular_todo(self.caso)
        self.mostrar_paso(5)

    def _nuevo_caso(self):
        self.caso = Caso()
        self.es_ejemplo = False
        self.mostrar_paso(1)

    # =====================================================================
    # PASO 1: PRODUCTOS
    # =====================================================================
    def _mostrar_productos(self):
        tit = "Paso 1: Productos del caso JOAA" if self.es_ejemplo else "Paso 1: Defina sus productos"
        desc = "Datos precargados. Puede modificar cualquier valor." if self.es_ejemplo else \
               "Ingrese el nombre y los datos de cada producto que desea analizar."
        self._cabecera_paso(tit, desc)

        help_b = ctk.CTkFrame(self.frame_contenido, fg_color=CLR_HELP_BG, corner_radius=8)
        help_b.pack(fill="x", padx=10, pady=(0, 5))
        ctk.CTkLabel(help_b, text=(
            "Complete los campos para cada producto. El costo de mano de obra y materiales "
            "son costos directos asignados integramente a cada producto."
        ), font=F_PEQ, text_color=CLR_HELP, wraplength=1200, justify="left").pack(padx=12, pady=8)

        scroll = ctk.CTkScrollableFrame(self.frame_contenido, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=5, pady=(0, 5))
        self._producto_frames = []

        self._btn_add_prod = ctk.CTkButton(
            scroll, text="+ Agregar producto", font=F_NORMAL,
            fg_color="#2E7D32", hover_color="#1B5E20", height=42,
            corner_radius=8, command=lambda: _agregar())
        self._btn_add_prod.pack(pady=8, anchor="w", padx=3)

        def _agregar(nombre="", mo="", mat="", uds="", precio=""):
            idx = len(self._producto_frames)
            pf = ctk.CTkFrame(scroll, fg_color=CLR_FONDO_CARD, corner_radius=10,
                             border_width=1, border_color=CLR_BORDE)
            self._producto_frames.append(pf)
            pf.pack(fill="x", pady=3, padx=3, before=self._btn_add_prod)
            enc = ctk.CTkFrame(pf, fg_color=CLR_TABLA_HDR, corner_radius=10)
            enc.pack(fill="x")
            ctk.CTkLabel(enc, text=f"  Producto {idx + 1}", font=F_ENCABEZADO,
                        text_color="#FFFFFF").pack(side="left", padx=12, pady=8)
            btn_del = ctk.CTkButton(enc, text="Eliminar", font=F_PEQ, fg_color=CLR_RED,
                                   hover_color="#8B0000", width=85, height=28,
                                   command=lambda p=pf: self._del_producto(p))
            btn_del.pack(side="right", padx=10, pady=5)
            campos = ctk.CTkFrame(pf, fg_color="transparent")
            campos.pack(fill="x", padx=12, pady=10)
            for col, (lbl, val, w, tipo) in enumerate([
                ("Nombre del producto", nombre, 240, "texto"),
                ("Costo de mano de obra directa (S/.)", mo, 210, "decimal"),
                ("Costo de materiales directos (S/.)", mat, 210, "decimal"),
                ("Unidades producidas", uds, 160, "entero"),
                ("Precio de venta unitario (S/.)", precio, 195, "decimal"),
            ]):
                ctk.CTkLabel(campos, text=lbl, font=F_PEQ, text_color="#8D6E63").grid(row=0, column=col, padx=6, sticky="w")
                if tipo == "decimal":
                    e = self._crear_entry_decimal(campos, font=F_NORMAL, width=w)
                elif tipo == "entero":
                    e = self._crear_entry_entero(campos, font=F_NORMAL, width=w)
                else:
                    e = self._crear_entry_texto(campos, font=F_NORMAL, width=w)
                e.grid(row=1, column=col, padx=6, pady=(3, 0))
                if val: e.insert(0, val)
                setattr(pf, f"entry_{col}", e)

        if self.caso.productos:
            for p in self.caso.productos:
                _agregar(p.nombre, str(p.mano_obra_directa), str(p.materiales_directos),
                        str(p.unidades_producidas), str(p.precio_venta_unitario))
        else:
            _agregar(); _agregar()

        def _siguiente():
            errores, productos = [], []
            for pf in self._producto_frames:
                nombre = pf.entry_0.get().strip()
                if not nombre: continue
                try: mo = float(pf.entry_1.get() or 0)
                except ValueError: errores.append(f"'{nombre}': MO invalida."); mo = 0
                try: mat = float(pf.entry_2.get() or 0)
                except ValueError: errores.append(f"'{nombre}': materiales invalidos."); mat = 0
                try: uds = int(float(pf.entry_3.get() or 0))
                except ValueError: errores.append(f"'{nombre}': unidades invalidas."); uds = 0
                try: precio = float(pf.entry_4.get() or 0)
                except ValueError: errores.append(f"'{nombre}': precio invalido."); precio = 0
                if mo < 0 or mat < 0 or precio < 0:
                    errores.append(f"'{nombre}': valores monetarios no pueden ser negativos.")
                if uds <= 0: errores.append(f"'{nombre}': unidades deben ser > 0.")
                productos.append(Producto(nombre=nombre, mano_obra_directa=mo,
                                         materiales_directos=mat, unidades_producidas=uds,
                                         precio_venta_unitario=precio))
            if not productos: errores.append("Debe ingresar al menos un producto con nombre.")
            if errores: messagebox.showwarning("Corrija errores", "\n".join(errores)); return
            self.caso.productos = productos
            if self.caso.base_asignacion_tradicional == 0 and not self.es_ejemplo:
                self.caso.base_asignacion_tradicional = sum(p.mano_obra_directa for p in productos)
            self._siguiente_consumos_iniciales()
            self.mostrar_paso(2)

        self._botones_navegacion(self.frame_contenido, "Siguiente >",
                                comando_siguiente=_siguiente, mostrar_anterior=False)

    def _del_producto(self, pf):
        self._producto_frames.remove(pf)
        pf.destroy()
        for i, pframe in enumerate(self._producto_frames):
            pframe.winfo_children()[0].winfo_children()[0].configure(text=f"  Producto {i + 1}")

    # =====================================================================
    # PASO 2: CIF TRADICIONAL
    # =====================================================================
    def _mostrar_tradicional(self):
        tit = "Paso 2: Parametros del costeo tradicional (Calculo del CIFA)"
        desc = "Defina el CIF estimado total y la base para distribuir los costos indirectos."
        if self.es_ejemplo:
            tit += " - JOAA"; desc = "Datos precargados del caso de ejemplo."
        self._cabecera_paso(tit, desc)

        hf = ctk.CTkFrame(self.frame_contenido, fg_color=CLR_HELP_BG, corner_radius=8)
        hf.pack(fill="x", padx=10, pady=(0, 10))
        ctk.CTkLabel(hf, text=(
            "El metodo tradicional usa una unica tasa para distribuir todos los CIF. "
            "El resultado se llama Tasa de distribucion de los CIF."
        ), font=F_PEQ, text_color=CLR_HELP, wraplength=1200, justify="left").pack(padx=12, pady=8)

        card = ctk.CTkFrame(self.frame_contenido, fg_color=CLR_FONDO_CARD, corner_radius=10,
                           border_width=1, border_color=CLR_BORDE)
        card.pack(fill="x", padx=40, pady=10)
        ctk.CTkLabel(card, text="Parametros del costeo tradicional", font=F_ENCABEZADO,
                    text_color=CLR_TITULO).pack(padx=25, pady=(20, 15), anchor="w")

        for txt_lbl, attr, ayuda, tipo in [
            ("CIF estimado total (S/.)", "cif_estimado_total",
             "Monto total estimado de Costos Indirectos de Fabricacion.", "decimal"),
            ("Base de asignacion tradicional (S/.)", "base_asignacion_tradicional",
             "Ej: suma de mano de obra directa, horas maquina, etc.", "decimal"),
            ("Origen de la base de asignacion", "origen_base",
             "Describa de donde proviene esta base.", "texto"),
        ]:
            row = ctk.CTkFrame(card, fg_color="transparent")
            row.pack(fill="x", padx=25, pady=6)
            ctk.CTkLabel(row, text=txt_lbl, font=F_NORMAL, width=300, anchor="w").pack(side="left")
            w = 420 if attr == "origen_base" else 320
            if tipo == "decimal":
                e = self._crear_entry_decimal(row, font=F_NORMAL, width=w)
            else:
                e = self._crear_entry_texto(row, font=F_NORMAL, width=w)
            e.pack(side="left", padx=15)
            e.insert(0, str(getattr(self.caso, attr, "")) if getattr(self.caso, attr, "") != 0 else "")
            ctk.CTkLabel(row, text=ayuda, font=F_PEQ, text_color=CLR_HELP).pack(side="left", padx=10)
            setattr(self, f"_entry_{attr}", e)

        sep = ctk.CTkFrame(card, fg_color=CLR_BORDE, height=1)
        sep.pack(fill="x", padx=25, pady=(15, 10))
        self._lbl_tasa = ctk.CTkLabel(card, text="", font=("Segoe UI", 17, "bold"), text_color=CLR_ACCENT)
        self._lbl_tasa.pack(padx=25, pady=(0, 20), anchor="w")

        def _actualizar(*_):
            try:
                cif = float(self._entry_cif_estimado_total.get() or 0)
                base = float(self._entry_base_asignacion_tradicional.get() or 0)
                if base > 0:
                    self._lbl_tasa.configure(
                        text=f"Tasa de distribucion de los CIF = S/. {cif / base:,.2f} x S/. 1 de la base")
                else:
                    self._lbl_tasa.configure(text="")
            except ValueError:
                self._lbl_tasa.configure(text="Ingrese valores numericos para ver la tasa.")

        self._entry_cif_estimado_total.bind("<KeyRelease>", _actualizar)
        self._entry_base_asignacion_tradicional.bind("<KeyRelease>", _actualizar)
        _actualizar()

        def _siguiente():
            errores = []
            try: self.caso.cif_estimado_total = float(self._entry_cif_estimado_total.get() or 0)
            except ValueError: errores.append("CIF estimado: ingrese valor numerico.")
            try: self.caso.base_asignacion_tradicional = float(self._entry_base_asignacion_tradicional.get() or 0)
            except ValueError: errores.append("Base de asignacion: ingrese valor numerico.")
            self.caso.origen_base = self._entry_origen_base.get().strip()
            if self.caso.cif_estimado_total < 0: errores.append("CIF total no puede ser negativo.")
            if self.caso.base_asignacion_tradicional <= 0: errores.append("Base de asignacion debe ser > 0.")
            if errores: messagebox.showwarning("Corrija errores", "\n".join(errores)); return
            self.mostrar_paso(3)

        self._botones_navegacion(self.frame_contenido, "Siguiente >", comando_siguiente=_siguiente)

    # =====================================================================
    # PASO 3: ACTIVIDADES
    # =====================================================================
    def _mostrar_actividades(self):
        tit = "Paso 3: Actividades (Partidas de costos CIF)"
        desc = "Desglose el CIF total en actividades. Defina el impulsador de cada una."
        if self.es_ejemplo:
            tit += " - JOAA"; desc = "Datos precargados del caso de ejemplo."
        self._cabecera_paso(tit, desc)

        hf = ctk.CTkFrame(self.frame_contenido, fg_color=CLR_HELP_BG, corner_radius=8)
        hf.pack(fill="x", padx=10, pady=(0, 5))
        ctk.CTkLabel(hf, text=(
            "Cada actividad representa un rubro de los CIF. Indique costo anual, "
            "impulsador de costos y valor anual estimado. El costo por unidad se calcula automaticamente."
        ), font=F_PEQ, text_color=CLR_HELP, wraplength=1200, justify="left").pack(padx=12, pady=8)

        scroll = ctk.CTkScrollableFrame(self.frame_contenido, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=5, pady=(0, 5))
        self._actividad_frames = []
        AW, CW, IW, VW, UW = 250, 155, 270, 165, 180

        self._btn_add_act = ctk.CTkButton(
            scroll, text="+ Agregar actividad", font=F_NORMAL,
            fg_color="#2E7D32", hover_color="#1B5E20", height=42,
            corner_radius=8, command=lambda: _agregar())
        self._btn_add_act.pack(pady=8, anchor="w", padx=3)

        def _cpu_str(pf):
            try:
                ca = float(pf.entry_1.get() or 0); v = float(pf.entry_3.get() or 0)
                if v > 0: return f_soles(ca / v)
            except ValueError: pass
            return "-"

        def _recalc(*_):
            for pf in self._actividad_frames:
                pf.lbl_costo.configure(text=_cpu_str(pf))

        def _agregar(nombre="", costo="", imp="", valor=""):
            pf = ctk.CTkFrame(scroll, fg_color=CLR_FONDO_CARD, corner_radius=10,
                             border_width=1, border_color=CLR_BORDE)
            self._actividad_frames.append(pf)
            pf.pack(fill="x", pady=3, padx=3, before=self._btn_add_act)

            hdr = ctk.CTkFrame(pf, fg_color=CLR_TABLA_HDR)
            hdr.pack(fill="x")
            hf2 = ctk.CTkFrame(hdr, fg_color="transparent")
            hf2.pack(fill="x", padx=12, pady=7, ipady=4)

            x = 0; gap = 8
            for txt, w in [("Actividad (Partida de costos CIF)", AW), ("Costo anual (S/.)", CW),
                           ("Impulsador de costos", IW), ("Valor anual estimado", VW),
                           ("Costo x unidad\nde impulsador", UW)]:
                ctk.CTkLabel(hf2, text=txt, font=("Segoe UI", 12, "bold"),
                            text_color="#FFFFFF", width=w, anchor="w").place(x=x, y=0)
                x += w + gap

            datos = ctk.CTkFrame(pf, fg_color="transparent")
            datos.pack(fill="x", padx=12, pady=10)
            datos.configure(height=40)

            e0 = self._crear_entry_texto(datos, font=F_TABLA, width=AW)
            e0.place(x=0, y=0); e0.insert(0, nombre)
            setattr(pf, "entry_0", e0)
            x2 = AW + gap
            e1 = self._crear_entry_decimal(datos, font=F_TABLA, width=CW)
            e1.place(x=x2, y=0); e1.insert(0, costo)
            e1.bind("<KeyRelease>", _recalc); setattr(pf, "entry_1", e1)
            x2 += CW + gap
            e2 = self._crear_entry_texto(datos, font=F_TABLA, width=IW)
            e2.place(x=x2, y=0); e2.insert(0, imp)
            setattr(pf, "entry_2", e2)
            x2 += IW + gap
            e3 = self._crear_entry_decimal(datos, font=F_TABLA, width=VW)
            e3.place(x=x2, y=0); e3.insert(0, valor)
            e3.bind("<KeyRelease>", _recalc); setattr(pf, "entry_3", e3)
            x2 += VW + gap
            pf.lbl_costo = ctk.CTkLabel(datos, text="-", font=F_TABLA,
                                       text_color=CLR_ACCENT, width=UW, anchor="w")
            pf.lbl_costo.place(x=x2, y=0)
            x2 += UW + 10
            ctk.CTkButton(datos, text="X", font=("Segoe UI", 12, "bold"), fg_color=CLR_RED,
                         hover_color="#8B0000", width=32, height=32, corner_radius=6,
                         command=lambda p=pf: self._del_actividad(p)).place(x=x2, y=0)
            _recalc()

        if self.caso.partidas_cif:
            for p in self.caso.partidas_cif:
                _agregar(p.nombre, str(p.costo_anual), p.impulsador, str(p.valor_anual_estimado))
        else:
            _agregar()

        def _siguiente():
            actividades, errores = [], []
            for pf in self._actividad_frames:
                nombre = pf.entry_0.get().strip()
                try: costo = float(pf.entry_1.get() or 0)
                except ValueError: errores.append(f"Costo anual invalido en '{nombre or '?'}'"); costo = 0
                imp = pf.entry_2.get().strip()
                try: valor = float(pf.entry_3.get() or 0)
                except ValueError: errores.append(f"Valor anual invalido en '{nombre or '?'}'"); valor = 0
                if not nombre: errores.append("Todas las actividades deben tener nombre."); continue
                if not imp: errores.append(f"'{nombre}': indique el impulsador."); continue
                if costo < 0: errores.append(f"'{nombre}': costo anual no puede ser negativo.")
                if valor <= 0: errores.append(f"'{nombre}': valor anual estimado debe ser > 0.")
                actividades.append(PartidaCIF(nombre=nombre, costo_anual=costo,
                                             impulsador=imp, valor_anual_estimado=valor))
            if not actividades: errores.append("Defina al menos una actividad.")
            if errores: messagebox.showwarning("Corrija errores", "\n".join(errores)); return
            self.caso.partidas_cif = actividades
            self._siguiente_consumos_iniciales()
            self.mostrar_paso(4)

        self._botones_navegacion(self.frame_contenido, "Siguiente >", comando_siguiente=_siguiente)

    def _del_actividad(self, pf):
        self._actividad_frames.remove(pf); pf.destroy()

    # =====================================================================
    # PASO 4: CONSUMOS
    # =====================================================================
    def _mostrar_consumos(self):
        tit = "Paso 4: Consumo de impulsadores por producto"
        desc = "Indique cuanto consume cada producto de cada impulsador de costos."
        if self.es_ejemplo:
            tit += " - JOAA"; desc = "Datos precargados del caso de ejemplo."
        self._cabecera_paso(tit, desc)

        hf = ctk.CTkFrame(self.frame_contenido, fg_color=CLR_HELP_BG, corner_radius=8)
        hf.pack(fill="x", padx=10, pady=(0, 5))
        ctk.CTkLabel(hf, text=(
            "Para cada producto ingrese la cantidad consumida de cada impulsador. "
            "Estos valores determinan como se distribuye el costo de cada actividad."
        ), font=F_PEQ, text_color=CLR_HELP, wraplength=1200, justify="left").pack(padx=12, pady=8)

        scroll = ctk.CTkScrollableFrame(self.frame_contenido, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=5, pady=(0, 5))
        self._cons_entries = {}

        for producto in self.caso.productos:
            pf = ctk.CTkFrame(scroll, fg_color=CLR_FONDO_CARD, corner_radius=10,
                             border_width=1, border_color=CLR_BORDE)
            pf.pack(fill="x", pady=5, padx=3)
            enc = ctk.CTkFrame(pf, fg_color=CLR_TABLA_HDR, corner_radius=10)
            enc.pack(fill="x")
            ctk.CTkLabel(enc, text=f"  {producto.nombre}", font=F_ENCABEZADO,
                        text_color="#FFFFFF").pack(side="left", padx=12, pady=8)
            ctk.CTkLabel(enc, text=f"MO: {f_soles(producto.mano_obra_directa)}  |  "
                                   f"Materiales: {f_soles(producto.materiales_directos)}",
                        font=F_PEQ, text_color="#FFCCBC").pack(side="right", padx=12, pady=8)

            datos = ctk.CTkFrame(pf, fg_color="transparent")
            datos.pack(fill="x", padx=18, pady=12)
            for c, txt in enumerate(["Impulsador de costos", "Cantidad consumida",
                                      "Costo x unidad", "CIFA parcial"]):
                ctk.CTkLabel(datos, text=txt, font=F_TABLA_B, text_color="#8D6E63").grid(
                    row=0, column=c, padx=12, sticky="w")

            self._cons_entries[producto.nombre] = {}
            for i, partida in enumerate(self.caso.partidas_cif):
                partida.calcular_costo_por_unidad(); r = i + 1
                ctk.CTkLabel(datos, text=partida.impulsador, font=F_TABLA).grid(row=r, column=0, padx=12, pady=5, sticky="w")
                entry = self._crear_entry_decimal(datos, font=F_TABLA, width=170)
                entry.grid(row=r, column=1, padx=12, pady=5)
                val = self.caso.consumos.get(producto.nombre, {}).get(partida.impulsador, 0.0)
                entry.insert(0, str(int(val)) if val == int(val) else str(val))
                self._cons_entries[producto.nombre][partida.impulsador] = entry
                ctk.CTkLabel(datos, text=f_soles(partida.costo_por_unidad_impulsador),
                            font=F_TABLA, text_color="#8D6E63").grid(row=r, column=2, padx=12, pady=5, sticky="w")
                cl = ctk.CTkLabel(datos, text="-", font=F_TABLA, text_color=CLR_ACCENT)
                cl.grid(row=r, column=3, padx=12, pady=5, sticky="w")

                def _up(e=entry, pl=cl, cpu=partida.costo_por_unidad_impulsador):
                    try: pl.configure(text=f_soles(float(e.get() or 0) * cpu))
                    except: pl.configure(text="-")
                entry.bind("<KeyRelease>", _up)

        def _siguiente():
            errores = []
            for p in self.caso.productos:
                for partida in self.caso.partidas_cif:
                    k = partida.impulsador
                    try: v = float(self._cons_entries[p.nombre][k].get() or 0)
                    except ValueError: errores.append(f"'{p.nombre}' - '{k}': numero invalido."); v = 0.0
                    if v < 0: errores.append(f"'{p.nombre}' - '{k}': no puede ser negativo.")
                    self.caso.consumos[p.nombre][k] = v
            if errores: messagebox.showwarning("Corrija errores", "\n".join(errores)); return
            calcular_todo(self.caso)
            self.mostrar_paso(5)

        self._botones_navegacion(self.frame_contenido, "Calcular y ver resultados >",
                                comando_siguiente=_siguiente)

    def _siguiente_consumos_iniciales(self):
        for p in self.caso.productos:
            if p.nombre not in self.caso.consumos: self.caso.consumos[p.nombre] = {}
            for partida in self.caso.partidas_cif:
                if partida.impulsador not in self.caso.consumos[p.nombre]:
                    self.caso.consumos[p.nombre][partida.impulsador] = 0.0

    # =====================================================================
    # PASO 5: RESULTADOS
    # =====================================================================
    def _mostrar_resultados(self):
        self._tabla_labels.clear()
        self._tabla_head_labels.clear()

        self._cabecera_paso("Resultados: comparacion de metodos de costeo",
                           "Compare costo unitario y margen de rentabilidad: Tradicional vs ABC.")

        # Tabs
        tabs = ctk.CTkTabview(self.frame_contenido, fg_color="transparent",
                             segmented_button_fg_color="#E8D5C8",
                             segmented_button_selected_color=CLR_TABLA_HDR,
                             segmented_button_selected_hover_color="#BF360C",
                             corner_radius=10)
        tabs.pack(fill="both", expand=True, padx=5, pady=(5, 0))

        tabs.add("  Tradicional  "); tabs.add("  ABC  "); tabs.add("  Comparacion  "); tabs.add("  Actividades  ")

        self._tbl_trad(tabs.tab("  Tradicional  "), "trad")
        self._tbl_abc(tabs.tab("  ABC  "), "abc")
        self._tbl_comp(tabs.tab("  Comparacion  "), "comp")
        self._tbl_resumen(tabs.tab("  Actividades  "), "act")

        # ---- Sensibilidad con sliders (panel fijo abajo) ----
        sens_frame = ctk.CTkFrame(self.frame_contenido, fg_color=CLR_FONDO_CARD, corner_radius=10,
                                 border_width=1, border_color=CLR_BORDE)
        sens_frame.pack(fill="x", padx=10, pady=(8, 0))

        sens_inner = ctk.CTkFrame(sens_frame, fg_color="transparent")
        sens_inner.pack(fill="x", padx=15, pady=10)

        ctk.CTkLabel(sens_inner, text="Analisis de sensibilidad (arrastre los sliders):",
                    font=("Segoe UI", 14, "bold"), text_color=CLR_TITULO).pack(anchor="w", pady=(0, 5))

        sliders_row = ctk.CTkFrame(sens_inner, fg_color="transparent")
        sliders_row.pack(fill="x")

        # Slider 1: CIF total (% variacion)
        col1 = ctk.CTkFrame(sliders_row, fg_color="transparent")
        col1.pack(side="left", fill="x", expand=True, padx=8)
        ctk.CTkLabel(col1, text=f"CIF total (S/. {self.caso.cif_estimado_total:,.0f})",
                    font=F_PEQ, text_color=CLR_SECONDARY).pack(anchor="w")
        s_cif = ctk.CTkSlider(col1, from_=0.5, to=2.0, number_of_steps=30, width=220,
                             progress_color=CLR_ACCENT, button_color=CLR_TITULO,
                             button_hover_color=CLR_ACCENT_HOVER)
        s_cif.set(1.0); s_cif.pack(fill="x", pady=(3, 0))
        ctk.CTkLabel(col1, text="50%  -  200%", font=("Segoe UI", 10), text_color="#8D6E63").pack(anchor="w")

        # Slider 2: MO Pala/Primer producto
        if self.caso.productos:
            col2 = ctk.CTkFrame(sliders_row, fg_color="transparent")
            col2.pack(side="left", fill="x", expand=True, padx=8)
            p0 = self.caso.productos[0]
            ctk.CTkLabel(col2, text=f"MO {p0.nombre[:15]} (S/. {p0.mano_obra_directa:,.0f})",
                        font=F_PEQ, text_color=CLR_SECONDARY).pack(anchor="w")
            s_mo0 = ctk.CTkSlider(col2, from_=0.5, to=2.0, number_of_steps=30, width=220,
                                 progress_color=CLR_ACCENT, button_color=CLR_TITULO,
                                 button_hover_color=CLR_ACCENT_HOVER)
            s_mo0.set(1.0); s_mo0.pack(fill="x", pady=(3, 0))
            ctk.CTkLabel(col2, text="50%  -  200%", font=("Segoe UI", 10), text_color="#8D6E63").pack(anchor="w")
        else:
            s_mo0 = None

        # Slider 3: MO Podadora/Segundo producto
        if len(self.caso.productos) > 1:
            col3 = ctk.CTkFrame(sliders_row, fg_color="transparent")
            col3.pack(side="left", fill="x", expand=True, padx=8)
            p1 = self.caso.productos[1]
            ctk.CTkLabel(col3, text=f"MO {p1.nombre[:15]} (S/. {p1.mano_obra_directa:,.0f})",
                        font=F_PEQ, text_color=CLR_SECONDARY).pack(anchor="w")
            s_mo1 = ctk.CTkSlider(col3, from_=0.5, to=2.0, number_of_steps=30, width=220,
                                 progress_color=CLR_ACCENT, button_color=CLR_TITULO,
                                 button_hover_color=CLR_ACCENT_HOVER)
            s_mo1.set(1.0); s_mo1.pack(fill="x", pady=(3, 0))
            ctk.CTkLabel(col3, text="50%  -  200%", font=("Segoe UI", 10), text_color="#8D6E63").pack(anchor="w")
        else:
            s_mo1 = None

        # Slider 4: Unidades producto 1
        if self.caso.productos:
            col4 = ctk.CTkFrame(sliders_row, fg_color="transparent")
            col4.pack(side="left", fill="x", expand=True, padx=8)
            p0 = self.caso.productos[0]
            ctk.CTkLabel(col4, text=f"Unidades {p0.nombre[:15]} ({p0.unidades_producidas:,})",
                        font=F_PEQ, text_color=CLR_SECONDARY).pack(anchor="w")
            s_uds0 = ctk.CTkSlider(col4, from_=0.5, to=2.0, number_of_steps=30, width=220,
                                  progress_color=CLR_ACCENT, button_color=CLR_TITULO,
                                  button_hover_color=CLR_ACCENT_HOVER)
            s_uds0.set(1.0); s_uds0.pack(fill="x", pady=(3, 0))
            ctk.CTkLabel(col4, text="50%  -  200%", font=("Segoe UI", 10), text_color="#8D6E63").pack(anchor="w")
        else:
            s_uds0 = None

        # Guardar valores originales
        cif_orig = self.caso.cif_estimado_total
        mo_orig = [p.mano_obra_directa for p in self.caso.productos]
        uds_orig = [p.unidades_producidas for p in self.caso.productos]

        def _on_slider(*_):
            factor_cif = s_cif.get()
            self.caso.cif_estimado_total = cif_orig * factor_cif
            for i, p in enumerate(self.caso.productos):
                p.mano_obra_directa = mo_orig[i]
                p.unidades_producidas = uds_orig[i]
            if s_mo0: self.caso.productos[0].mano_obra_directa = mo_orig[0] * s_mo0.get()
            if s_mo1: self.caso.productos[1].mano_obra_directa = mo_orig[1] * s_mo1.get()
            if s_uds0: self.caso.productos[0].unidades_producidas = max(1, int(uds_orig[0] * s_uds0.get()))
            calcular_todo(self.caso)
            # Refrescar tablas (in-place via cache)
            self._tbl_trad(tabs.tab("  Tradicional  "), "trad")
            self._tbl_abc(tabs.tab("  ABC  "), "abc")
            self._tbl_comp(tabs.tab("  Comparacion  "), "comp")
            self._tbl_resumen(tabs.tab("  Actividades  "), "act")

        s_cif.configure(command=_on_slider)
        if s_mo0: s_mo0.configure(command=_on_slider)
        if s_mo1: s_mo1.configure(command=_on_slider)
        if s_uds0: s_uds0.configure(command=_on_slider)

        # Botones inferiores
        botones = ctk.CTkFrame(self.frame_contenido, fg_color="transparent")
        botones.pack(fill="x", padx=10, pady=8, side="bottom")
        ctk.CTkButton(botones, text="  Inicio", font=F_NORMAL, width=110,
                     fg_color=CLR_SECONDARY, hover_color=CLR_SEC_HOVER,
                     command=lambda: self.mostrar_paso(0)).pack(side="left", padx=4)
        ctk.CTkButton(botones, text="  Editar datos", font=F_NORMAL, width=140,
                     fg_color=CLR_GREY, hover_color=CLR_GREY_HOVER,
                     command=lambda: self.mostrar_paso(1)).pack(side="left", padx=4)
        ctk.CTkButton(botones, text="Guardar caso", font=F_NORMAL,
                     fg_color=CLR_ACCENT, hover_color=CLR_ACCENT_HOVER,
                     command=self._guardar_caso).pack(side="right", padx=4)
        ctk.CTkButton(botones, text="Exportar CSV", font=F_NORMAL,
                     fg_color=CLR_GREEN, hover_color="#0D4715",
                     command=self._exportar_csv).pack(side="right", padx=4)

    # ---- Tablas ----
    def _crear_tabla(self, parent, columnas, filas, tab_id=None):
        if tab_id and tab_id in self._tabla_labels:
            stored = self._tabla_labels[tab_id]
            head_stored = self._tabla_head_labels.get(tab_id)
            # Verify widgets still exist and row counts match
            if (stored and stored[0] and stored[0][0].winfo_exists()
                    and len(stored) == len(filas)
                    and head_stored and len(head_stored) == len(columnas)):
                # Update header
                head_label: ctk.CTkLabel
                for c, txt in enumerate(columnas):
                    head_stored[c].configure(text=txt)
                # Update cell labels
                for r, fila in enumerate(filas):
                    row_labels = stored[r]
                    for c, (val, negrita, clr) in enumerate(fila):
                        if c < len(row_labels):
                            row_labels[c].configure(text=val, text_color=clr or "#3E2723")
                return

        # Full creation
        for w in parent.winfo_children():
            w.destroy()
        container = ctk.CTkFrame(parent, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=5, pady=5)
        canvas = tk.Canvas(container, bg=CLR_FONDO, highlightthickness=0)
        sb_y = ctk.CTkScrollbar(container, orientation="vertical", command=canvas.yview)
        sb_x = ctk.CTkScrollbar(container, orientation="horizontal", command=canvas.xview)
        tf = ctk.CTkFrame(canvas, fg_color=CLR_FONDO_CARD, corner_radius=8,
                         border_width=1, border_color=CLR_BORDE)
        tf.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=tf, anchor="nw")
        canvas.configure(yscrollcommand=sb_y.set, xscrollcommand=sb_x.set)
        canvas.pack(side="left", fill="both", expand=True)
        sb_y.pack(side="right", fill="y"); sb_x.pack(side="bottom", fill="x")

        def _mw(event): canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", _mw))
        canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))

        head_labels = []
        for c, txt in enumerate(columnas):
            lbl = ctk.CTkLabel(tf, text=txt, font=("Segoe UI", 13, "bold"), text_color="#FFFFFF",
                              fg_color=CLR_TABLA_HDR, anchor="center")
            lbl.grid(row=0, column=c, sticky="nsew")
            tf.grid_columnconfigure(c, weight=1, minsize=max(130, len(txt) * 5))
            head_labels.append(lbl)

        stored_rows = []
        for r, fila in enumerate(filas):
            bg = CLR_TABLA_EVEN if r % 2 == 0 else CLR_TABLA_ODD
            row_labels = []
            for c, (val, negrita, clr) in enumerate(fila):
                fuente = F_TABLA_B if negrita else F_TABLA
                lbl = ctk.CTkLabel(tf, text=val, font=fuente, fg_color=bg,
                                  text_color=clr or "#3E2723", anchor="center" if c > 0 else "w")
                lbl.grid(row=r + 1, column=c, sticky="nsew", ipadx=8, ipady=3)
                row_labels.append(lbl)
            stored_rows.append(row_labels)

        if tab_id:
            self._tabla_labels[tab_id] = stored_rows
            self._tabla_head_labels[tab_id] = head_labels

    def _color_m(self, v):
        try:
            n = float(v.replace("S/. ", "").replace(",", ""))
            return CLR_GREEN if n >= 0 else CLR_RED
        except: return "#3E2723"

    def _tbl_trad(self, parent, tab_id=None):
        cols = ["Concepto"] + [p.nombre for p in self.caso.productos]
        filas = []
        filas.append([("Tasa distribucion CIF", True, None)]
                     + [(f"{f_soles(self.caso.tasa_tradicional)} x S/. 1 base", False, None)
                        for _ in self.caso.productos])
        for key, attr, neg in [("Materiales directos", "materiales_directos", False),
                                ("Mano de obra directa", "mano_obra_directa", False),
                                ("CIFA", "cifa_tradicional", True),
                                ("Costo total", "costo_total_tradicional", True),
                                ("Unidades producidas", "unidades_producidas", False),
                                ("Costo unitario", "costo_unitario_tradicional", True),
                                ("Precio venta unitario", "precio_venta_unitario", False)]:
            f = f_num if attr == "unidades_producidas" else f_soles
            filas.append([(key, neg, None)] + [(f(getattr(p, attr)), neg, None) for p in self.caso.productos])
        m_fila = [("Margen de rentabilidad", True, None)]
        for p in self.caso.productos:
            v = f_soles(p.margen_rentabilidad_tradicional)
            m_fila.append((v, True, self._color_m(v)))
        filas.append(m_fila)
        self._crear_tabla(parent, cols, filas, tab_id)

    def _tbl_abc(self, parent, tab_id=None):
        cols = ["Concepto"] + [p.nombre for p in self.caso.productos]
        filas = []
        filas.append([("Materiales directos", False, None)]
                     + [(f_soles(p.materiales_directos), False, None) for p in self.caso.productos])
        filas.append([("Mano de obra directa", False, None)]
                     + [(f_soles(p.mano_obra_directa), False, None) for p in self.caso.productos])
        for partida in self.caso.partidas_cif:
            fila = [(f"CIFA: {partida.nombre}", False, None)]
            for p in self.caso.productos:
                c = self.caso.consumos.get(p.nombre, {}).get(partida.impulsador, 0.0)
                fila.append((f_soles(c * partida.costo_por_unidad_impulsador), False, None))
            filas.append(fila)
        for key, attr in [("CIFA Total ABC", "cifa_abc"), ("Costo total", "costo_total_abc"),
                          ("Unidades producidas", "unidades_producidas"),
                          ("Costo unitario", "costo_unitario_abc"),
                          ("Precio venta unitario", "precio_venta_unitario")]:
            f = f_num if attr == "unidades_producidas" else f_soles
            filas.append([(key, True, None)] + [(f(getattr(p, attr)), True, None) for p in self.caso.productos])
        m_fila = [("Margen de rentabilidad", True, None)]
        for p in self.caso.productos:
            v = f_soles(p.margen_rentabilidad_abc); m_fila.append((v, True, self._color_m(v)))
        filas.append(m_fila)
        self._crear_tabla(parent, cols, filas, tab_id)

    def _tbl_comp(self, parent, tab_id=None):
        cols = ["Concepto"]
        for p in self.caso.productos:
            cols += [f"{p.nombre} - Tradicional", f"{p.nombre} - ABC", "Diferencia"]
        filas = []
        def _ar(label, vals):
            row = [(label, False, None)]
            for vt_s, va_s in vals:
                try:
                    vt = float(vt_s.replace("S/. ", "").replace(",", ""))
                    va = float(va_s.replace("S/. ", "").replace(",", ""))
                    d = va - vt; ds = f"+{f_soles(d)}" if d > 0 else f_soles(d)
                    dc = CLR_GREEN if d >= 0 else CLR_RED
                except: ds = "-"; dc = "#616161"
                row += [(vt_s, False, None), (va_s, False, None), (ds, True, dc)]
            filas.append(row)
        for concepto, attr_t, attr_a in [("CIFA", "cifa_tradicional", "cifa_abc"),
                                          ("Costo total", "costo_total_tradicional", "costo_total_abc"),
                                          ("Costo unitario", "costo_unitario_tradicional", "costo_unitario_abc"),
                                          ("Margen rentabilidad", "margen_rentabilidad_tradicional",
                                           "margen_rentabilidad_abc")]:
            _ar(concepto, [(f_soles(getattr(p, attr_t)), f_soles(getattr(p, attr_a)))
                          for p in self.caso.productos])
        self._crear_tabla(parent, cols, filas, tab_id)

    def _tbl_resumen(self, parent, tab_id=None):
        cols = ["Actividad (Partida CIF)", "Costo anual", "Impulsador de costos",
                "Valor anual estimado", "Costo x unidad impulsador"]
        cols += [f"Consumo {p.nombre}" for p in self.caso.productos]
        cols += [f"CIFA {p.nombre}" for p in self.caso.productos]
        filas = []
        for partida in self.caso.partidas_cif:
            fila = [(partida.nombre, True, None), (f_soles(partida.costo_anual), False, None),
                    (partida.impulsador, False, None), (f_num(partida.valor_anual_estimado), False, None),
                    (f_soles(partida.costo_por_unidad_impulsador), False, None)]
            for p in self.caso.productos:
                c = self.caso.consumos.get(p.nombre, {}).get(partida.impulsador, 0.0)
                fila.append((f_num(c), False, None))
            for p in self.caso.productos:
                c = self.caso.consumos.get(p.nombre, {}).get(partida.impulsador, 0.0)
                fila.append((f_soles(c * partida.costo_por_unidad_impulsador), False, None))
            filas.append(fila)
        self._crear_tabla(parent, cols, filas, tab_id)

    # =====================================================================
    # Guardar / Exportar
    # =====================================================================
    def _guardar_caso(self):
        ruta = filedialog.asksaveasfilename(title="Guardar caso", defaultextension=".json",
                                            filetypes=[("JSON", "*.json")])
        if ruta:
            try:
                guardar_caso(self.caso, ruta)
                messagebox.showinfo("Guardado", "Caso guardado exitosamente.")
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def _exportar_csv(self):
        ruta = filedialog.asksaveasfilename(title="Exportar CSV", defaultextension=".csv",
                                            filetypes=[("CSV", "*.csv")])
        if ruta:
            try:
                with open(ruta, "w", newline="", encoding="utf-8-sig") as f:
                    w = csv.writer(f)
                    w.writerow(["RESULTADOS - COSTEO TRADICIONAL"])
                    w.writerow(["Concepto"] + [p.nombre for p in self.caso.productos])
                    w.writerow(["Tasa", f"{f_soles(self.caso.tasa_tradicional)}"])
                    for p in self.caso.productos:
                        w.writerow(["Materiales", f_soles(p.materiales_directos)])
                        w.writerow(["MO", f_soles(p.mano_obra_directa)])
                        w.writerow(["CIFA", f_soles(p.cifa_tradicional)])
                        w.writerow(["Costo total", f_soles(p.costo_total_tradicional)])
                        w.writerow(["Costo unitario", f_soles(p.costo_unitario_tradicional)])
                        w.writerow(["Margen", f_soles(p.margen_rentabilidad_tradicional)])
                    w.writerow([])
                    w.writerow(["RESULTADOS - COSTEO ABC"])
                    for p in self.caso.productos:
                        w.writerow(["Materiales", f_soles(p.materiales_directos)])
                        w.writerow(["MO", f_soles(p.mano_obra_directa)])
                        w.writerow(["CIFA ABC", f_soles(p.cifa_abc)])
                        w.writerow(["Costo total", f_soles(p.costo_total_abc)])
                        w.writerow(["Costo unitario", f_soles(p.costo_unitario_abc)])
                        w.writerow(["Margen", f_soles(p.margen_rentabilidad_abc)])
                messagebox.showinfo("Exportado", "CSV exportado exitosamente.")
            except Exception as e:
                messagebox.showerror("Error", str(e))


def iniciar_app():
    app = App()
    app.mainloop()
