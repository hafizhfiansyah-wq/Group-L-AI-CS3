def rank_packages(packages, scorer, profile, top_k=3, w_kalori=0.5, w_harga=0.5):
    target_kal = float(profile.get("target_kalori", 500))
    anggaran_max = max(float(profile.get("anggaran_max", 30000)), 1.0)
    pref_rasa = (profile.get("preferensi_rasa") or "").strip().lower()
    pref_masak = (profile.get("preferensi_masak") or "").strip().lower()

    ranked = []
    for pkg in packages:
        p_suka, kepadatan = scorer.predict_proba_like(pkg)
        cost_kal = abs(pkg["total_kalori"] - target_kal) / max(target_kal, 1.0)
        cost_harga = pkg["total_harga"] / anggaran_max
        path_cost = w_kalori * cost_kal + w_harga * cost_harga

        bonus = 0.0
        if pref_rasa and pkg["features"]["rasa"] == pref_rasa:
            bonus += 0.05
        if pref_masak and pkg["features"]["metode_masak"] == pref_masak:
            bonus += 0.05

        utility = p_suka - path_cost + bonus
        ranked.append({
            "id_paket": pkg["id_paket"],
            "nama_paket": pkg["nama_paket"],
            "total_kalori": pkg["total_kalori"],
            "total_gula": pkg["total_gula"],
            "total_lemak": pkg["total_lemak"],
            "total_harga": pkg["total_harga"],
            "kepadatan_kalori": kepadatan,
            "p_suka_bayes": p_suka,
            "path_cost": round(path_cost, 4),
            "utility_score": round(utility, 4),
            "rules_passed": pkg["rules_passed"],
        })

    ranked.sort(key=lambda x: x["utility_score"], reverse=True)
    return ranked[:top_k]
