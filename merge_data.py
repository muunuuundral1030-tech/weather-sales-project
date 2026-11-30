
import os
import pandas as pd

sales = pd.read_csv("data/cafe_sales_2024_2025.csv", encoding="utf-8-sig")
weather = pd.read_csv("data/weather_2024_2025.csv", encoding="utf-8-sig")

sales["날짜"] = pd.to_datetime(sales["날짜"], errors="coerce")
weather["날짜"] = pd.to_datetime(weather["날짜"], errors="coerce")

# 1. Анхны мөрийн тоо
sales_original = len(sales)
weather_original = len(weather)

# 2. Огноо дутуу мөрийг хасах
sales_clean = sales.dropna(subset=["날짜"]).copy()
weather_clean = weather.dropna(subset=["날짜"]).copy()

# 3. Давхардсан огноо хасах
sales_clean = sales_clean.drop_duplicates(subset=["날짜"])
weather_clean = weather_clean.drop_duplicates(subset=["날짜"])

# 4. Огноогоор нэгтгэх
merged = sales_clean.merge(
    weather_clean,
    on="날짜",
    how="left",
    indicator=True,
    validate="one_to_one"
)

matched = (merged["_merge"] == "both").sum()
unmatched = (merged["_merge"] == "left_only").sum()

# 5. Таарсан датаг хадгалах
result = merged[merged["_merge"] == "both"].copy()
result = result.drop(columns=["_merge"])

os.makedirs("data", exist_ok=True)
result.to_csv("data/merged_sales_weather.csv",
              index=False, encoding="utf-8-sig")

# 6. Тоо шалгах хүснэгт
print("\n===== 건수 검증표 =====")
print("매출 원본:", sales_original)
print("매출 정리 후:", len(sales_clean))
print("날씨 원본:", weather_original)
print("날씨 정리 후:", len(weather_clean))
print("매칭 성공:", matched)
print("매칭 실패:", unmatched)
print("검증:", len(sales_clean), "=", matched, "+", unmatched)

print("\n===== 결합 결과 =====")
print(result.head())
print("저장 완료: data/merged_sales_weather.csv")
