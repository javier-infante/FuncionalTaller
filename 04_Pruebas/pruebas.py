import copy
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from importlib import import_module

procesar_imperativo = import_module("01_Imperativo.imperativo").procesar_imperativo
procesar_funcional = import_module("02_Funcional.funcional").procesar_funcional
procesar_funcional_inmediato = import_module("02_Funcional.funcional").procesar_funcional_inmediato

def ejecutar_pruebas():
    casos = [
        ("Caso 1: Coleccion vacia", []),
        ("Caso 2: Unico registro aprobado", [
            {"id": 1, "estudiante": "Ana", "materia": "Calculo", "nota1": 8.0, "nota2": 8.0, "examen": 8.0, "asistencia": 90.0}
        ]),
        ("Caso 3: Valores limite exactos (7.0 y 70%)", [
            {"id": 1, "estudiante": "Luis", "materia": "Fisica", "nota1": 7.0, "nota2": 7.0, "examen": 7.0, "asistencia": 70.0},
            {"id": 2, "estudiante": "Eva", "materia": "Fisica", "nota1": 6.99, "nota2": 7.0, "examen": 7.0, "asistencia": 70.0}
        ]),
        ("Caso 4: Nota alta pero reprobado por asistencia", [
            {"id": 1, "estudiante": "Carlos", "materia": "Redes", "nota1": 10.0, "nota2": 10.0, "examen": 10.0, "asistencia": 65.0}
        ]),
        ("Caso 5: Grupo mixto (todas las categorias)", [
            {"id": 1, "estudiante": "E1", "materia": "BD", "nota1": 9.5, "nota2": 9.0, "examen": 9.2, "asistencia": 95.0},
            {"id": 2, "estudiante": "E2", "materia": "BD", "nota1": 8.0, "nota2": 8.5, "examen": 8.2, "asistencia": 80.0},
            {"id": 3, "estudiante": "E3", "materia": "BD", "nota1": 7.0, "nota2": 7.2, "examen": 7.5, "asistencia": 75.0},
            {"id": 4, "estudiante": "E4", "materia": "BD", "nota1": 5.0, "nota2": 4.5, "examen": 6.0, "asistencia": 85.0}
        ]),
    ]

    print("=== VALIDACION DE RESULTADOS ===")
    for nombre, datos in casos:
        copia_original = copy.deepcopy(datos)
        r_imp = procesar_imperativo(datos)
        r_fun = procesar_funcional(datos)
        r_inm = procesar_funcional_inmediato(datos)

        assert r_imp == r_fun == r_inm, f"Fallo equivalencia en {nombre}:\nIMP={r_imp}\nFUN={r_fun}\nINM={r_inm}"
        assert datos == copia_original, f"Fallo inmutabilidad en {nombre}: los datos fueron modificados"
        print(f"[OK] {nombre} -> Equivalente e inmutable | Aprobados: {r_fun['aprobados']}, Reprobados: {r_fun['reprobados']}, Prom: {r_fun['promedio_general']}")

    print("Todas las pruebas pasaron correctamente.")

if __name__ == "__main__":
    ejecutar_pruebas()
