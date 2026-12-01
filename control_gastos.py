
import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import math

# =====================================
# CONFIGURACION
# =====================================

COLOR_FONDO = "#F2F5F9"
COLOR_AZUL = "#24476B"
COLOR_AZUL_CLARO = "#DCEAF7"
COLOR_VERDE = "#218C62"
COLOR_ROJO = "#C0392B"
COLOR_BLANCO = "#FFFFFF"
COLOR_TEXTO = "#263445"

ARCHIVO = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "movimientos.json"
)

movimientos = []


# =====================================
# GUARDAR Y CARGAR DATOS
# =====================================

def guardar_movimientos():
    temporal = ARCHIVO + ".tmp"

    with open(temporal, "w", encoding="utf-8") as archivo:
        json.dump(movimientos, archivo, indent=4, ensure_ascii=False)

    os.replace(temporal, ARCHIVO)


def cargar_movimientos():
    global movimientos

    if not os.path.exists(ARCHIVO):
        movimientos = []
        return

    try:
        with open(ARCHIVO, "r", encoding="utf-8") as archivo:
            datos = json.load(archivo)

        if not isinstance(datos, list):
            raise ValueError("Formato de datos incorrecto")

        movimientos = []

        for dato in datos:
            if not isinstance(dato, dict):
                continue

            descripcion = dato.get("descripcion")
            tipo = dato.get("tipo")
            monto = dato.get("monto")

            if (
                isinstance(descripcion, str)
                and descripcion.strip()
                and tipo in ("Ingreso", "Gasto")
                and isinstance(monto, (int, float))
                and not isinstance(monto, bool)
                and math.isfinite(monto)
                and monto > 0
            ):
                movimientos.append({
                    "descripcion": descripcion,
                    "tipo": tipo,
                    "monto": float(monto)
                })

    except (OSError, ValueError, json.JSONDecodeError):
        movimientos = []
        messagebox.showwarning(
            "Aviso",
            "No se pudieron cargar los datos guardados."
        )


# =====================================
# FUNCIONES PRINCIPALES
# =====================================

def actualizar_resumen():
    ingresos = sum(
        m["monto"] for m in movimientos
        if m["tipo"] == "Ingreso"
    )

    gastos = sum(
        m["monto"] for m in movimientos
        if m["tipo"] == "Gasto"
    )

    saldo = ingresos - gastos

    etiqueta_ingresos.config(text=f"B/. {ingresos:.2f}")
    etiqueta_gastos.config(text=f"B/. {gastos:.2f}")
    etiqueta_saldo.config(text=f"B/. {saldo:.2f}")


def mostrar_movimientos():
    for elemento in tabla.get_children():
        tabla.delete(elemento)

    for indice, movimiento in enumerate(movimientos):
        tabla.insert(
            "",
            "end",
            iid=str(indice),
            values=(
                movimiento["descripcion"],
                movimiento["tipo"],
                f'B/. {movimiento["monto"]:.2f}'
            ),
            tags=(movimiento["tipo"],)
        )


def registrar_movimiento():
    descripcion = entrada_descripcion.get().strip()
    monto_texto = entrada_monto.get().strip().replace(",", ".")
    tipo = variable_tipo.get()

    if not descripcion:
        messagebox.showwarning(
            "Dato requerido",
            "Escribe una descripcion para el movimiento."
        )
        entrada_descripcion.focus()
        return

    try:
        monto = float(monto_texto)
    except ValueError:
        messagebox.showwarning(
            "Monto incorrecto",
            "Introduce una cantidad numerica valida."
        )
        entrada_monto.focus()
        return

    if not math.isfinite(monto) or monto <= 0:
        messagebox.showwarning(
            "Monto incorrecto",
            "El monto debe ser mayor que cero."
        )
        entrada_monto.focus()
        return

    nuevo_movimiento = {
        "descripcion": descripcion,
        "tipo": tipo,
        "monto": monto
    }

    movimientos.append(nuevo_movimiento)

    try:
        guardar_movimientos()
    except OSError:
        movimientos.pop()
        messagebox.showerror(
            "Error",
            "No se pudo guardar el movimiento."
        )
        return

    mostrar_movimientos()
    actualizar_resumen()

    entrada_descripcion.delete(0, tk.END)
    entrada_monto.delete(0, tk.END)
    entrada_descripcion.focus()

    messagebox.showinfo(
        "Registro exitoso",
        "El movimiento se registro correctamente."
    )


def eliminar_movimiento():
    seleccion = tabla.selection()

    if not seleccion:
        messagebox.showwarning(
            "Aviso",
            "Primero selecciona un movimiento de la tabla."
        )
        return

    confirmar = messagebox.askyesno(
        "Confirmar eliminacion",
        "¿Deseas eliminar el movimiento seleccionado?"
    )

    if not confirmar:
        return

    indice = int(seleccion[0])
    eliminado = movimientos.pop(indice)

    try:
        guardar_movimientos()
    except OSError:
        movimientos.insert(indice, eliminado)
        messagebox.showerror(
            "Error",
            "No se pudo guardar la eliminacion."
        )
        return

    mostrar_movimientos()
    actualizar_resumen()

    messagebox.showinfo(
        "Eliminacion exitosa",
        "El movimiento fue eliminado correctamente."
    )


# =====================================
# VENTANA PRINCIPAL
# =====================================

ventana = tk.Tk()
ventana.title("Control de Gastos")
ventana.geometry("900x720")
ventana.minsize(760, 650)
ventana.configure(bg=COLOR_FONDO)

ventana.grid_columnconfigure(0, weight=1)
ventana.grid_rowconfigure(3, weight=1)


# =====================================
# ENCABEZADO
# =====================================

encabezado = tk.Frame(
    ventana,
    bg=COLOR_AZUL,
    height=95
)
encabezado.grid(row=0, column=0, sticky="ew")
encabezado.grid_propagate(False)

tk.Label(
    encabezado,
    text="CONTROL DE GASTOS",
    font=("Arial", 22, "bold"),
    bg=COLOR_AZUL,
    fg=COLOR_BLANCO
).pack(pady=(18, 3))

tk.Label(
    encabezado,
    text="Organiza tus ingresos y gastos personales",
    font=("Arial", 10),
    bg=COLOR_AZUL,
    fg=COLOR_BLANCO
).pack()


# =====================================
# TARJETAS DE RESUMEN
# =====================================

marco_resumen = tk.Frame(
    ventana,
    bg=COLOR_FONDO
)
marco_resumen.grid(
    row=1,
    column=0,
    sticky="ew",
    padx=20,
    pady=15
)

for columna in range(3):
    marco_resumen.grid_columnconfigure(columna, weight=1)


def crear_tarjeta(columna, titulo, color):
    tarjeta = tk.Frame(
        marco_resumen,
        bg=COLOR_BLANCO,
        highlightbackground="#D8E0E8",
        highlightthickness=1
    )
    tarjeta.grid(
        row=0,
        column=columna,
        sticky="ew",
        padx=7,
        ipady=12
    )

    tk.Label(
        tarjeta,
        text=titulo,
        font=("Arial", 10, "bold"),
        bg=COLOR_BLANCO,
        fg=COLOR_TEXTO
    ).pack(pady=(8, 5))

    etiqueta = tk.Label(
        tarjeta,
        text="B/. 0.00",
        font=("Arial", 17, "bold"),
        bg=COLOR_BLANCO,
        fg=color
    )
    etiqueta.pack(pady=(0, 8))

    return etiqueta


etiqueta_ingresos = crear_tarjeta(
    0, "INGRESOS", COLOR_VERDE
)

etiqueta_gastos = crear_tarjeta(
    1, "GASTOS", COLOR_ROJO
)

etiqueta_saldo = crear_tarjeta(
    2, "SALDO DISPONIBLE", COLOR_AZUL
)


# =====================================
# FORMULARIO
# =====================================

formulario = tk.LabelFrame(
    ventana,
    text=" Registrar movimiento ",
    font=("Arial", 11, "bold"),
    bg=COLOR_BLANCO,
    fg=COLOR_AZUL,
    padx=12,
    pady=12
)
formulario.grid(
    row=2,
    column=0,
    sticky="ew",
    padx=27,
    pady=5
)

formulario.grid_columnconfigure(1, weight=1)

tk.Label(
    formulario,
    text="Descripcion:",
    bg=COLOR_BLANCO,
    font=("Arial", 10)
).grid(row=0, column=0, sticky="w", padx=5, pady=6)

entrada_descripcion = tk.Entry(
    formulario,
    font=("Arial", 10),
    relief="solid",
    bd=1
)
entrada_descripcion.grid(
    row=0,
    column=1,
    sticky="ew",
    padx=5,
    pady=6
)

tk.Label(
    formulario,
    text="Monto (B/.):",
    bg=COLOR_BLANCO,
    font=("Arial", 10)
).grid(row=1, column=0, sticky="w", padx=5, pady=6)

entrada_monto = tk.Entry(
    formulario,
    font=("Arial", 10),
    relief="solid",
    bd=1
)
entrada_monto.grid(
    row=1,
    column=1,
    sticky="ew",
    padx=5,
    pady=6
)

variable_tipo = tk.StringVar(value="Gasto")

tk.Label(
    formulario,
    text="Tipo:",
    bg=COLOR_BLANCO,
    font=("Arial", 10)
).grid(row=0, column=2, padx=5, pady=6)

seleccion_tipo = ttk.Combobox(
    formulario,
    textvariable=variable_tipo,
    values=("Ingreso", "Gasto"),
    state="readonly",
    width=12,
    font=("Arial", 10)
)
seleccion_tipo.grid(
    row=0,
    column=3,
    padx=5,
    pady=6
)

boton_registrar = tk.Button(
    formulario,
    text="REGISTRAR",
    font=("Arial", 10, "bold"),
    bg=COLOR_AZUL,
    fg=COLOR_BLANCO,
    activebackground="#28547F",
    activeforeground=COLOR_BLANCO,
    relief="flat",
    padx=18,
    pady=9,
    cursor="hand2",
    command=registrar_movimiento
)
boton_registrar.grid(
    row=1,
    column=3,
    padx=5,
    pady=6
)


# =====================================
# TABLA DE MOVIMIENTOS
# =====================================

marco_tabla = tk.LabelFrame(
    ventana,
    text=" Historial de movimientos ",
    font=("Arial", 11, "bold"),
    bg=COLOR_BLANCO,
    fg=COLOR_AZUL,
    padx=10,
    pady=10
)
marco_tabla.grid(
    row=3,
    column=0,
    sticky="nsew",
    padx=27,
    pady=10
)

marco_tabla.grid_columnconfigure(0, weight=1)
marco_tabla.grid_rowconfigure(0, weight=1)

columnas = ("descripcion", "tipo", "monto")

tabla = ttk.Treeview(
    marco_tabla,
    columns=columnas,
    show="headings",
    height=10,
    selectmode="browse"
)

tabla.heading("descripcion", text="DESCRIPCION")
tabla.heading("tipo", text="TIPO")
tabla.heading("monto", text="MONTO")

tabla.column("descripcion", width=400, anchor="w")
tabla.column("tipo", width=150, anchor="center")
tabla.column("monto", width=160, anchor="center")

tabla.tag_configure("Ingreso", foreground=COLOR_VERDE)
tabla.tag_configure("Gasto", foreground=COLOR_ROJO)

tabla.grid(
    row=0,
    column=0,
    sticky="nsew"
)

barra = ttk.Scrollbar(
    marco_tabla,
    orient="vertical",
    command=tabla.yview
)
barra.grid(row=0, column=1, sticky="ns")

tabla.configure(yscrollcommand=barra.set)


# =====================================
# BOTON ELIMINAR
# =====================================

marco_acciones = tk.Frame(
    ventana,
    bg=COLOR_FONDO
)
marco_acciones.grid(
    row=4,
    column=0,
    sticky="ew",
    pady=(0, 15)
)

boton_eliminar = tk.Button(
    marco_acciones,
    text="ELIMINAR MOVIMIENTO SELECCIONADO",
    font=("Arial", 10, "bold"),
    bg=COLOR_ROJO,
    fg=COLOR_BLANCO,
    activebackground="#A93232",
    activeforeground=COLOR_BLANCO,
    relief="flat",
    padx=20,
    pady=11,
    cursor="hand2",
    command=eliminar_movimiento
)
boton_eliminar.pack()


# =====================================
# INICIAR APLICACION
# =====================================

cargar_movimientos()
mostrar_movimientos()
actualizar_resumen()

ventana.mainloop()
