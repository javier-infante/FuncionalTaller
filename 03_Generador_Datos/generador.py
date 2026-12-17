import random

def generar_datos(n: int, seed: int = 42) -> list[dict]:
    rng = random.Random(seed)
    materias = ["Programacion Funcional", "Calculo", "Fisica", "Bases de Datos", "Redes"]
    datos = []
    for i in range(1, n + 1):
        datos.append({
            "id": i,
            "estudiante": f"Estudiante_{i}",
            "materia": rng.choice(materias),
            "nota1": round(rng.uniform(0.0, 10.0), 2),
            "nota2": round(rng.uniform(0.0, 10.0), 2),
            "examen": round(rng.uniform(0.0, 10.0), 2),
            "asistencia": round(rng.uniform(50.0, 100.0), 1),
        })
    return datos
