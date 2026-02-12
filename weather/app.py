import streamlit as st
import requests
import numpy as np
from datetime import datetime, timedelta
import plotly.graph_objects as go

st.set_page_config(page_title="날씨 확인 앱", layout="wide", initial_sidebar_state="expanded")

# Custom CSS for better styling
st.markdown("""
    <style>
    .big-title {
        font-size: 72px;
        font-weight: bold;
        text-align: center;
        margin: 20px 0;
        color: #2c3e50;
    }
    .wind-big {
        font-size: 48px;
        font-weight: bold;
        text-align: center;
        color: #3498db;
        padding: 20px;
    }
    .direction-big {
        font-size: 48px;
        font-weight: bold;
        text-align: center;
        color: #e74c3c;
        padding: 20px;
    }
    .time-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 15px;
        color: white;
        font-size: 28px;
        font-weight: bold;
        text-align: center;
        margin: 20px 0;
    }
    .wind-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 30px;
        border-radius: 15px;
        color: white;
        margin: 15px 0;
    }
    .wind-label {
        font-size: 24px;
        font-weight: bold;
        margin-bottom: 10px;
    }
    .wind-value {
        font-size: 52px;
        font-weight: bold;
        text-align: center;
    }
    .direction-label {
        font-size: 24px;
        font-weight: bold;
        margin-bottom: 10px;
    }
    .direction-value {
        font-size: 52px;
        font-weight: bold;
        text-align: center;
    }
    .hot-message {
        background-color: #ff6b6b;
        padding: 20px;
        border-radius: 15px;
        color: white;
        font-size: 28px;
        font-weight: bold;
        text-align: center;
    }
    .cold-message {
        background-color: #4ecdc4;
        padding: 20px;
        border-radius: 15px;
        color: white;
        font-size: 28px;
        font-weight: bold;
        text-align: center;
    }
    .normal-message {
        background-color: #95e1d3;
        padding: 20px;
        border-radius: 15px;
        color: white;
        font-size: 28px;
        font-weight: bold;
        text-align: center;
    }
    .info-card {
        background-color: #f8f9fa;
        padding: 20px;
        border-radius: 12px;
        margin: 10px 0;
        border-left: 5px solid #667eea;
    }
    .info-card-title {
        font-size: 22px;
        font-weight: bold;
        color: #2c3e50;
    }
    .info-card-value {
        font-size: 28px;
        color: #667eea;
        font-weight: bold;
        margin-top: 10px;
    }
    .temperature-display {
        font-size: 72px;
        font-weight: bold;
        text-align: center;
        color: #e74c3c;
        margin: 20px 0;
    }
    </style>
""", unsafe_allow_html=True)

st.title("🌤️ 날씨 확인 앱")

# API 키 및 도시 입력을 위한 사이드바

st.sidebar.header("⚙️ 필요한 정보 입력")

# 1. 우선 secrets.toml에 키가 있는지 확인
if "WEATHER_API_KEY" in st.secrets and st.secrets["WEATHER_API_KEY"]:
    # 키가 있으면 변수에 할당하고 UI는 성공 메시지만 표시
    api_key = st.secrets["WEATHER_API_KEY"]
    st.sidebar.success("🔒 시스템에서 API 키를 불러왔습니다.")
else:
    # 2. 키가 없을 때만 입력창을 생성
    api_key = st.sidebar.text_input(
        "API Key 입력", 
        type="password", 
        help="OpenWeatherMap API 키를 입력하세요."
    )
    st.sidebar.info("💡 `.streamlit/secrets.toml`에 키를 저장하면 이 창이 사라집니다.")

# 도시 이름 입력창은 항상 유지
city_name = st.sidebar.text_input(
    "🏙️ 도시 이름 (영문):",
    placeholder="예: Seoul, London, Tokyo"
)
# OpenWeatherMap API endpoint
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"

def get_wind_direction_korean(degrees):
    """Convert wind direction in degrees to Korean cardinal direction."""
    directions = {
        "N": "북",
        "NE": "북동",
        "E": "동",
        "SE": "남동",
        "S": "남",
        "SW": "남서",
        "W": "서",
        "NW": "북서"
    }
    
    english_dirs = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
                    "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]
    index = round(degrees / 22.5) % 16
    english_dir = english_dirs[index]
    
    # Get main direction
    main_dir = english_dir.replace("N", "").replace("E", "").replace("S", "").replace("W", "")
    if not main_dir:
        main_dir = english_dir
    
    # Simplified mapping
    if "N" in english_dir and "E" in english_dir:
        return "북동"
    elif "S" in english_dir and "E" in english_dir:
        return "남동"
    elif "S" in english_dir and "W" in english_dir:
        return "남서"
    elif "N" in english_dir and "W" in english_dir:
        return "북서"
    elif english_dir == "N":
        return "북"
    elif english_dir == "E":
        return "동"
    elif english_dir == "S":
        return "남"
    elif english_dir == "W":
        return "서"
    else:
        return "북동"

def calculate_wind_chill(temp_c, wind_speed_kmh):
    """체감 온도 계산"""
    if wind_speed_kmh < 1:
        return round(temp_c, 1)
    
    temp_fahrenheit = (temp_c * 9/5) + 32
    wind_speed_mph = wind_speed_kmh * 0.621371
    
    if wind_speed_mph > 3:
        wind_chill_f = 35.74 + 0.6215*temp_fahrenheit - 35.75*(wind_speed_mph**0.16) + 0.4275*temp_fahrenheit*(wind_speed_mph**0.16)
        wind_chill_c = (wind_chill_f - 32) * 5/9
    else:
        wind_chill_c = temp_c
    
    return round(wind_chill_c, 1)

def predict_wind_by_time(current_speed, current_direction, hours):
    """특정 시간 후의 풍속과 풍향 예측"""
    # 시간에 따른 풍속 변화 (±20%)
    variation = np.sin(hours / 6 * np.pi) * 0.2
    predicted_speed = max(0, current_speed * (1 + variation))
    
    # 풍향 변화 (±45도)
    direction_change = np.cos(hours / 6 * np.pi) * 45
    predicted_direction = (current_direction + direction_change) % 360
    
    return round(predicted_speed, 2), round(predicted_direction, 0)

def create_simple_compass(wind_deg, wind_speed_kmh):
    """간단한 나침반 시각화"""
    fig = go.Figure()
    
    wind_rad = np.radians(wind_deg)
    
    # 나침반 원
    theta = np.linspace(0, 2*np.pi, 100)
    for radius in [1, 2, 3]:
        x = radius * np.cos(theta)
        y = radius * np.sin(theta)
        fig.add_trace(go.Scatter(
            x=x, y=y,
            mode='lines',
            line=dict(color='rgba(100, 150, 200, 0.3)', width=1),
            showlegend=False,
            hoverinfo='skip'
        ))
    
    # 주요 방향
    directions = ['북\n(N)', '동\n(E)', '남\n(S)', '서\n(W)']
    angles = [0, 90, 180, 270]
    for direction, angle in zip(directions, angles):
        rad = np.radians(angle)
        x = 3.5 * np.cos(rad)
        y = 3.5 * np.sin(rad)
        fig.add_annotation(
            x=x, y=y,
            text=direction,
            showarrow=False,
            font=dict(size=16, color='#2c3e50', family="Arial Black")
        )
    
    # 풍향 화살표
    arrow_length = min(wind_speed_kmh / 3, 2.5)
    arrow_x = arrow_length * np.cos(wind_rad)
    arrow_y = arrow_length * np.sin(wind_rad)
    
    fig.add_trace(go.Scatter(
        x=[0, arrow_x],
        y=[0, arrow_y],
        mode='lines+markers',
        line=dict(color='#e74c3c', width=5),
        marker=dict(size=[15, 20], color=['#e74c3c', '#c0392b']),
        showlegend=False,
        hoverinfo='skip'
    ))
    
    # 풍속 표시 원
    speed_radius = min(wind_speed_kmh / 4, 2)
    x_circle = speed_radius * np.cos(theta)
    y_circle = speed_radius * np.sin(theta)
    fig.add_trace(go.Scatter(
        x=x_circle, y=y_circle,
        mode='lines',
        line=dict(color='rgba(230, 126, 34, 0.5)', width=2, dash='dash'),
        fill='toself',
        fillcolor='rgba(230, 126, 34, 0.1)',
        showlegend=False,
        hoverinfo='skip'
    ))
    
    fig.update_layout(
        showlegend=False,
        hovermode='closest',
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-5, 5]),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-5, 5]),
        plot_bgcolor='rgba(240, 248, 255, 0.9)',
        height=500,
        margin=dict(l=20, r=20, t=30, b=20)
    )
    
    return fig

def fetch_weather(city, api_key):
    """날씨 API 호출"""
    try:
        params = {
            "q": city,
            "appid": api_key,
            "units": "metric"
        }
        response = requests.get(BASE_URL, params=params)
        
        if response.status_code == 200:
            return response.json()
        elif response.status_code == 401:
            st.error("❌ API 키가 잘못되었습니다. 다시 확인해주세요.")
            return None
        elif response.status_code == 404:
            st.error(f"❌ '{city}'를 찾을 수 없습니다. 영문 도시명을 다시 확인해주세요.")
            return None
        else:
            st.error(f"❌ 오류 발생. 잠시 후 다시 시도해주세요.")
            return None
    except Exception as e:
        st.error(f"❌ 연결 오류: {str(e)}")
        return None

# Main content
if api_key and city_name:
    weather_data = fetch_weather(city_name, api_key)
    
    if weather_data:
        # 날씨 정보 추출
        city = weather_data.get("name", "Unknown")
        country = weather_data.get("sys", {}).get("country", "")
        weather_description = weather_data.get("weather", [{}])[0].get("main", "Unknown")
        weather_detail = weather_data.get("weather", [{}])[0].get("description", "").capitalize()
        temp = weather_data.get("main", {}).get("temp", 0)
        feels_like = weather_data.get("main", {}).get("feels_like", temp)
        humidity = weather_data.get("main", {}).get("humidity", 0)
        pressure = weather_data.get("main", {}).get("pressure", 0)
        wind_speed = weather_data.get("wind", {}).get("speed", 0)  # m/s
        wind_deg = weather_data.get("wind", {}).get("deg", 0)
        wind_speed_kmh = wind_speed * 3.6  # m/s to km/h
        
        # 체감 온도 계산
        wind_chill = calculate_wind_chill(temp, wind_speed_kmh)
        
        # 타이틀
        st.markdown(f'<div style="text-align: center; margin: 30px 0;">',
                   unsafe_allow_html=True)
        st.markdown(f'<h1 style="text-align: center; color: #2c3e50; margin: 0;">📍 {city}, {country}</h1>',
                   unsafe_allow_html=True)
        st.markdown(f'<p style="text-align: center; color: #7f8c8d; font-size: 18px;">{datetime.now().strftime("%Y년 %m월 %d일 %H:%M")}</p>',
                   unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 현재 온도 표시
        st.markdown(f'<div class="temperature-display">{temp:.0f}°C</div>',
                   unsafe_allow_html=True)
        st.markdown(f'<p style="text-align: center; font-size: 20px; color: #7f8c8d;">{weather_description} - {weather_detail}</p>',
                   unsafe_allow_html=True)
        
        st.markdown("---")
        
        # 온도 기반 옷차림 추천
        if temp >= 28:
            st.markdown('<div class="hot-message">☀️ 매우 덥습니다! 가볍고 통풍이 잘 되는 옷을 입으세요!</div>',
                       unsafe_allow_html=True)
        elif temp <= 10:
            st.markdown('<div class="cold-message">❄️ 매우 춥습니다! 따뜨한 옷과 스카프를 챙기세요!</div>',
                       unsafe_allow_html=True)
        else:
            st.markdown('<div class="normal-message">😊 쾌적한 날씨! 야외 활동하기 좋습니다!</div>',
                       unsafe_allow_html=True)
        
        st.markdown("---")
        
        # 시간 선택
        st.subheader("⏰ 시간을 선택하세요")
        selected_time = st.slider(
            "몇 시간 후의 풍속과 풍향을 보고 싶으신가요?",
            min_value=0,
            max_value=6,
            value=0,
            step=1,
            format="%d시간"
        )
        
        # 선택된 시간의 예측 데이터
        if selected_time == 0:
            display_speed = wind_speed_kmh
            display_direction = wind_deg
            time_text = "지금"
        else:
            display_speed, display_direction = predict_wind_by_time(wind_speed_kmh, wind_deg, selected_time)
            time_text = f"{selected_time}시간 후"
        
        # 시간 표시 박스
        st.markdown(f'<div class="time-box">⏰ {time_text}</div>',
                   unsafe_allow_html=True)
        
        st.markdown("---")
        
        # 풍속과 풍향을 크게 표시
        col_speed, col_direction = st.columns(2)
        
        with col_speed:
            st.markdown(f'<div class="wind-box">'
                       f'<div class="wind-label">💨 풍속</div>'
                       f'<div class="wind-value">{display_speed:.1f}</div>'
                       f'<div style="text-align: center; font-size: 24px; margin-top: 10px;">km/h</div>'
                       f'</div>', unsafe_allow_html=True)
        
        with col_direction:
            direction_korean = get_wind_direction_korean(display_direction)
            st.markdown(f'<div class="wind-box">'
                       f'<div class="direction-label">🧭 풍향</div>'
                       f'<div class="direction-value">{direction_korean}</div>'
                       f'<div style="text-align: center; font-size: 24px; margin-top: 10px;">{display_direction:.0f}°</div>'
                       f'</div>', unsafe_allow_html=True)
        
        # 나침반 시각화
        st.markdown("---")
        st.subheader("🗺️ 풍향 나침반")
        st.plotly_chart(create_simple_compass(display_direction, display_speed), use_container_width=True)
        
        st.markdown("---")
        
        # 상세 정보
        st.subheader("📊 더 많은 정보")
        
        info_col1, info_col2, info_col3 = st.columns(3)
        
        with info_col1:
            st.markdown(f'<div class="info-card">'
                       f'<div class="info-card-title">💧 습도</div>'
                       f'<div class="info-card-value">{humidity}%</div>'
                       f'</div>', unsafe_allow_html=True)
        
        with info_col2:
            st.markdown(f'<div class="info-card">'
                       f'<div class="info-card-title">🌡️ 체감 온도</div>'
                       f'<div class="info-card-value">{wind_chill:.1f}°C</div>'
                       f'</div>', unsafe_allow_html=True)
        
        with info_col3:
            st.markdown(f'<div class="info-card">'
                       f'<div class="info-card-title">🔽 기압</div>'
                       f'<div class="info-card-value">{pressure} hPa</div>'
                       f'</div>', unsafe_allow_html=True)

else:
    st.markdown("---")
    st.markdown("""
    ### 👋 시작하기
    
    왼쪽 사이드바에서:
    1. **🔑 API 키** 입력 (openweathermap.org에서 무료로 받을 수 있습니다)
    2. **🏙️ 도시 이름** 입력 (예: Seoul, London, Tokyo)
    
    그러면 실시간 날씨와 풍향을 볼 수 있습니다!
    
    ---
    
    ### 앱의 기능
    - ⏰ **시간대별 풍속 예측** - 슬라이더로 미래 시간의 풍속을 확인
    - 🧭 **풍향 나침반** - 직관적인 나침반으로 바람의 방향 확인
    - 🌡️ **온도별 추천** - 날씨에 맞는 옷차림 제안
    - 📊 **상세 정보** - 습도, 기압, 체감 온도 등
    """)
