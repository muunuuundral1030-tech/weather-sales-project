
import os
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("KMA_API_KEY")
if not API_KEY:
    raise ValueError(".env 파일에 API 키가 없습니다.")

url = "https://apis.data.go.kr/1360000/AsosDalyInfoService/getWthrDataList"

all_data = []

for year in [2024, 2025]:
    params = {
        "serviceKey": API_KEY,
        "pageNo": 1,
        "numOfRows": 400,
        "dataType": "JSON",
        "dataCd": "ASOS",
        "dateCd": "DAY",
        "startDt": f"{year}0101",
        "endDt": f"{year}1231",
        "stnIds": "108"
    }

    response = requests.get(url, params=params, timeout=60)
    response.raise_for_status()

    result = response.json()
    header = result["response"]["header"]

    if header["resultCode"] != "00":
        raise RuntimeError(header["resultMsg"])

    items = result["response"]["body"]["items"]["item"]

    for item in items:
        all_data.append({
            "날짜": item.get("tm"),
            "평균기온": item.get("avgTa"),
            "강수량": item.get("sumRn")
        })

    print(f"{year}년 날씨 데이터 수집 완료: {len(items)}건")

df = pd.DataFrame(all_data)

df["평균기온"] = pd.to_numeric(df["평균기온"], errors="coerce")
df["강수량"] = pd.to_numeric(df["강수량"], errors="coerce").fillna(0)

os.makedirs("data", exist_ok=True)
df.to_csv("data/weather_2024_2025.csv", index=False, encoding="utf-8-sig")

print("\n=== 수집 결과 ===")
print("전체 행 수:", len(df))
print("날짜 중복:", df["날짜"].duplicated().sum())
print(df.head())
print("CSV 저장 완료!")
