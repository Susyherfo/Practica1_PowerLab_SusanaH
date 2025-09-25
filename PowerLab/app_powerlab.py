# Laboratorio_Clase#1_Gestión_de_Gimnasios_"PowerLab"

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
from datetime import date
import math

# ---------- Utilidades ----------
def calcular_imc(peso: float, estatura: float) -> float:
    if estatura <= 0:
        raise ValueError("Estatura debe ser > 0 (en metros).")
    return round(peso / (estatura ** 2), 2)

def clasificar_imc(imc: float) -> str:
    if imc < 16.0:
        return "Delgadez severa"
    elif imc < 17.0:
        return "Delgadez moderada"
    elif imc < 18.5:
        return "Delgadez leve"
    elif imc < 25.0:
        return "Normal"
    elif imc < 30.0:
        return "Pre-obesidad"
    elif imc < 35.0:
        return "Obesidad leve"
    elif imc < 40.0:
        return "Obesidad media"
    else:
        return "Obesidad mórbida"

def calcular_proteinas(peso: float, sexo: str, hace_ejercicio: bool) -> Tuple[float, float]:
    sexo = sexo.lower()
    if not hace_ejercicio:
        g = round(0.8 * peso, 2)
        return (g, g)
    if sexo.startswith('m'):  # masculino
        return (round(1.7 * peso, 2), round(2.5 * peso, 2))
    else:  # femenino
        return (round(1.6 * peso, 2), round(1.8 * peso, 2))

def calcular_vasos_agua(peso: float) -> int:
    if peso <= 0:
        return 0
    return math.ceil(peso / 7.0)

# ---------- Clases ----------
@dataclass
class Medicion:
    fecha: date
    peso: float
    estatura: float
    porcentaje_grasa: Optional[float] = None
    porcentaje_musculo: Optional[float] = None
    edad_metabolica: Optional[int] = None
    grasa_visceral: Optional[float] = None
    medidas: Dict[str, float] = field(default_factory=dict)
    imc: float = field(init=False)

    def __post_init__(self):
        self.imc = calcular_imc(self.peso, self.estatura)

    def resumen(self) -> str:
        cls = clasificar_imc(self.imc)
        return f"Fecha: {self.fecha} | Peso: {self.peso} kg | Estatura: {self.estatura} m | IMC: {self.imc} ({cls})"

@dataclass
class Ejercicio:
    nombre: str
    area: str
    descripcion: Optional[str] = None

@dataclass
class Rutina:
    ejercicios_por_area: Dict[str, List[Ejercicio]] = field(default_factory=lambda: {
        "pecho_triceps": [], "biceps": [], "piernas": [], "espalda": []
    })

@dataclass
class Instructor:
    cedula: str
    nombre: str
    telefono: Optional[str] = None
    correo: Optional[str] = None
    fecha_nac: Optional[date] = None
    especialidades: List[str] = field(default_factory=list)
    clientes_asignados: List["Cliente"] = field(default_factory=list)

    def asignar_cliente(self, cliente: "Cliente"):
        if cliente not in self.clientes_asignados:
            self.clientes_asignados.append(cliente)

@dataclass
class Cliente:
    cedula: str
    nombre: str
    telefono: Optional[str]
    correo: Optional[str]
    fecha_nac: Optional[date]
    sexo: str
    fecha_inscripcion: Optional[date]
    instructor: Optional[Instructor] = None
    mediciones: List[Medicion] = field(default_factory=list)
    rutina_actual: Optional[Rutina] = None
    clases_inscritas: List["ClaseGrupal"] = field(default_factory=list)

    MAX_MEDICIONES = 10
    MAX_CLASES = 3

    def agregar_medicion(self, medicion: Medicion) -> bool:
        if len(self.mediciones) >= Cliente.MAX_MEDICIONES:
            return False
        self.mediciones.append(medicion)
        return True

    def calcular_recomendaciones(self, hace_ejercicio: bool = False) -> Dict[str, object]:
        if not self.mediciones:
            raise ValueError("El cliente no tiene mediciones.")
        ultima = self.mediciones[-1]
        imc = ultima.imc
        clasificacion = clasificar_imc(imc)
        proteinas = calcular_proteinas(ultima.peso, self.sexo, hace_ejercicio)
        vasos = calcular_vasos_agua(ultima.peso)
        return {
            "imc": imc,
            "clasificacion": clasificacion,
            "proteinas_g_min": proteinas[0],
            "proteinas_g_max": proteinas[1],
            "vasos_agua_250ml": vasos
        }

    def matricular_clase(self, clase: "ClaseGrupal") -> Tuple[bool, str]:
        if clase in self.clases_inscritas:
            return (False, "Ya inscrito en esta clase.")
        if len(self.clases_inscritas) >= Cliente.MAX_CLASES:
            return (False, f"Máximo {Cliente.MAX_CLASES} clases alcanzado.")
        ok, msg = clase.inscribir_cliente(self)
        if ok:
            self.clases_inscritas.append(clase)
        return (ok, msg)

@dataclass
class ClaseGrupal:
    codigo: str
    especialidad: str
    capacidad: int
    salon: str
    instructor: Instructor
    horario: str
    inscritos: List[Cliente] = field(default_factory=list)

    def inscribir_cliente(self, cliente: Cliente) -> Tuple[bool, str]:
        if cliente in self.inscritos:
            return (False, "Cliente ya inscrito.")
        if len(self.inscritos) >= self.capacidad:
            return (False, "Clase llena.")
        self.inscritos.append(cliente)
        return (True, "Inscripción exitosa.")

@dataclass
class Sucursal:
    codigo: str
    provincia: str
    canton: str
    correo: str
    telefono: str
    instructores: List[Instructor] = field(default_factory=list)
    clientes: List[Cliente] = field(default_factory=list)
    ejercicios: List[Ejercicio] = field(default_factory=list)
    clases_grupales: List[ClaseGrupal] = field(default_factory=list)

    MAX_CLASES = 8

    def agregar_instructor(self, instr: Instructor):
        if instr not in self.instructores:
            self.instructores.append(instr)

    def agregar_cliente(self, cliente: Cliente):
        if cliente not in self.clientes:
            self.clientes.append(cliente)
            if cliente.instructor:
                cliente.instructor.asignar_cliente(cliente)

    def agregar_ejercicio(self, ejercicio: Ejercicio):
        self.ejercicios.append(ejercicio)

    def crear_clase_grupal(self, clase: ClaseGrupal) -> Tuple[bool, str]:
        if len(self.clases_grupales) >= Sucursal.MAX_CLASES:
            return (False, f"No se pueden añadir más de {Sucursal.MAX_CLASES} clases.")
        self.clases_grupales.append(clase)
        return (True, "Clase creada correctamente.")

class Sistema:
    MAX_SUCURSALES = 30

    def __init__(self):
        self.sucursales: List[Sucursal] = []

    def agregar_sucursal(self, suc: Sucursal) -> Tuple[bool, str]:
        if len(self.sucursales) >= Sistema.MAX_SUCURSALES:
            return (False, f"No puede haber más de {Sistema.MAX_SUCURSALES} sucursales.")
        self.sucursales.append(suc)
        return (True, "Sucursal añadida.")

    def buscar_sucursal_por_codigo(self, codigo: str) -> Optional[Sucursal]:
        for s in self.sucursales:
            if s.codigo == codigo:
                return s
        return None
