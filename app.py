"""
Image Validation Web App
=========================
Flask app to review product images from a CSV, filter by category/brand,
show a matching 2D icon image, and mark each row True/False in a new
'image_validation' column (saved directly back into the CSV).

======================
CONFIG - EDIT THIS PART
======================
1. CSV_PATH            -> apni CSV file ka path yahan lagayein
2. IMAGE_URL_COL        -> main image URL wala column
3. CATEGORY_COL         -> category wala column
4. STORE_ID_COL         -> store/brand id wala column
5. STORE_BRAND_MAP      -> store_id ko readable brand name mein convert karta hai
6. TWO_D_ICON_COL       -> icon ka relative path wala column
7. TWO_D_ICON_BASE_URL  -> icon files ka base S3 URL
8. VALIDATION_COL       -> naya column jo True/False store karega
"""

import os
import pandas as pd
from flask import Flask, render_template, request, jsonify

# ---------------------------------------------------------------------------
# CONFIG - apni CSV ke mutabiq yeh values badal dein
# ---------------------------------------------------------------------------
CSV_PATH = "data.csv"                # <-- apni CSV ka path/naam
IMAGE_URL_COL = "image_url"          # <-- main image link wala column
CATEGORY_COL = "category"            # <-- category wala column
STORE_ID_COL = "store_id"            # <-- store/brand id wala column
VALIDATION_COL = "image_validation"  # <-- yeh naya column banega (True/False)
ID_COL = "id"
TWO_D_ICON_COL = "two_d_icon"
TWO_D_ICON_BASE_URL = "https://zory-temporary-uploads-backup.s3.ap-south-1.amazonaws.com"

# store_id -> readable brand name (dropdown mein yeh naam nazar aayega)
STORE_BRAND_MAP = {
    21: "mesaky",
    50: "cityw",
    54: "panhome",
    58: "ikea",
    60: "alrugaib",
    62: "abyat",
    64: "homecentre",
    100: "baytonia",
}
# ---------------------------------------------------------------------------

app = Flask(__name__)

# yeh columns CSV save karte waqt wapis nahi likhte (sirf display ke liye compute hote hain)
_COMPUTED_COLS = ["_brand", "_icon_url"]


def build_icon_url(rel_path):
    if pd.isna(rel_path) or not str(rel_path).strip():
        return ""
    return TWO_D_ICON_BASE_URL.rstrip("/") + "/" + str(rel_path).lstrip("/")


def load_csv():
    """CSV load karta hai, validation column aur computed (brand/icon) columns add karta hai."""
    if not os.path.exists(CSV_PATH):
        raise FileNotFoundError(
            f"CSV file nahi mili: '{CSV_PATH}'. Config section mein CSV_PATH sahi karein."
        )
    df = pd.read_csv(CSV_PATH)

    for col in (IMAGE_URL_COL, CATEGORY_COL):
        if col not in df.columns:
            raise KeyError(
                f"Column '{col}' CSV mein nahi mila. "
                f"CSV ke asal columns: {list(df.columns)}. "
                f"app.py ke CONFIG section mein column names theek karein."
            )

    if VALIDATION_COL not in df.columns:
        df[VALIDATION_COL] = ""  # empty = abhi tak review nahi hui

    # brand column compute karna (store_id se)
    if STORE_ID_COL in df.columns:
        def _map_brand(x):
            try:
                return STORE_BRAND_MAP.get(int(float(x)), str(x))
            except (ValueError, TypeError):
                return "unknown"
        df["_brand"] = df[STORE_ID_COL].apply(_map_brand)
    else:
        df["_brand"] = "unknown"

    # icon ka poora URL compute karna
    if TWO_D_ICON_COL in df.columns:
        df["_icon_url"] = df[TWO_D_ICON_COL].apply(build_icon_url)
    else:
        df["_icon_url"] = ""

    return df


def save_csv(df):
    """Save karte waqt computed columns hata dete hain, asal CSV structure barqarar rehta hai."""
    df_to_save = df.drop(columns=[c for c in _COMPUTED_COLS if c in df.columns], errors="ignore")
    df_to_save.to_csv(CSV_PATH, index=False)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/filters")
def api_filters():
    """Dropdowns ke liye unique categories aur brands bhejta hai."""
    df = load_csv()
    categories = sorted(df[CATEGORY_COL].dropna().astype(str).unique().tolist())
    brands = sorted(df["_brand"].dropna().astype(str).unique().tolist())
    return jsonify({"categories": categories, "brands": brands})


@app.route("/api/images")
def api_images():
    """
    Filtered images ki list bhejta hai (category / brand / validation_status se).
    Query params: category, brand, status (all / true / false / pending)
    """
    df = load_csv()

    category = request.args.get("category", "").strip()
    brand = request.args.get("brand", "").strip()
    status = request.args.get("status", "all").strip().lower()

    filtered = df
    if category and category != "all":
        filtered = filtered[filtered[CATEGORY_COL].astype(str) == category]
    if brand and brand != "all":
        filtered = filtered[filtered["_brand"].astype(str) == brand]

    val_lower = filtered[VALIDATION_COL].astype(str).str.lower()
    if status == "true":
        filtered = filtered[val_lower == "true"]
    elif status == "false":
        filtered = filtered[val_lower == "false"]
    elif status == "pending":
        filtered = filtered[~val_lower.isin(["true", "false"])]

    out = filtered[[ID_COL, IMAGE_URL_COL, CATEGORY_COL, "_brand", "_icon_url", VALIDATION_COL]].copy()
    out = out.rename(columns={
        ID_COL: "csv_id",
        IMAGE_URL_COL: "image_url",
        CATEGORY_COL: "category",
        "_brand": "brand",
        "_icon_url": "icon_url",
        VALIDATION_COL: "validation",
    })
    out = out.fillna("")
    out["validation"] = out["validation"].fillna("").astype(str)
    out["id"] = out.index

    records = out.to_dict(orient="records")
    return jsonify({"total": len(records), "images": records})


@app.route("/api/validate", methods=["POST"])
def api_validate():
    """Ek image ke liye True/False save karta hai CSV mein."""
    data = request.get_json(force=True)
    row_id = data.get("id")
    value = data.get("value")  # "true" or "false"

    if row_id is None or value not in ("true", "false"):
        return jsonify({"success": False, "error": "invalid payload"}), 400

    df = load_csv()
    if row_id not in df.index:
        return jsonify({"success": False, "error": "row not found"}), 404

    df.at[row_id, VALIDATION_COL] = value
    save_csv(df)

    return jsonify({"success": True, "id": row_id, "value": value})


@app.route("/api/stats")
def api_stats():
    """Total / true / false / pending counts."""
    df = load_csv()
    col = df[VALIDATION_COL].astype(str).str.lower()
    return jsonify({
        "total": len(df),
        "true": int((col == "true").sum()),
        "false": int((col == "false").sum()),
        "pending": int((~col.isin(["true", "false"])).sum())
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
