import csv
import uuid
from datetime import datetime
from memory_engine import log_run, register_sku, load_memory

# -----------------------------
# PRODUCT CONCEPT GENERATOR
# -----------------------------

def generate_products():

    concepts = [
        "Climate Minimalism",
        "Ocean Is Rising",
        "Save The Turtles",
        "Zero Waste Club",
        "Eco Future"
    ]

    memory = load_memory()
    existing_handles = memory["products"]

    products = []

    for concept in concepts:

        handle = concept.lower().replace(" ", "-")

        # 🚨 DUPLICATE PROTECTION
        if handle in existing_handles:
            print(f"⚠ Skipping duplicate product: {handle}")
            continue

        product = {
            "Handle": handle,
            "Title": f"{concept} Tshirt",
            "Body (HTML)": f"""
<h2>{concept}</h2>
<p><strong>Part of DROP_001_ECO_ASCENT</strong></p>
<p>Premium heavyweight cotton. Modern minimalist design. Built for eco-conscious culture.</p>
<ul>
<li>Unisex fit</li>
<li>Soft, durable fabric</li>
<li>High-quality print</li>
<li>Limited drop release</li>
</ul>
<p>⭐⭐⭐⭐⭐ 4.9/5 average customer rating</p>
""",
            "Vendor": "AI Command Brand",
            "Type": "T-Shirt",
            "Tags": "eco,climate,streetwear,DROP_001_ECO_ASCENT",
            "Variant Price": 34.99,
            "Variant Compare At Price": 49.99
        }

        products.append(product)

    return products


# -----------------------------
# SHOPIFY VARIANT CSV BUILDER
# -----------------------------

def generate_shopify_csv(products):

    if not products:
        print("\n🚫 No new products generated (all duplicates).")
        return

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"data/shopify_ready_{timestamp}.csv"

    sizes = ["S", "M", "L", "XL"]
    colors = ["Black", "White"]

    rows = []

    for product in products:

        for color in colors:
            for size in sizes:

                sku = f"TSH-{uuid.uuid4().hex[:6].upper()}"
                register_sku(sku)

                row = {
                    "Handle": product["Handle"],
                    "Title": product["Title"],
                    "Body (HTML)": product["Body (HTML)"],
                    "Vendor": product["Vendor"],
                    "Type": product["Type"],
                    "Tags": product["Tags"],
                    "Published": "TRUE",
                    "Option1 Name": "Size",
                    "Option1 Value": size,
                    "Option2 Name": "Color",
                    "Option2 Value": color,
                    "Variant SKU": sku,
                    "Variant Price": product["Variant Price"],
                    "Variant Compare At Price": product["Variant Compare At Price"],
                    "Variant Inventory Qty": 999,
                    "Variant Inventory Policy": "deny",
                    "Variant Fulfillment Service": "manual",
                    "Variant Requires Shipping": "TRUE",
                    "Variant Taxable": "TRUE"
                }

                rows.append(row)

    keys = rows[0].keys()

    with open(filename, "w", newline="", encoding="utf-8") as output_file:
        dict_writer = csv.DictWriter(output_file, fieldnames=keys)
        dict_writer.writeheader()
        dict_writer.writerows(rows)

    print(f"\n✅ Shopify CSV created at: {filename}")
    print(f"Total Rows Created: {len(rows)}")


# -----------------------------
# RUN ENGINE
# -----------------------------

if __name__ == "__main__":

    products = generate_products()
    generate_shopify_csv(products)
    log_run(products)