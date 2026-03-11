import csv
import sys
import os

def cargar_csv(ruta: str) -> dict:
    if not os.path.exists(ruta):
        print(f"\n  ERROR: No se encontro el archivo '{ruta}'.")
        print(f"  Asegurese de que este en la misma carpeta que este archivo.\n")
        sys.exit(1)

    acciones = {}

    with open(ruta, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        simbolos = [col for col in reader.fieldnames if col.lower() != "dia"]

        if not simbolos:
            print("\n  ERROR: No se encontraron columnas de acciones en el CSV.\n")
            sys.exit(1)

        for s in simbolos:
            acciones[s] = []

        for fila in reader:
            for s in simbolos:
                try:
                    acciones[s].append(float(fila[s]))
                except (ValueError, KeyError):
                    print(f"\n  ERROR leyendo '{s}' en fila: {dict(fila)}\n")
                    sys.exit(1)

    for s, precios in acciones.items():
        if not precios:
            print(f"\n La accion '{s}' no tiene datos.\n")
            sys.exit(1)

    return acciones

def dyv_intervalos(precios: list, inicio: int, fin: int, tam_base: int = 7) -> dict:
    longitud = fin - inicio
    if longitud <= tam_base:
        segmento  = precios[inicio:fin]
        suma      = sum(segmento)
        promedio  = round(suma / longitud, 2)

        intervalo = {
            "dia_inicio": inicio + 1,       
            "dia_fin":    fin,
            "promedio":   promedio,
            "precio_min": round(min(segmento), 2),
            "precio_max": round(max(segmento), 2),
            "n_dias":     longitud,
        }

        return {
            "suma_precios": suma,
            "total_dias":   longitud,
            "promedio":     promedio,
            "intervalos":   [intervalo],
            "mejor_compra": intervalo,   
            "mejor_venta":  intervalo,
        }
        
    mid = (inicio + fin) // 2
    izq = dyv_intervalos(precios, inicio, mid, tam_base)  
    der = dyv_intervalos(precios, mid,    fin, tam_base)   
    suma_total  = izq["suma_precios"] + der["suma_precios"]
    dias_total  = izq["total_dias"]   + der["total_dias"]
    prom_total  = round(suma_total / dias_total, 2)
    todos_intervalos = izq["intervalos"] + der["intervalos"]

    mejor_compra = (
        izq["mejor_compra"]
        if izq["mejor_compra"]["promedio"] <= der["mejor_compra"]["promedio"]
        else der["mejor_compra"]
    )
    
    mejor_venta = _elegir_mejor_venta(mejor_compra, izq, der)
    return {
        "suma_precios": suma_total,
        "total_dias":   dias_total,
        "promedio":     prom_total,
        "intervalos":   todos_intervalos,
        "mejor_compra": mejor_compra,
        "mejor_venta":  mejor_venta,
    }

def _elegir_mejor_venta(mejor_compra: dict, izq: dict, der: dict) -> dict:
    dia_limite = mejor_compra["dia_fin"]
    candidatos = [
        iv for iv in (izq["intervalos"] + der["intervalos"])
        if iv["dia_inicio"] > dia_limite
    ]

    if not candidatos:
        todos = izq["intervalos"] + der["intervalos"]
        return max(todos, key=lambda iv: iv["promedio"])

    return max(candidatos, key=lambda iv: iv["promedio"])

def analizar_accion(simbolo: str, precios: list) -> dict:
    n = len(precios)
    resultado_dyv = dyv_intervalos(precios, 0, n, tam_base=7)
    intervalos = resultado_dyv["intervalos"]
    for i, iv in enumerate(intervalos):
        iv["intervalo"] = i + 1

    mejor_compra = resultado_dyv["mejor_compra"]
    mejor_venta  = resultado_dyv["mejor_venta"]

    ganancia_abs = round(mejor_venta["promedio"] - mejor_compra["promedio"], 2)
    ganancia_pct = round((ganancia_abs / mejor_compra["promedio"]) * 100, 2)
    return {
        "simbolo":          simbolo,
        "total_dias":       n,
        "promedio_general": resultado_dyv["promedio"],
        "intervalos":       intervalos,
        "mejor_compra":     mejor_compra,
        "mejor_venta":      mejor_venta,
        "ganancia_abs":     ganancia_abs,
        "ganancia_pct":     ganancia_pct,
    }

def imprimir_encabezado():
    print("  COMPRA / VENTA DE ACCIONES")

def imprimir_catalogo(acciones: dict):
    print("  Acciones disponibles:")
    print(f"  {'SIMBOLO':<10} {'DIAS':>6}  {'PRECIO DIA 1':>13}  {'PRECIO ULTIMO':>13}")
    for s, p in acciones.items():
        print(f"  {s:<10} {len(p):>6}  ${p[0]:>12.2f}  ${p[-1]:>12.2f}")

def imprimir_resultado(res: dict):
    comp = res["mejor_compra"]
    vent = res["mejor_venta"]
    pg   = res["promedio_general"]
    print(f"{res['simbolo']}  — "
          f"({len(res['intervalos'])} intervalos de 7 dias)")

    print(f"\n  Promedio general ({res['total_dias']} dias)  : ${pg:.2f}")
    print(" MEJOR MOMENTO PARA COMPRAR")
    dif_c = round(comp["promedio"] - pg, 2)
    print(f"  Intervalo #{comp.get('intervalo','?'):>2}    "
          f"Dias {comp['dia_inicio']:>3} - {comp['dia_fin']:>3}   ")
    print(f"  Promedio del intervalo : ${comp['promedio']:.2f}  ")
    print(f" COMPRAR entre el dia {comp['dia_inicio'] }" 
          f" y el dia {comp['dia_fin']}")

    print("MEJOR MOMENTO PARA VENDER")
    dif_v = round(vent["promedio"] - pg, 2)
    print(f"  Intervalo #{vent.get('intervalo','?'):>2}  "
          f"Dias {vent['dia_inicio']:>3} - {vent['dia_fin']:>3}   ")
    print(f"  Promedio del intervalo : ${vent['promedio']:.2f}  ")
    print(f" VENDER entre el dia {vent['dia_inicio']} "
          f" y el dia {vent['dia_fin']} ")
    
def main():
    RUTA_CSV = "acciones.csv"
    imprimir_encabezado()
    acciones = cargar_csv(RUTA_CSV)

    while True:
        imprimir_catalogo(acciones)
        simbolo = input("  Ingrese el simbolo de la accion ").strip().upper()

        if simbolo == "SALIR":
            print("\n Saliendi...\n")
            break

        if simbolo not in acciones:
            print(f"\n '{simbolo}' no encontrado.")
            print(f"  Acciones: {', '.join(acciones.keys())}\n")
            continue

        resultado = analizar_accion(simbolo, acciones[simbolo])
        imprimir_resultado(resultado)

        
        if input("  Analizar otra accion?  S=si | N=no").strip().upper() == "S":
            print()

if __name__ == "__main__":
    main()