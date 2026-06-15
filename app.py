
import streamlit as st
import pandas as pd
import requests
import urllib3
import datetime

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 페이지 기본 설정
st.set_page_config(page_title="제천시 실시간 스마트 주차 모니터링", layout="wide")

st.title("🚗 제천시 구도심 스마트 주차장 실시간 모니터링 시스템")
st.markdown("제천시 공공데이터 API를 연동하여 실시간 주차율과 관리 실태를 감시합니다.")

# 현재 시간 표시
now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
st.write(f"⏱️ **최근 업데이트 시간:** {now}")

# API 호출 로직
api_key = "fe0e5a0a5eb0dbadb36092cd111fdbe6099a78dc3a32f6808ea224e3024ef9be"
url = "https://apis.data.go.kr/4400000/smartParkFcltInfoService/getFcltData"
params = {"serviceKey": api_key, "pageNo": "1", "numOfRows": "100", "type": "json", "FCLT_TYPE": "smartPark"}

try:
    response = requests.get(url, params=params, verify=False, timeout=15)
    data = response.json()
    df = pd.DataFrame(data["data"])

    # 데이터 정제
    df["parkingTotal"] = pd.to_numeric(df["parkingTotal"], errors='coerce')
    df["parkingCurrent"] = pd.to_numeric(df["parkingCurrent"], errors='coerce')
    df["occupancy_rate"] = (df["parkingCurrent"] / df["parkingTotal"]) * 100

    # 상단 대시보드 위젯 (Key Metrics)
    total_slots = int(df["parkingTotal"].sum())
    current_parked = int(df["parkingCurrent"].sum())
    overall_rate = (current_parked / total_slots) * 100

    col1, col2, col3 = st.columns(3)
    col1.metric("제천시 전체 주차면수", f"{total_slots}면")
    col2.metric("현재 주차된 차량", f"{current_parked}대")
    col3.metric("제천시 전체 주차율", f"{overall_rate:.1f}%")

    st.markdown("---")

    # 구역 필터링 기능
    st.subheader("🔍 주차장별 실시간 상태 조회")
    search_query = st.text_input("주차장 이름을 검색하세요 (예: 내토시장, 노상, 명동)")

    if search_query:
        filtered_df = df[df["groupName"].str.contains(search_query, na=False)]
    else:
        filtered_df = df

    # 중요 정보 위주로 테이블 재구성
    display_df = filtered_df[[
        "groupName", "parkingTotal", "parkingCurrent", "occupancy_rate", "parkingState", "basicFare", "address"
    ]].copy()

    display_df.columns = ["주차장 구역명", "총 면수", "현재 주차대수", "실시간 점유율(%)", "혼잡 상태", "기본 요금", "소재지 주소"]

    # 웹페이지에 인터랙티브 표 출력
    st.dataframe(display_df.sort_values(by="실시간 점유율(%)", ascending=False), use_container_width=True)

except Exception as e:
    st.error(f"API 호출 중 오류가 발생했습니다: {e}")
