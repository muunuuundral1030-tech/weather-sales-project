
import pandas as pd

sales = pd.read_csv("data/cafe_sales_2024_2025.csv", encoding="utf-8-sig")
weather = pd.read_csv("data/weather_2024_2025.csv", encoding="utf-8-sig")

sales["날짜"] = pd.to_datetime(sales["날짜"])
weather["날짜"] = pd.to_datetime(weather["날짜"])

print("=== API 데이터 확인 ===")
print("날씨 데이터 수집 건수:", len(weather))

print("\n=== 결측값 확인 ===")
print("평균기온 결측:", weather["평균기온"].isna().sum())
print("아이스음료 잔 수 결측:", sales["아이스음료_잔"].isna().sum())
print("강수량 결측 (0 처리 후):", weather["강수량"].isna().sum())

print("\n=== 매출 데이터가 없는 날짜 ===")
missing_dates = weather.loc[
    ~weather["날짜"].isin(sales["날짜"]), "날짜"
]
for date in missing_dates:
    print(date.strftime("%Y-%m-%d"))

print("매출 기록 없는 날짜 수:", len(missing_dates))
