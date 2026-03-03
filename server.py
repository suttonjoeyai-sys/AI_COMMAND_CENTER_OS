from fastapi import FastAPI
import requests
import time
import os
import json
import re
from datetime import datetime
import csv

app = FastAPI()

# ===============================
# SYSTEM CONFIG
# ===============================

SYSTEM_NAME = "AI COMMAND CENTER"
SYSTEM_MODEL = "phi3:mini"
MAX_TOKENS = 250
OLLAMA_TIMEOUT_SECONDS = 60

BASE_COST = 12.00
TARGET_MARGIN = 0.60

DATA_DIR = "data"
LOG_DIR = "logs"

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

# ===============================
# OLLAMA CONNECTOR
# ===============================

def ask_ollama(prompt: str):
    url = "http://localhost:11434/api/generate"

    payload = {
        "model": SYSTEM_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {"num_predict": MAX_TOKENS}
    }

    try:
        response = requests.post(
            url,
            json=payload,
            timeout=OLLAMA_TIMEOUT_SECONDS
        )
        response.raise_for_status()
        data = response.json()
        return data.get("response", "")
    except requests.exceptions.Timeout:
        return "ERROR: Ollama request timed out."
    except Exception as e:
        return f"ERROR: {str(e)}"

# ===============================
# JSON CLEANER
# ===============================

def extract_json_block(text: str):
    text = text.replace("```json", "")
    text = text.replace("```", "")
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        return match.group(0)
    return None

# ===============================
# UTILITIES
# ===============================

def enforce_margin(price):
    minimum_price = BASE_COST / (1 - TARGET_MARGIN)
    return round(max(price, minimum_price), 2)

def save_json(filename, content):
    path = os.path.join(DATA_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(content, f, indent=4)
    return path

def save_log(entry):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(LOG_DIR, f"log_{timestamp}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(entry, f, indent=4)

def create_multi_csv(products, filename):
    path = os.path.join(DATA_DIR, filename)

    with open(path, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(["Title", "Body (HTML)", "Vendor", "Price"])

        for p in products:
            writer.writerow([
                p["title"],
                p["description"],
                "AI Brand",
                p["price"]
            ])

    return path

# ===============================
# COLLECTION MODE PRODUCT ENGINE
# ===============================

def run_product_engine(mission):

    products = []
    used_titles = set()

    collection_identity = """
Collection Identity:
Premium sustainable streetwear collection focused on modern minimalism,
eco-conscious materials, and understated design.
Target audience: style-aware urban professionals who value sustainability.
Tone: refined, confident, subtle.
"""

    for i in range(5):

        prompt = f"""
ROLE: Senior Fashion Collection Director

MISSION: {mission}

{collection_identity}

You are creating product {i+1} of 5 within the SAME collection.

Rules:
- Maintain consistent brand identity
- Keep material philosophy consistent
- Same price tier range
- Same tone

But vary:
- Graphic concept
- Tagline
- Micro emotional angle
- Color story
- Specific design inspiration

Respond ONLY in valid JSON:

{{
  "title": "Product title",
  "description": "Full product description",
  "suggested_price": 39.99
}}
"""

        response = ask_ollama(prompt)

        try:
            json_block = extract_json_block(response)
            if not json_block:
                raise ValueError("No JSON found.")

            product_json = json.loads(json_block)

            title = product_json["title"].strip()

            if title in used_titles:
                title = f"{title} Variant {i+1}"

            used_titles.add(title)

            suggested_price = float(product_json["suggested_price"])
            final_price = enforce_margin(suggested_price)

            product = {
                "title": title,
                "description": product_json["description"],
                "base_cost": BASE_COST,
                "suggested_price": suggested_price,
                "final_price_after_margin": final_price,
                "price": final_price
            }

        except Exception:
            fallback_price = enforce_margin(29.99)

            product = {
                "title": f"Fallback Shirt {i+1}",
                "description": response,
                "base_cost": BASE_COST,
                "suggested_price": 29.99,
                "final_price_after_margin": fallback_price,
                "price": fallback_price
            }

        products.append(product)

    save_json("product_line.json", products)
    return products

# ===============================
# CSV BUILDER
# ===============================

def run_csv_builder(mission):

    path = os.path.join(DATA_DIR, "product_line.json")

    if not os.path.exists(path):
        return "Run product_engine first."

    with open(path, "r", encoding="utf-8") as f:
        products = json.load(f)

    csv_path = create_multi_csv(products, "shopify_upload.csv")

    return {"csv_created": csv_path}

# ===============================
# AGENT REGISTRY
# ===============================

AGENT_REGISTRY = {
    "product_engine": run_product_engine,
    "csv_builder": run_csv_builder
}

# ===============================
# ROOT
# ===============================

@app.get("/")
def root():
    return {
        "SYSTEM": SYSTEM_NAME,
        "AGENTS": list(AGENT_REGISTRY.keys())
    }

# ===============================
# ORCHESTRATOR
# ===============================

@app.get("/orchestrate")
def orchestrate(mission: str, agents: str):

    agent_list = agents.split(",")
    results = {}

    start_time = time.time()

    for agent in agent_list:

        if agent not in AGENT_REGISTRY:
            results[agent] = "Agent not found"
            continue

        results[agent] = AGENT_REGISTRY[agent](mission)

    total_runtime = round(time.time() - start_time, 2)

    payload = {
        "MISSION": mission,
        "AGENTS_RUN": agent_list,
        "TOTAL_RUNTIME_SECONDS": total_runtime,
        "RESULTS": results
    }

    save_log(payload)

    return payload