"""Construye un índice pequeño y reproducible a partir del CSV de Bitext."""

import argparse
from collections import defaultdict
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import random
from tempfile import NamedTemporaryFile
from urllib.error import URLError
from urllib.request import urlopen

from asistente import DATA_PATH, normalizar


SOURCE = (
    "https://huggingface.co/datasets/bitext/"
    "Bitext-customer-support-llm-chatbot-training-dataset/resolve/430d1a8/"
    "Bitext_Sample_Customer_Support_Training_Dataset_27K_responses-v11.csv"
)
FIELDS = {"flags", "instruction", "category", "intent", "response"}
SEED = 42
PER_INTENT = 12


def preparar(raw):
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    if not FIELDS.issubset(reader.fieldnames or []):
        raise ValueError("El CSV no contiene las columnas esperadas de Bitext.")
    groups = defaultdict(dict)
    for index, row in enumerate(reader, start=1):
        if "W" in (row["flags"] or ""):
            continue
        if any(not row[field] or not row[field].strip() for field in FIELDS - {"flags"}):
            continue
        intent = row["intent"].strip()
        question = row["instruction"].strip()
        groups[intent].setdefault(
            normalizar(question),
            {
                "id": f"bitext-{index}",
                "intent": intent,
                "category": row["category"].strip(),
                "instruction": question,
                "response": row["response"].strip(),
            },
        )
    if not groups:
        raise ValueError("No se encontraron ejemplos válidos en el CSV.")

    rng = random.Random(SEED)
    examples = []
    for intent in sorted(groups):
        rows = list(groups[intent].values())
        examples.extend(rng.sample(rows, min(PER_INTENT, len(rows))))
    return {
        "source": SOURCE,
        "sha256": sha256(raw).hexdigest(),
        "seed": SEED,
        "examples": examples,
    }, len(groups)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, help="Usar un CSV de Bitext ya descargado.")
    args = parser.parse_args()
    try:
        if args.csv:
            raw = args.csv.read_bytes()
        else:
            with urlopen(SOURCE, timeout=60) as download:
                raw = download.read()
        index, intents = preparar(raw)
        DATA_PATH.parent.mkdir(exist_ok=True)
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=DATA_PATH.parent, delete=False
        ) as temporary:
            path = Path(temporary.name)
            try:
                json.dump(index, temporary, ensure_ascii=False, indent=2)
                temporary.close()
                path.replace(DATA_PATH)
            finally:
                temporary.close()
                path.unlink(missing_ok=True)
    except (OSError, ValueError, URLError) as error:
        parser.exit(1, f"No se pudo preparar Bitext. {error}\n")
    print(f"{len(index['examples'])} ejemplos de {intents} intenciones en {DATA_PATH}")
    print(f"SHA-256 del CSV: {index['sha256']}")


if __name__ == "__main__":
    main()
