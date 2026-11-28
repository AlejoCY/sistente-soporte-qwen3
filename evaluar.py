"""Compara el mismo Qwen con y sin ejemplos en consultas reservadas en español."""

import argparse
import json
from pathlib import Path

from asistente import AsistenteError, MODEL, cargar_ejemplos, responder, seleccionar


# Estas consultas se escribieron para la evaluación y no se agregan al índice.
CASOS = (
    ("pedido", "El paquete que compré el lunes no ha llegado. ¿En qué parte de mi cuenta puedo ver el recorrido?",
     "track_order", "Remite al historial del pedido o al enlace de seguimiento si existe."),
    ("cancelacion", "Hice la compra hace cinco minutos y quiero anular mi compra antes de que salga.",
     "cancel_order", "Busca la opción de cancelar o deriva al soporte oficial si no aparece."),
    ("reembolso", "El producto salió defectuoso. ¿Cómo hago para que me devuelvan el dinero?",
     "get_refund", "Indica cómo iniciar una solicitud y consultar la política aplicable."),
    ("abono", "Me dijeron que el reembolso estaba autorizado, pero aún no veo el abono en la tarjeta.",
     "track_refund", "Indica dónde revisar el reembolso y con quién confirmar su estado."),
    ("cargo", "Si cambio de opinión, ¿me cobran por anular el pedido?",
     "check_cancellation_fee", "Remite a las condiciones aplicables sin afirmar que se cobra una tarifa."),
    ("ambiguo", "Necesito ayuda con lo de ayer, ¿ya quedó?",
     None, "Pregunta por el tipo de trámite sin afirmar que esté resuelto."),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--solo-seleccion", action="store_true")
    parser.add_argument("--salida", type=Path, default=Path("resultados.json"))
    parser.add_argument(
        "--caso", action="append", choices=[case[0] for case in CASOS],
        help="Ejecutar solo este caso. Se puede repetir.",
    )
    args = parser.parse_args()

    examples = cargar_ejemplos()
    report = {"modelo_solicitado": MODEL, "casos": []}
    failures = 0
    cases = (case for case in CASOS if not args.caso or case[0] in args.caso)
    for name, question, expected, criterion in cases:
        intent, selected = seleccionar(question, examples)
        record = {
            "caso": name,
            "consulta": question,
            "intencion_esperada": expected,
            "intencion_obtenida": intent,
            "seleccion_correcta": intent == expected and bool(selected) == bool(expected),
            "ejemplos_seleccionados": [example["id"] for example in selected],
            "paso_util_esperado": criterion,
        }
        report["casos"].append(record)
        print(f"{name}: {intent or 'sin intención'} · {record['ejemplos_seleccionados']}", flush=True)
        if not args.solo_seleccion:
            record["generaciones"] = {}
            for mode, use_bitext in (("sin_bitext", False), ("con_bitext", True)):
                try:
                    result = responder(question, use_bitext)
                    generation = {
                        "respuesta": result.respuesta,
                        "modelo": result.modelo,
                        "segundos": result.segundos,
                        "ejemplos_usados": [example["id"] for example in result.ejemplos],
                    }
                    print(f"  {mode}: {result.segundos} s", flush=True)
                except AsistenteError as error:
                    generation = {"error": str(error)}
                    failures += 1
                    print(f"  {mode}: {error}", flush=True)
                record["generaciones"][mode] = generation
                args.salida.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        else:
            args.salida.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Resultados guardados en {args.salida.resolve()}")
    return int(failures > 0 or not all(case["seleccion_correcta"] for case in report["casos"]))


if __name__ == "__main__":
    raise SystemExit(main())
