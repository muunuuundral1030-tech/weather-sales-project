
import pandas as pd

df = pd.read_csv("data/cafe_sales_2024_2025.csv", encoding="utf-8-sig")

df["날짜"] = pd.to_datetime(df["날짜"], errors="coerce")

print("=== 매출 데이터 확인 ===")
print("전체 행 수:", len(df))
print("컬럼:", df.columns.tolist())
print("날짜 결측:", df["날짜"].isna().sum())
print("중복 날짜:", df["날짜"].duplicated().sum())
print("아이스음료 판매량 합계:", df["아이스음료_잔"].sum())
print(df.head())
