import json
import os
from datetime import datetime

MEMORY_PATH = "data/system_memory.json"


# -----------------------------
# INITIALIZE MEMORY FILE
# -----------------------------

def initialize_memory():
    if not os.path.exists(MEMORY_PATH):
        base_memory = {
            "runs": [],
            "products": [],
            "skus": []
        }

        with open(MEMORY_PATH, "w") as f:
            json.dump(base_memory, f, indent=4)


# -----------------------------
# LOAD MEMORY
# -----------------------------

def load_memory():
    initialize_memory()
    with open(MEMORY_PATH, "r") as f:
        return json.load(f)


# -----------------------------
# SAVE MEMORY
# -----------------------------

def save_memory(memory):
    with open(MEMORY_PATH, "w") as f:
        json.dump(memory, f, indent=4)


# -----------------------------
# LOG RUN
# -----------------------------

def log_run(product_list):
    memory = load_memory()

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    run_data = {
        "timestamp": timestamp,
        "product_count": len(product_list)
    }

    memory["runs"].append(run_data)

    for product in product_list:
        handle = product.get("Handle")

        if handle not in memory["products"]:
            memory["products"].append(handle)

    save_memory(memory)

    print("🧠 Run logged successfully.")


# -----------------------------
# REGISTER SKU
# -----------------------------

def register_sku(sku):
    memory = load_memory()

    if sku not in memory["skus"]:
        memory["skus"].append(sku)
        save_memory(memory)
        return True

    return False