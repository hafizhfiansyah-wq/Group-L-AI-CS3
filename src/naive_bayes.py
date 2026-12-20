import csv

DOMAINS = {
    "rasa": {"gurih", "pedas", "manis", "netral"},
    "metode_masak": {"rebus_kukus", "tumis", "bakar", "goreng"},
    "protein": {"ayam", "ikan", "telur", "nabati"},
    "kepadatan_kalori": {"ringan", "sedang", "berat"},
}

def kal_density(total_kal):
    if total_kal < 500:
        return "ringan"
    if total_kal <= 700:
        return "sedang"
    return "berat"

class NaiveBayesScorer:
    def __init__(self, alpha=1.0):
        self.alpha = alpha
        self.total_like = 0
        self.total_all = 0
        self.counts = {k: {} for k in DOMAINS}

    def fit(self, csv_path):
        with open(csv_path, mode="r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                liked = str(row["label_suka"]).strip().lower() == "true"
                self.total_all += 1
                if liked:
                    self.total_like += 1
                    feats = {
                        "rasa": row["fitur_rasa"].strip().lower(),
                        "metode_masak": row["fitur_metode_masak"].strip().lower(),
                        "protein": row["fitur_protein"].strip().lower(),
                        "kepadatan_kalori": row["fitur_kepadatan_kalori"].strip().lower(),
                    }
                    for k, val in feats.items():
                        self.counts[k][val] = self.counts[k].get(val, 0) + 1

    def predict_proba_like(self, package):
        if self.total_all == 0:
            return 0.5
        prior = (self.total_like + self.alpha) / (self.total_all + 2 * self.alpha)
        feats = {
            "rasa": package["features"]["rasa"],
            "metode_masak": package["features"]["metode_masak"],
            "protein": package["features"]["protein"],
            "kepadatan_kalori": kal_density(package["total_kalori"]),
        }
        score = prior
        for feat_name, val in feats.items():
            v_size = len(DOMAINS[feat_name])
            cnt = self.counts[feat_name].get(val, 0)
            likelihood = (cnt + self.alpha) / (self.total_like + v_size * self.alpha)
            score *= likelihood
        # Normalisasi skala agar mudah dibaca (rasio relatif terhadap prior seragam)
        uniform_baseline = (1.0 / 2.0) * (
            (1.0 / len(DOMAINS["rasa"]))
            * (1.0 / len(DOMAINS["metode_masak"]))
            * (1.0 / len(DOMAINS["protein"]))
            * (1.0 / len(DOMAINS["kepadatan_kalori"]))
        )
        normalized = score / (score + uniform_baseline) if (score + uniform_baseline) > 0 else 0.0
        return round(normalized, 4), feats["kepadatan_kalori"]
