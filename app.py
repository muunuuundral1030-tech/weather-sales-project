
import pandas as pd
import streamlit as st
import requests
from pathlib import Path

st.set_page_config(
    page_title="날씨와 아이스음료 매출 분석",
    page_icon="☀️",
    layout="wide"
)

st.title("☀️ 기온에 따른 아이스음료 판매량 분석")
st.write("날씨에 따라 아이스음료 판매량이 어떻게 변하는지 확인합니다.")


@st.cache_data
def load_data():
    main_file = Path("data/merged_sales_weather.csv")
    sample_file = Path("data/sample/merged_sales_weather.csv")

    if main_file.exists():
        file_path = main_file
    elif sample_file.exists():
        file_path = sample_file
    else:
        st.error("데이터 파일을 찾을 수 없습니다.")
        st.stop()

    df = pd.read_csv(file_path, encoding="utf-8-sig")
    df["날짜"] = pd.to_datetime(df["날짜"])

    return df


df = load_data()

st.sidebar.header("🔎 분석 조건")

start_date = st.sidebar.date_input(
    "시작 날짜", value=df["날짜"].min().date(),
    min_value=df["날짜"].min().date(),
    max_value=df["날짜"].max().date()
)

end_date = st.sidebar.date_input(
    "종료 날짜", value=df["날짜"].max().date(),
    min_value=df["날짜"].min().date(),
    max_value=df["날짜"].max().date()
)

min_temp = float(df["평균기온"].min())
max_temp = float(df["평균기온"].max())

temp_range = st.sidebar.slider(
    "평균기온 범위 (°C)",
    min_value=min_temp,
    max_value=max_temp,
    value=(min_temp, max_temp)
)

filtered = df[
    (df["날짜"].dt.date >= start_date) &
    (df["날짜"].dt.date <= end_date) &
    (df["평균기온"] >= temp_range[0]) &
    (df["평균기온"] <= temp_range[1])
].copy()

api_result = None

if start_date <= end_date:
    try:
        response = requests.get(
            "http://127.0.0.1:8000/analyze",
            params={
                "start_date": str(start_date),
                "end_date": str(end_date),
                "min_temp": temp_range[0],
                "max_temp": temp_range[1]
            },
            timeout=10
        )
        response.raise_for_status()
        api_result = response.json()

    except requests.RequestException:
        st.error("API 서버에 연결할 수 없습니다.")


if start_date > end_date:
    st.error("시작 날짜는 종료 날짜보다 빠르거나 같아야 합니다.")
elif filtered.empty:
    st.warning("선택한 조건에 해당하는 데이터가 없습니다.")
else:
    st.subheader("📊 분석 결과")

    if api_result is not None:
        st.caption("✅ FastAPI 서버와 연결되었습니다.")
        st.write(
            f"API 분석 일수: {api_result['count']}일 / "
            f"평균 판매량: {api_result['average_ice_sales']}잔"
        )


    col1, col2, col3 = st.columns(3)

    col1.metric("분석 일수", f"{len(filtered):,}일")
    col2.metric(
        "평균 아이스음료 판매량",
        f"{filtered['아이스음료_잔'].mean():.1f}잔"
    )
    col3.metric(
        "평균 매출액",
        f"{filtered['매출액_원'].mean():,.0f}원"
    )

    st.subheader("🌡️ 기온과 아이스음료 판매량")
    chart_data = filtered[
        ["날짜", "아이스음료_잔"]
    ].set_index("날짜")
    st.line_chart(chart_data)

    st.subheader("📋 상세 데이터")
    st.dataframe(filtered, use_container_width=True)

    st.success("분석이 완료되었습니다.")

    st.subheader("🌡️ 기온별 판매량 비교")

    # 20도 이상은 따뜻한 날, 미만은 선선한 날
    hot = filtered[filtered["평균기온"] >= 20]
    cool = filtered[filtered["평균기온"] < 20]

    hot_avg = hot["아이스음료_잔"].mean()
    cool_avg = cool["아이스음료_잔"].mean()

    col1, col2 = st.columns(2)

    col1.metric(
        "20°C 이상 평균 판매량",
        f"{hot_avg:.1f}잔" if not hot.empty else "데이터 없음"
    )

    col2.metric(
        "20°C 미만 평균 판매량",
        f"{cool_avg:.1f}잔" if not cool.empty else "데이터 없음"
    )

    if not hot.empty and not cool.empty and cool_avg > 0:
        ratio = hot_avg / cool_avg

        st.write(f"판매량 비율: {ratio:.2f}배")

        st.subheader("📦 재고 관리 참고 의견")

        if ratio >= 1.2:
            st.info("20°C 이상인 날에는 아이스음료 재고를 더 준비하는 것을 권장합니다.")
        elif ratio <= 0.8:
            st.info("20°C 이상인 날에는 아이스음료 재고를 적게 준비하는 것을 검토할 수 있습니다.")
        else:
            st.info("기온에 따른 판매량 차이가 크지 않아 현재 재고 수준을 유지하는 것을 권장합니다.")
    else:
        st.warning("두 기온 구간의 판매량을 비교할 데이터가 부족합니다.")
