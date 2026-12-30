"""Retrain the Jakarta river model with rain periods that do not overlap, and compare it with a simple rule.
Run in Google Colab or with: pip install requests numpy scikit-learn ; python riverwatch_train.py
It writes riverwatch.json only if the model beats "warn if the river is already high"."""
import json
import numpy as np
import requests
from sklearn.linear_model import LogisticRegression

LAT, LON = -6.15, 106.9
FEATURES = ["rain", "rain_prev2", "rain_prev4", "flow"]


def daily(url, name):
    r = requests.get(url, params={"latitude": LAT, "longitude": LON, "start_date": "2000-01-01",
                                  "end_date": "2024-12-31", "daily": name, "timezone": "auto"}, timeout=120)
    r.raise_for_status()
    d = r.json()["daily"]
    return dict(zip(d["time"], d[name]))


def build(rain, flow):
    days = sorted(set(rain) & set(flow))
    rows = []
    for i in range(6, len(days) - 1):
        week = [rain[d] for d in days[i - 6:i + 1]]
        f, nxt = flow[days[i]], flow[days[i + 1]]
        if any(v is None for v in week + [f, nxt]):
            continue
        rows.append((days[i], [week[6], sum(week[4:6]), sum(week[:4]), f], nxt))
    return rows


def score(warn, truth):
    caught = int((warn & truth).sum())
    false = int((warn & ~truth).sum())
    return caught, false


def main(rain, flow):
    rows = build(rain, flow)
    train = [r for r in rows if r[0] < "2021"]
    test = [r for r in rows if r[0] >= "2021"]
    threshold = float(np.percentile([r[2] for r in train], 95))
    X = np.array([r[1] for r in train])
    y = np.array([r[2] > threshold for r in train])
    mean, std = X.mean(0), X.std(0)
    model = LogisticRegression(class_weight="balanced").fit((X - mean) / std, y)
    Xt = np.array([r[1] for r in test])
    truth = np.array([r[2] > threshold for r in test])
    cutoff = 0.6
    caught, false = score(model.predict_proba((Xt - mean) / std)[:, 1] > cutoff, truth)
    base_caught, base_false = score(Xt[:, 3] > threshold, truth)
    print("high-flow days in the test years:", int(truth.sum()))
    print(f"model:       caught {caught}, false alarms {false}")
    print(f"simple rule: caught {base_caught}, false alarms {base_false}")
    print("weights:", dict(zip(FEATURES, model.coef_[0].round(3))))

    def balance(c, f):  # harmonic mean of share caught and share of warnings that were right
        return 2 * c / (int(truth.sum()) + c + f) if c else 0.0

    negative_rain = any(w < 0 for w in model.coef_[0][:2])   # today and the two days before
    if balance(caught, false) <= balance(base_caught, base_false) or negative_rain:
        why = "more rain still lowers the score" if negative_rain else "it does not beat the simple rule"
        print(f"NOT saved: {why}. Remove the model or keep it marked as faulty.")
        return
    out = {"features": FEATURES, "mean": mean.tolist(), "std": std.tolist(), "coef": model.coef_[0].tolist(),
           "intercept": float(model.intercept_[0]), "cutoff": cutoff, "threshold_m3s": threshold, "lat": LAT, "lon": LON,
           "test_high_flow_days": int(truth.sum()), "test_caught": caught, "test_false_alarms": false}
    json.dump(out, open("riverwatch.json", "w"), indent=1)
    print("saved riverwatch.json; upload it, then remove the 'known fault' wording in riverwatch.html")


if __name__ == "__main__":
    main(daily("https://archive-api.open-meteo.com/v1/archive", "precipitation_sum"),
         daily("https://flood-api.open-meteo.com/v1/flood", "river_discharge"))
