from enum import Enum

import pandas as pd
import pandas as pd


class DatosOficio:
    def __init__(self):
        self.CentroFuncional = ""
        self.ObjetoDeGasto = ""
        self.NumeroDeOficio = ""

    def to_dict(self):
        return {
            "CentroFuncional": self.CentroFuncional,
            "ObjetoDeGasto": self.ObjetoDeGasto,
            "NumeroDeOficio": self.NumeroDeOficio
        }


class DatosEstudiante:
    def __init__(self):
        self.Apellido1 = ""
        self.Apellido2 = ""
        self.Nombre = ""
        self.TipoPersona = ""
        self.Identificacion = ""
        self.Carne = ""
        self.Correo = ""
        self.Celular = ""
        self.Banco = ""
        self.Cuenta = ""
        self.Monto = 0.0

        # Datos del oficio incluidos
        self.CentroFuncional = ""
        self.ObjetoDeGasto = ""
        self.NumeroDeOficio = ""

    def to_dict(self):
        return {
            "Apellido1": self.Apellido1,
            "Apellido2": self.Apellido2,
            "Nombre": self.Nombre,
            "TipoPersona": self.TipoPersona,
            "Identificacion": self.Identificacion,
            "Carne": self.Carne,
            "Correo": self.Correo,
            "Celular": self.Celular,
            "Banco": self.Banco,
            "Cuenta": self.Cuenta,
            "Monto": float(self.Monto) if self.Monto else 0.0,
            "CentroFuncional": self.CentroFuncional,
            "ObjetoDeGasto": self.ObjetoDeGasto,
            "NumeroDeOficio": self.NumeroDeOficio
        }


class TablaEstudiantes:
    def __init__(self):
        self.Datos = pd.DataFrame(columns=[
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
        ])

    def agregar(self, estudiante: DatosEstudiante):

        data = estudiante.to_dict()

        for key in data:
            if key == "Monto":
                data[key] = float(data[key]) if data[key] != "" else 0.0
            else:
                data[key] = str(data[key]).strip()

        # Insertar en DataFrame
        self.Datos = pd.concat(
            [self.Datos, pd.DataFrame([data])],
            ignore_index=True
        )

    def validar_duplicado(self, estudiante: DatosEstudiante):
        # Validar por Identificación o Carné
        if estudiante.Identificacion:
            if estudiante.Identificacion in self.Datos["Identificacion"].values:
                return True
        if estudiante.Carne:
            if estudiante.Carne in self.Datos["Carne"].values:
                return True
        return False
    
    def ordenar_tabla(self):
        self.Datos.sort_values(by=["CentroFuncional", "Banco"], inplace=True)
        self.Datos.reset_index(drop=True, inplace=True)


class TipoPersona(Enum):
    ESTUDIANTE = "Estudiante"
    FUNCIONARIO = "Funcionario"


class Bancos(Enum):
    BCR = "Banco de Costa Rica"
    NACIONAL = "Banco Nacional"
    BP = "Banco Popular"
    OTRO = "Otro"
