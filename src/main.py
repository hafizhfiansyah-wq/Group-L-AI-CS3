import argparse
import json
from pathlib import Path
from filter_rules import load_menu, filter_valid_packages
from naive_bayes import NaiveBayesScorer
from ranker import rank_packages

def recommend(profile, base_dir=None, top_k=3):
    root = Path(base_dir) if base_dir else Path(__file__).resolve().parent.parent
    menu_path = root / "data" / "menu_kantin.csv"
    survey_path = root / "data" / "survey_dataset.csv"

    menu_items = load_menu(menu_path)
    valid_packages = filter_valid_packages(menu_items, profile)

    scorer = NaiveBayesScorer(alpha=1.0)
    scorer.fit(survey_path)

    top_packages = rank_packages(valid_packages, scorer, profile, top_k=top_k)
    return {
        "scenario_id": profile.get("id", "CUSTOM"),
        "scenario_name": profile.get("nama", "Profil Pengguna"),
        "valid_package_count": len(valid_packages),
        "top_k": top_packages,
        "status": "OK" if top_packages else "NO_VALID_PACKAGE",
    }

def main():
    parser = argparse.ArgumentParser(description="Prototipe M3 Rekomendasi Menu Sehat Kantin")
    parser.add_argument("--profile-json", type=str, help="String JSON profil pengguna")
    parser.add_argument("--top-k", type=int, default=3, help="Jumlah paket teratas")
    args = parser.parse_args()

    if args.profile_json:
        profile = json.loads(args.profile_json)
    else:
        profile = {
            "id": "DEFAULT",
            "nama": "Mahasiswa Default",
            "target_kalori": 450,
            "batas_gula": 15,
            "diet": "None",
            "alergi": [],
            "anggaran_max": 30000,
            "preferensi_rasa": "gurih",
            "preferensi_masak": "tumis",
        }

    result = recommend(profile, top_k=args.top_k)
    print(json.dumps(result, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
