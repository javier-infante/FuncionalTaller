def procesar_imperativo(registros: list[dict], nota_aprobacion: float = 7.0, asistencia_min: float = 70.0) -> dict:
    if not registros:
        return {
            "total_registros": 0,
            "aprobados": 0,
            "reprobados": 0,
            "promedio_general": 0.0,
            "mejor_nota": 0.0,
            "clasificacion": {"Sobresaliente": 0, "Bueno": 0, "Regular": 0, "Insuficiente": 0}
        }

    aprobados = 0
    reprobados = 0
    suma_promedios = 0.0
    mejor_nota = -1.0
    clasificacion = {"Sobresaliente": 0, "Bueno": 0, "Regular": 0, "Insuficiente": 0}

    for r in registros:
        # Regla de negocio: nota1 (30%) + nota2 (30%) + examen (40%)
        promedio = round(r["nota1"] * 0.3 + r["nota2"] * 0.3 + r["examen"] * 0.4, 2)
        suma_promedios += promedio

        if promedio > mejor_nota:
            mejor_nota = promedio

        if promedio >= 9.0:
            clasificacion["Sobresaliente"] += 1
        elif promedio >= 8.0:
            clasificacion["Bueno"] += 1
        elif promedio >= 7.0:
            clasificacion["Regular"] += 1
        else:
            clasificacion["Insuficiente"] += 1

        if promedio >= nota_aprobacion and r["asistencia"] >= asistencia_min:
            aprobados += 1
        else:
            reprobados += 1

    total = len(registros)
    return {
        "total_registros": total,
        "aprobados": aprobados,
        "reprobados": reprobados,
        "promedio_general": round(suma_promedios / total, 4),
        "mejor_nota": mejor_nota,
        "clasificacion": clasificacion
    }
