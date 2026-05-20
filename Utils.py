import pandas as pd
from Models import DatosOficio, DatosEstudiante, TablaEstudiantes
import re
from Models import Bancos
from pathlib import Path

def preparar_tabla(df, datos : TablaEstudiantes):
    COLUMNAS_TABLA_ESTUDIANTES = [
    "Apellido1",
    "Apellido2",
    "Nombre",
    "TipoPersona",
    "Identificacion",
    "Carne",
    "Correo",
    "Celular",
    "Banco",
    "Cuenta",
    "Monto",
    "CentroFuncional",
    "ObjetoDeGasto",
    "NumeroDeOficio"
    ]
    
    columnas_df = list(df.columns)

    faltantes = set(COLUMNAS_TABLA_ESTUDIANTES) - set(columnas_df)
    extras = set(columnas_df) - set(COLUMNAS_TABLA_ESTUDIANTES)

    if faltantes:
        raise ValueError(
            f"El archivo no es válido.\nFaltan columnas: {', '.join(faltantes)}"
        )

    if extras:
        raise ValueError(
            f"El archivo no es válido.\nColumnas no reconocidas: {', '.join(extras)}"
        )
    
    for col in COLUMNAS_TABLA_ESTUDIANTES:
        if col == "Monto":
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)
        else:
            df[col] = df[col].astype(str).str.strip()

    datos.Datos = pd.concat([datos.Datos, df], ignore_index=True)
    datos.ordenar_tabla()
    return datos


# =========================
# VALIDACIONES
# =========================
    
def validaciones(data):
    # Validaciones
        if not data["Apellido1"] or not data["Nombre"]:
            raise ValueError("Apellido 1 y Nombre son obligatorios.")

        if not data["TipoPersona"]:
            raise ValueError("Seleccione Tipo de Persona.")

        if data["TipoPersona"] == "Estudiante" and not data["Carne"]:
            raise ValueError("El carné es obligatorio para estudiantes.")

        if not data["Identificacion"]:
            raise ValueError("Identificación obligatoria.")

        if not data["Banco"]:
            raise ValueError("Seleccione un banco.")

        if not validar_cuenta_bancaria(data["Banco"], data["Cuenta"]):
            raise ValueError("Cuenta bancaria inválida.")

        
        if not data["Monto"] or data["Monto"] <= "0":
            raise ValueError("Monto debe ser mayor a 0.")
        
        if not data["CentroFuncional"]:
            raise ValueError("Centro Funcional obligatorio.")
        
        if not data["ObjetoDeGasto"]:
            raise ValueError("Objeto de Gasto obligatorio.")
        
        if not data["NumeroDeOficio"]:
            raise ValueError("Número de Oficio obligatorio.")
        
        return True
        

def validar_cuenta_bancaria(banco, cuenta):
    # BCR y BN son obligatorias; BP es opcional
    if cuenta == '' and banco in (Bancos.BCR.value, Bancos.NACIONAL.value):
        raise ValueError("La cuenta bancaria no puede estar vacía.")

    # BCR siempre requiere IBAN; BP solo si viene con datos
    if banco == Bancos.BCR.value:
        if not re.match(r"^CR\d{20}$", cuenta):
            raise ValueError("Formato IBAN inválido.\nEj: CR37015202001365343401")

    if banco == Bancos.BP.value and cuenta != '':
        if not re.match(r"^CR\d{20}$", cuenta):
            raise ValueError("Formato IBAN inválido.\nEj: CR37015202001365343401")

    if banco == Bancos.NACIONAL.value:
        if not re.match(r"^\d{3}-\d{2}-\d{3}-\d{6}-\d$", cuenta):
            raise ValueError("Formato Banco Nacional inválido.\nEj: 200-01-000-546756-0")

    return True

import re

def normalizar_cuenta_bancaria(banco, cuenta):
    cuenta = str(cuenta).strip()
    cuenta = cuenta.replace(" ", "").upper()

    if cuenta == "":
        return ""

    # Banco Nacional → siempre formato con guiones
    if banco == Bancos.NACIONAL.value:
        solo_numeros = cuenta.replace("-", "")

        if not solo_numeros.isdigit():
            raise ValueError("Cuenta bancaria contiene caracteres inválidos.")

        return f"{solo_numeros[:3]}-{solo_numeros[3:5]}-{solo_numeros[5:8]}-{solo_numeros[8:14]}-{solo_numeros[14:]}"

    # IBAN → solo limpiar espacios
    elif banco in (Bancos.BCR.value, Bancos.BP.value):
        return cuenta
    

def get_desktop_path():
    desktop = Path.home() / "Desktop"
    if desktop.exists():
        return desktop

    escritorio = Path.home() / "Escritorio"
    if escritorio.exists():
        return escritorio

    return Path.home()
