from functools import reduce
from typing import Callable, Iterable, Iterator

# 1. Funciones puras (reglas de negocio)
def calcular_promedio(reg: dict) -> float:
    return round(reg["nota1"] * 0.3 + reg["nota2"] * 0.3 + reg["examen"] * 0.4, 2)

def clasificar_nota(promedio: float) -> str:
    if promedio >= 9.0:
        return "Sobresaliente"
    if promedio >= 8.0:
        return "Bueno"
    if promedio >= 7.0:
        return "Regular"
    return "Insuficiente"

def enriquecer_registro(reg: dict) -> dict:
    # 2. Inmutabilidad: retorna un nuevo diccionario sin mutar el original
    prom = calcular_promedio(reg)
    return {**reg, "promedio": prom, "categoria": clasificar_nota(prom)}

# 3. Closure para validar criterios configurables de aprobacion
def crear_criterio_aprobacion(nota_min: float = 7.0, asistencia_min: float = 70.0) -> Callable[[dict], bool]:
    def esta_aprobado(reg: dict) -> bool:
        return reg["promedio"] >= nota_min and reg["asistencia"] >= asistencia_min
    return esta_aprobado

# 4. Funcion de Orden Superior (HOF) y Composicion
def componer(*funciones: Callable) -> Callable:
    return reduce(lambda f, g: lambda x: f(g(x)), funciones)

def aplicar_regla(fn: Callable, registros: Iterable[dict]) -> Iterator[dict]:
    return map(fn, registros)

# 5. Generador (evaluacion perezosa)
def flujo_perezoso(registros: Iterable[dict]) -> Iterator[dict]:
    for r in registros:
        yield enriquecer_registro(r)

def _reductor_estadisticas(acc: dict, reg: dict, criterio: Callable[[dict], bool]) -> dict:
    cat = reg["categoria"]
    nueva_clas = {**acc["clasificacion"], cat: acc["clasificacion"][cat] + 1}
    aprobado = criterio(reg)
    return {
        "total_registros": acc["total_registros"] + 1,
        "aprobados": acc["aprobados"] + (1 if aprobado else 0),
        "reprobados": acc["reprobados"] + (0 if aprobado else 1),
        "suma_promedios": acc["suma_promedios"] + reg["promedio"],
        "mejor_nota": reg["promedio"] if reg["promedio"] > acc["mejor_nota"] else acc["mejor_nota"],
        "clasificacion": nueva_clas,
    }

def _formatear_salida(acc: dict) -> dict:
    total = acc["total_registros"]
    if total == 0:
        return {
            "total_registros": 0,
            "aprobados": 0,
            "reprobados": 0,
            "promedio_general": 0.0,
            "mejor_nota": 0.0,
            "clasificacion": {"Sobresaliente": 0, "Bueno": 0, "Regular": 0, "Insuficiente": 0}
        }
    return {
        "total_registros": total,
        "aprobados": acc["aprobados"],
        "reprobados": acc["reprobados"],
        "promedio_general": round(acc["suma_promedios"] / total, 4),
        "mejor_nota": acc["mejor_nota"],
        "clasificacion": acc["clasificacion"],
    }

def _acumulador_inicial() -> dict:
    return {
        "total_registros": 0,
        "aprobados": 0,
        "reprobados": 0,
        "suma_promedios": 0.0,
        "mejor_nota": -1.0,
        "clasificacion": {"Sobresaliente": 0, "Bueno": 0, "Regular": 0, "Insuficiente": 0},
    }

# Evaluacion PEREZOSA (usa generadores + reduce)
def procesar_funcional(registros: Iterable[dict], nota_aprobacion: float = 7.0, asistencia_min: float = 70.0) -> dict:
    criterio = crear_criterio_aprobacion(nota_aprobacion, asistencia_min)
    pipeline = componer(
        _formatear_salida,
        lambda it: reduce(lambda acc, r: _reductor_estadisticas(acc, r, criterio), it, _acumulador_inicial()),
        flujo_perezoso
    )
    return pipeline(registros)

# Evaluacion INMEDIATA (materializa listas intermedias con list/map/filter)
def procesar_funcional_inmediato(registros: list[dict], nota_aprobacion: float = 7.0, asistencia_min: float = 70.0) -> dict:
    criterio = crear_criterio_aprobacion(nota_aprobacion, asistencia_min)
    enriquecidos = list(map(enriquecer_registro, registros))
    aprobados_lista = list(filter(criterio, enriquecidos))
    if not enriquecidos:
        return _formatear_salida(_acumulador_inicial())
    suma = reduce(lambda acc, r: acc + r["promedio"], enriquecidos, 0.0)
    mejor = reduce(lambda m, r: r["promedio"] if r["promedio"] > m else m, enriquecidos, -1.0)
    clasificacion = {"Sobresaliente": 0, "Bueno": 0, "Regular": 0, "Insuficiente": 0}
    for r in enriquecidos:
        clasificacion[r["categoria"]] += 1
    total = len(enriquecidos)
    return {
        "total_registros": total,
        "aprobados": len(aprobados_lista),
        "reprobados": total - len(aprobados_lista),
        "promedio_general": round(suma / total, 4),
        "mejor_nota": mejor,
        "clasificacion": clasificacion,
    }
