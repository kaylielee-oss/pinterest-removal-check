import streamlit as st
import pandas as pd
import requests
import time
from io import BytesIO

# 핀터레스트 상태 검증 함수
def check_pinterest_status(url):
    if not isinstance(url, str) or 'pinterest.com/pin/' not in url:
        return "Invalid URL"

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
    }

    try:
        response = requests.get(url, headers=headers, timeout=10, allow_redirects=True)
        pin_id = url.strip('/').split('/')[-1]

        if response.status_code == 200 and pin_id in response.url:
            if 'pinterestapp:pin' in response.text or 'og:title' in response.text:
                return "Active"
        
        return "Dead"
    except:
        return "Error"

# Streamlit 설정
st.set_page_config(page_title="Pinterest URL Checker", layout="wide")
st.title("📌 핀터레스트 URL 상태 확인 도구")
st.write("C열(URL)을 분석하여 **D열**에 결과를 바로 기록합니다.")

uploaded_file = st.file_uploader("CSV 파일을 선택하세요", type=["csv"])

if uploaded_file is not None:
    # 한글 깨짐 방지를 위한 인코딩 설정
    try:
        df = pd.read_csv(uploaded_file, encoding='utf-8-sig')
    except:
        df = pd.read_csv(uploaded_file, encoding='cp949')
    
    if len(df.columns) < 14:
        st.error("파일의 열 개수가 부족합니다. (최소 N열까지 필요)")
    else:
        st.success("파일 업로드 완료!")
        
        if st.button("분석 시작"):
            progress_bar = st.progress(0)
            status_text = st.empty()
            total = len(df)

            for idx in range(total):
                url = df.iloc[idx, 2]       # C열 (인덱스 2)
                platform = str(df.iloc[idx, 13]).lower() # N열 (인덱스 13)

                if 'pinterest' in platform:
                    status = check_pinterest_status(url)
                else:
                    status = "Skipped"
                
                # 핵심: D열(인덱스 3)에 값을 직접 입력
                df.iloc[idx, 3] = status
                
                # 진행도 업데이트
                progress = (idx + 1) / total
                progress_bar.progress(progress)
                status_text.text(f"진행 중: {idx+1}/{total} (현재: {status})")
                time.sleep(0.05) # 속도 최적화

            st.write("### 분석 완료!")
            st.dataframe(df.head(10)) 

            # 다운로드 버튼
            csv_data = df.to_csv(index=False, encoding='utf-8-sig').encode('utf-8-sig')
            st.download_button(
                label="결과 파일(.csv) 다운로드",
                data=csv_data,
                file_name="pinterest_checked_result.csv",
                mime="text/csv"
            )
