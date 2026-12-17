import csv
import os
import platform
import sys
import time
import tracemalloc
from importlib import import_module
import matplotlib.pyplot as plt
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
generar_datos = import_module("03_Generador_Datos.generador").generar_datos
procesar_imperativo = import_module("01_Imperativo.imperativo").procesar_imperativo
procesar_funcional = import_module("02_Funcional.funcional").procesar_funcional
procesar_funcional_inmediato = import_module("02_Funcional.funcional").procesar_funcional_inmediato

VOLUMENES = [100, 1_000, 10_000, 100_000, 1_000_000]
REPETICIONES = 3

def medir_tiempo_promedio(fn, datos):
    tiempos = []
    resultado = None
    for _ in range(REPETICIONES):
        t0 = time.perf_counter()
        resultado = fn(datos)
        t1 = time.perf_counter()
        tiempos.append((t1 - t0) * 1000.0)
    return round(sum(tiempos) / len(tiempos), 4), resultado

def medir_memoria_pico(fn, datos):
    tracemalloc.start()
    fn(datos)
    _, pico = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return round(pico / (1024 * 1024), 4)

def ejecutar_experimentos():
    os.makedirs("06_Resultados/Graficos", exist_ok=True)
    filas = []

    print("=== EJECUTANDO EXPERIMENTOS (100 a 1.000.000) ===")
    for n in VOLUMENES:
        datos = generar_datos(n, seed=42)
        t_imp, r_imp = medir_tiempo_promedio(procesar_imperativo, datos)
        t_fun, r_fun = medir_tiempo_promedio(procesar_funcional, datos)
        m_imp = medir_memoria_pico(procesar_imperativo, datos)
        m_fun = medir_memoria_pico(procesar_funcional, datos)
        eq = "Si" if r_imp == r_fun else "No"

        filas.append({
            "registros": n,
            "t_imp_ms": t_imp,
            "t_fun_ms": t_fun,
            "m_imp_mb": m_imp,
            "m_fun_mb": m_fun,
            "equivalencia": eq
        })
        print(f"N={n:>9} | IMP: {t_imp:>9.4f} ms ({m_imp:.4f} MB) | FUN: {t_fun:>9.4f} ms ({m_fun:.4f} MB) | Eq: {eq}")

    with open("06_Resultados/Mediciones.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=filas[0].keys())
        writer.writeheader()
        writer.writerows(filas)

    # Experimento complementario: Evaluacion Inmediata vs Perezosa (500.000 registros)
    n_comp = 500_000
    datos_comp = generar_datos(n_comp, seed=42)
    t_inm, r_inm = medir_tiempo_promedio(procesar_funcional_inmediato, datos_comp)
    t_per, r_per = medir_tiempo_promedio(procesar_funcional, datos_comp)
    m_inm = medir_memoria_pico(procesar_funcional_inmediato, datos_comp)
    m_per = medir_memoria_pico(procesar_funcional, datos_comp)
    eq_comp = "Si" if r_inm == r_per else "No"
    print(f"\n=== COMPLEMENTARIO (N={n_comp}) ===")
    print(f"Inmediata: {t_inm:.4f} ms ({m_inm:.4f} MB) | Perezosa: {t_per:.4f} ms ({m_per:.4f} MB) | Eq: {eq_comp}")

    # Graficos
    xs = [f["registros"] for f in filas]
    plt.figure(figsize=(8, 5))
    plt.plot(xs, [f["t_imp_ms"] for f in filas], marker="o", label="Imperativo")
    plt.plot(xs, [f["t_fun_ms"] for f in filas], marker="s", label="Funcional (perezoso)")
    plt.xscale("log")
    plt.xlabel("Cantidad de registros (escala log)")
    plt.ylabel("Tiempo promedio (ms)")
    plt.title("Tiempo de ejecucion vs. Cantidad de registros")
    plt.legend()
    plt.grid(True, which="both", linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig("06_Resultados/Graficos/tiempo_comparativo.png")
    plt.close()

    plt.figure(figsize=(8, 5))
    plt.plot(xs, [f["m_imp_mb"] for f in filas], marker="o", label="Imperativo")
    plt.plot(xs, [f["m_fun_mb"] for f in filas], marker="s", label="Funcional (perezoso)")
    plt.xscale("log")
    plt.xlabel("Cantidad de registros (escala log)")
    plt.ylabel("Memoria pico (MB)")
    plt.title("Consumo de memoria vs. Cantidad de registros")
    plt.legend()
    plt.grid(True, which="both", linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig("06_Resultados/Graficos/memoria_comparativa.png")
    plt.close()

    # Generar Informe WORD (.docx) editable
    doc = Document()

    titulo = doc.add_heading("Informe: Del Código Imperativo al Código Funcional", level=0)
    titulo.alignment = WD_ALIGN_PARAGRAPH.CENTER

    sub = doc.add_paragraph("Opción B: Gestión de Calificaciones | Lenguaje: Python")
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph("Estudiante: [Colocar apellidos y nombres]").alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_heading("1. Entorno de Experimentación", level=1)
    doc.add_paragraph(
        f"Sistema Operativo: {platform.system()} {platform.release()}\n"
        f"Versión de Python: {platform.python_version()}\n"
        f"Semilla fija: 42 | Repeticiones por escenario: {REPETICIONES}\n"
        "Herramientas de medición: time.perf_counter() para tiempo y tracemalloc para memoria pico."
    )

    doc.add_heading("2. Resultados Experimentales", level=1)
    tabla = doc.add_table(rows=1, cols=6)
    tabla.style = "Light Grid Accent 1"
    encabezados = ["Registros", "Imp. Tiempo (ms)", "Fun. Tiempo (ms)", "Imp. Mem (MB)", "Fun. Mem (MB)", "Equivalencia"]
    for i, text in enumerate(encabezados):
        tabla.rows[0].cells[i].text = text

    for f in filas:
        row = tabla.add_row().cells
        row[0].text = str(f["registros"])
        row[1].text = str(f["t_imp_ms"])
        row[2].text = str(f["t_fun_ms"])
        row[3].text = str(f["m_imp_mb"])
        row[4].text = str(f["m_fun_mb"])
        row[5].text = f["equivalencia"]

    doc.add_heading("3. Evaluación Inmediata vs. Perezosa (500.000 registros)", level=1)
    doc.add_paragraph(
        f"Estrategia A (Evaluación Inmediata): {t_inm} ms | {m_inm} MB pico\n"
        f"Estrategia B (Evaluación Perezosa - generadores): {t_per} ms | {m_per} MB pico\n"
        f"Equivalencia de resultados: {eq_comp}"
    )

    doc.add_heading("4. Gráficos Comparativos", level=1)
    doc.add_paragraph("Tiempo de ejecución frente a cantidad de registros:")
    doc.add_picture("06_Resultados/Graficos/tiempo_comparativo.png", width=Inches(6.0))
    doc.add_paragraph("Consumo de memoria frente a cantidad de registros:")
    doc.add_picture("06_Resultados/Graficos/memoria_comparativa.png", width=Inches(6.0))

    doc.add_page_break()
    doc.add_heading("5. Análisis y Reflexión Individual", level=1)
    reflexiones = [
        ("1. ¿Qué diferencias identificó entre la implementación imperativa y la funcional?",
         "El enfoque imperativo muta acumuladores dentro de un ciclo for, mientras el funcional compone funciones puras, closures y generadores sin mutar la entrada."),
        ("2. ¿Cuál presentó mejores tiempos de ejecución y bajo qué condiciones?",
         "La versión imperativa suele ser más rápida en Python por tener menos overhead de llamadas a funciones y creación de diccionarios intermedios."),
        ("3. ¿Qué diferencias observó respecto al consumo de memoria?",
         "Tanto la versión imperativa como la funcional perezosa mantienen un consumo de memoria casi constante al no materializar listas intermedias."),
        ("4. ¿Cómo contribuye la inmutabilidad a reducir posibles errores?",
         "Evita efectos secundarios accidentales sobre los datos originales, facilitando pruebas deterministas y depuración."),
        ("5. ¿Qué ventajas obtuvo mediante la utilización de funciones puras?",
         "Las reglas de negocio (promedio y clasificación) pueden probarse de forma aislada y reutilizarse sin depender del estado global."),
        ("6. ¿Qué problema resolvió mediante el uso de closures?",
         "Permitieron encapsular los umbrales de nota mínima y asistencia en una función de criterio configurable."),
        ("7. ¿Qué diferencias encontró entre la evaluación inmediata y la evaluación perezosa?",
         "La evaluación inmediata dispara el consumo de RAM al crear listas intermedias; los generadores procesan un registro a la vez."),
        ("8. ¿Cuál implementación considera más fácil de mantener y por qué?",
         "La funcional es más modular para extender reglas de negocio; la imperativa es directa para lectura rápida."),
        ("9. ¿En qué escenarios profesionales utilizaría programación funcional?",
         "Pipelines de datos, transformaciones ETL, procesamiento concurrente y cálculo de reglas de negocio."),
        ("10. ¿Considera conveniente combinar ambos paradigmas dentro de un mismo proyecto? Justifique su respuesta.",
         "Sí es conveniente: núcleo funcional puro para reglas y lógica, y capa imperativa para entrada/salida y rendimiento crítico.")
    ]
    for pregunta, respuesta in reflexiones:
        p = doc.add_paragraph()
        run_q = p.add_run(pregunta + "\n")
        run_q.bold = True
        p.add_run(respuesta)

    doc.save("07_Informe.docx")
    print("\nListo! Se generaron CSV, graficos y 07_Informe.docx")

if __name__ == "__main__":
    ejecutar_experimentos()
