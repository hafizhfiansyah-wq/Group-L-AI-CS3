import csv
import itertools

def _parse_bool(val):
    return str(val).strip().lower() == "true"

def load_menu(csv_path):
    items = []
    with open(csv_path, mode="r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if not _parse_bool(row.get("tersedia", "false")):
                continue
            alergen_raw = (row.get("alergen") or "none").strip().lower()
            alergens = [] if alergen_raw in ("", "none", "-") else [a.strip() for a in alergen_raw.split(";")]
            items.append({
                "id_menu": row["id_menu"].strip(),
                "nama_menu": row["nama_menu"].strip(),
                "kategori": row["kategori"].strip().lower(),
                "harga": float(row["harga"]),
                "kalori_kkal": float(row["kalori_kkal"]),
                "gula_gram": float(row["gula_gram"]),
                "lemak_gram": float(row["lemak_gram"]),
                "alergen": alergens,
                "hewani": _parse_bool(row.get("hewani", "false")),
                "rasa": row["rasa"].strip().lower(),
                "metode_masak": row["metode_masak"].strip().lower(),
            })
    return items

def filter_valid_packages(menu_items, profile):
    alergi_user = {a.strip().lower() for a in profile.get("alergi", [])}
    diet = (profile.get("diet") or "None").strip()
    target_kalori = float(profile.get("target_kalori", 500))
    batas_gula = float(profile.get("batas_gula", 15))
    anggaran_max = float(profile.get("anggaran_max", 30000))

    # R1 & R2 (item-level)
    valid_items = []
    for item in menu_items:
        if any(a in item["alergen"] for a in alergi_user):
            continue
        if diet.lower() == "vegetarian" and item["hewani"]:
            continue
        valid_items.append(item)

    karbo = [i for i in valid_items if i["kategori"] == "karbohidrat"]
    protein = [i for i in valid_items if i["kategori"] == "protein"]
    sayur = [i for i in valid_items if i["kategori"] == "sayur"]

    min_kal = 0.85 * target_kalori
    max_kal = 1.10 * target_kalori

    packages = []
    for k, p, s in itertools.product(karbo, protein, sayur):
        total_kal = k["kalori_kkal"] + p["kalori_kkal"] + s["kalori_kkal"]
        total_gula = k["gula_gram"] + p["gula_gram"] + s["gula_gram"]
        total_lemak = k["lemak_gram"] + p["lemak_gram"] + s["lemak_gram"]
        total_harga = k["harga"] + p["harga"] + s["harga"]

        # R2 (rendah gula) & batas_gula
        if diet.lower() == "rendah gula" and total_gula > 10.0:
            continue
        if total_gula > batas_gula:
            continue
        # R4 (toleransi kalori)
        if not (min_kal <= total_kal <= max_kal):
            continue
        # R5 (anggaran)
        if total_harga > anggaran_max:
            continue

        # Kategori protein utama untuk fitur Bayes
        if p["hewani"]:
            nama_p = p["nama_menu"].lower()
            if "ikan" in nama_p or "lele" in nama_p or "tongkol" in nama_p or "kembung" in nama_p:
                protein_feat = "ikan"
            elif "telur" in nama_p:
                protein_feat = "telur"
            else:
                protein_feat = "ayam"
        else:
            protein_feat = "nabati"

        # Dominasi rasa dari protein/sayur/karbo
        rasa_feat = p["rasa"] if p["rasa"] != "netral" else (s["rasa"] if s["rasa"] != "netral" else k["rasa"])
        metode_feat = p["metode_masak"]

        packages.append({
            "items": [k, p, s],
            "id_paket": f"{k['id_menu']}+{p['id_menu']}+{s['id_menu']}",
            "nama_paket": f"{k['nama_menu']} + {p['nama_menu']} + {s['nama_menu']}",
            "total_kalori": round(total_kal, 2),
            "total_gula": round(total_gula, 2),
            "total_lemak": round(total_lemak, 2),
            "total_harga": round(total_harga, 2),
            "features": {
                "rasa": rasa_feat,
                "metode_masak": metode_feat,
                "protein": protein_feat,
            },
            "rules_passed": ["R1_alergen", "R2_diet", "R3_seimbang", "R4_kalori", "R5_anggaran"],
        })
    return packages
