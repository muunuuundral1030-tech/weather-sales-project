
from fastapi import FastAPI, HTTPException, Query
import pandas as pd
from pathlib import Path

app = FastAPI(title="Weather Sales API")

main_file = Path("data/merged_sales_weather.csv")
sample_file = Path("data/sample/merged_sales_weather.csv")

if main_file.exists():
    file_path = main_file
elif sample_file.exists():
    file_path = sample_file
else:
    raise FileNotFoundError("데이터 파일을 찾을 수 없습니다.")

df = pd.read_csv(file_path, encoding="utf-8-sig")
df["날짜"] = pd.to_datetime(df["날짜"])

@app.get("/")
def home():
    return {"message": "Weather Sales API is running"}

@app.get("/analyze")
def analyze(
    start_date: str = Query("2024-01-01"),
    end_date: str = Query("2025-12-31"),
    min_temp: float = Query(-30),
    max_temp: float = Query(40)
):
    try:
        start = pd.to_datetime(start_date)
        end = pd.to_datetime(end_date)

        if start > end or min_temp > max_temp:
            raise HTTPException(
                status_code=400,
                detail="잘못된 검색 조건입니다."
            )

        filtered = df[
            (df["날짜"] >= start) &
            (df["날짜"] <= end) &
            (df["평균기온"] >= min_temp) &
            (df["평균기온"] <= max_temp)
        ]

        if filtered.empty:
            return {
                "count": 0,
                "average_ice_sales": 0,
                "average_revenue": 0
            }

        return {
            "count": len(filtered),
            "average_ice_sales": round(
                float(filtered["아이스음료_잔"].mean()), 2
            ),
            "average_revenue": round(
                float(filtered["매출액_원"].mean()), 2
            )
        }

    except HTTPException:
        raise
    except (ValueError, TypeError):
        raise HTTPException(
            status_code=400,
            detail="날짜 또는 온도 입력값을 확인해 주세요."
        )
