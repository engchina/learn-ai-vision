"""配送料金の計算。料金表は README.md のとおり。"""

# 地帯ごとの基本料金（円）。重さ 2kg まで
BASE = {"近距離": 800, "中距離": 1100, "遠距離": 1500}
# 2kg を超えた分の 1kg ごとの加算（円）
PER_KG = 150
# クール便の加算（円）
COOL = 330


def fare(zone, weight_kg, cool=False):
    if zone not in BASE:
        raise ValueError(f"不明な地帯です: {zone}")
    if weight_kg <= 0:
        raise ValueError("重さは 0 より大きくします")
    extra_kg = max(0, int(weight_kg) - 2)
    total = BASE[zone] + PER_KG * extra_kg
    if cool:
        total += COOL
    return total
