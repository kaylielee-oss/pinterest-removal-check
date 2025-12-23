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
        # 리디렉션 추적 (allow_redirects=True)
        response = requests.get(url, headers=headers, timeout=10, allow_redirects=True)
        
        # 원본 Pin ID 추출
        pin_id = url.strip('/').split('/')[-1]

        # 검증 로직: 상태코드 200 + URL 유지 + 메타데이터 존재
        if response.status_code == 200 and pin_id in response.url:
            if 'pinterestapp:pin' in response.text or 'og:title' in response.text:
                return "Active"
        
        return "Dead"
    except:
        return "Error"

# Streamlit 웹 화면 구성
st.set_page_config(page_title="Pinterest URL Checker", layout="wide")

st.title("📌 핀터레스트 URL 상태 확인 도구")
st.write("CSV 파일을 업로드하면 C열(URL)과 N열(Platform)을 분석하여 활성 여부를 확인합니다.")

# 파일 업로드
uploaded_file = st.file_uploader("CSV 파일을 선택하세요", type=["csv"])

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    
    # 컬럼 인덱스 설정 (C=2, N=13)
    if len(df.columns) < 14:
        st.error("파일의 열 개수가 부족합니다. (최소 14개 열 필요)")
    else:
        st.success("파일 업로드 완료! 분석을 시작하려면 아래 버튼을 누르세요.")
        
        if st.button("분석 시작"):
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            results = []
            total = len(df)

            for idx, row in df.iterrows():
                url = row[df.columns[2]]      # C열
                platform = str(row[df.columns[13]]).lower() # N열

                if 'pinterest' in platform:
                    status = check_pinterest_status(url)
                    results.append(status)
                else:
                    results.append("Skipped")
                
                # 진행도 표시
                progress = (idx + 1) / total
                progress_bar.progress(progress)
                status_text.text(f"진행 중: {idx+1}/{total} (현재: {status})")
                time.sleep(0.1)

            df['Check_Result'] = results
            st.write("### 분석 완료!")
            st.dataframe(df.head(10)) # 결과 상위 10개 미리보기

            # 결과 다운로드 버튼
            csv_data = df.to_csv(index=False, encoding='utf-8-sig').encode('utf-8-sig')
            st.download_button(
                label="결과 파일(.csv) 다운로드",
                data=csv_data,
                file_name="pinterest_result.csv",
                mime="text/csv"
            )
