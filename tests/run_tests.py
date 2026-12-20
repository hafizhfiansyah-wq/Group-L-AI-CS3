import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from main import recommend

def main():
    scenarios_path = ROOT / "tests" / "test_scenarios.json"
    scenarios = json.loads(scenarios_path.read_text(encoding="utf-8"))

    results = []
    for sc in scenarios:
        res = recommend(sc, base_dir=ROOT, top_k=3)
        top1 = res["top_k"][0]["nama_paket"] if res["top_k"] else "-"
        passed = (sc["id"] == "TC05" and res["valid_package_count"] == 0) or (
            sc["id"] != "TC05" and res["valid_package_count"] > 0
        )
        results.append({
            "id": sc["id"],
            "nama": sc["nama"],
            "valid_count": res["valid_package_count"],
            "top1": top1,
            "status": "BERHASIL" if passed else "GAGAL",
        })

    print(json.dumps(results, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
