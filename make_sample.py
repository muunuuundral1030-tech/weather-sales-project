
import csv
from pathlib import Path
from datetime import date, timedelta
import random

random.seed(42)

folder = Path("data/sample")
folder.mkdir(parents=True, exist_ok=True)

output = folder / "merged_sales_weather.csv"

weekdays = ["월", "화", "수", "목", "금", "토", "일"]

rows = []

for i in range(30):
    if i < 15:
        day = date(2024, 1, 1) + timedelta(days=i)
        temp = round(random.uniform(-5, 8), 1)
    else:
        day = date(2024, 7, 1) + timedelta(days=i - 15)
        temp = round(random.uniform(22, 32), 1)

    visitors = random.randint(150, 350)
    ice = max(0, int(40 + temp * 4 + random.randint(-10, 10)))
    hot = max(0, int(130 - temp * 2))
    dessert = random.randint(20, 65)
    revenue = ice * 4500 + hot * 4000 + dessert * 5500

    rows.append({
        "날짜": day.isoformat(),
        "요일": weekdays[day.weekday()],
        "매장명": "가상샘플카페",
        "방문객수": visitors,
        "아이스음료_잔": ice,
        "따뜻한음료_잔": hot,
        "디저트_개": dessert,
        "매출액_원": revenue,
        "평균기온": temp,
        "강수량": 0.0
    })

with open(output, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print("가상 샘플 데이터 생성 완료:", len(rows), "건")
print("저장 위치:", output)
