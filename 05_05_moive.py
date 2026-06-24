import os

import requests
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()

if "movie_result" not in st.session_state:
    st.session_state.movie_result = ""
if "followup_result" not in st.session_state:
    st.session_state.followup_result = ""


def get_secret(name):
    return st.secrets.get(name, os.getenv(name, ""))


def search_movie_trends(query):
    serper_api_key = get_secret("SERPER_API_KEY")
    if not serper_api_key:
        return "SERPER_API_KEY가 없어 실시간 검색 없이 추천합니다."

    try:
        response = requests.post(
            "https://google.serper.dev/search",
            headers={"X-API-KEY": serper_api_key, "Content-Type": "application/json"},
            json={"q": query, "num": 5, "gl": "kr", "hl": "ko"},
            timeout=12,
        )
        response.raise_for_status()
        items = response.json().get("organic", [])
        if not items:
            return "검색 결과가 없습니다."
        return "\n".join(
            f"- {item.get('title', '')}: {item.get('snippet', '')}"
            for item in items
        )
    except Exception as exc:
        return f"검색 중 오류가 발생해 실시간 검색 없이 추천합니다. 오류: {exc}"


def ask_openai(prompt):
    openai_api_key = get_secret("OPENAI_API_KEY")
    if not openai_api_key:
        raise RuntimeError(
            "OPENAI_API_KEY가 설정되어 있지 않습니다. Streamlit Cloud의 Secrets에 추가해 주세요."
        )

    client = OpenAI(api_key=openai_api_key)
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": (
                    "당신은 왓챠피디아 감성의 영화 큐레이터입니다. "
                    "스포일러 없이 한국어 Markdown으로 간결하고 보기 좋게 추천하세요. "
                    "앱에 없는 버튼이나 다음 단계가 있는 것처럼 말하지 마세요."
                ),
            },
            {"role": "user", "content": prompt},
        ],
        temperature=0.8,
    )
    return response.choices[0].message.content


st.set_page_config(
    page_title="AI 영화 추천 시스템",
    page_icon="🎬",
    layout="wide",
)

st.markdown(
    """
    <style>
    .stApp {
        background:
            radial-gradient(circle at 8% 8%, rgba(255, 47, 110, 0.10), transparent 28%),
            radial-gradient(circle at 92% 12%, rgba(255, 191, 210, 0.22), transparent 30%),
            linear-gradient(180deg, #fff7fa 0%, #ffffff 42%, #f8f8fb 100%);
        color: #202124;
    }
    .block-container {
        padding-top: 1.2rem;
        padding-bottom: 3rem;
        max-width: 1180px;
    }
    [data-testid="stHeader"],
    [data-testid="stToolbar"] {
        display: none;
    }
    [data-testid="stSidebar"] {
        background: #ffffff;
        border-right: 1px solid #f0edf1;
        box-shadow: 8px 0 28px rgba(20, 20, 20, 0.04);
    }
    [data-testid="stSidebar"] * {
        color: #242428;
    }
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span {
        color: #242428 !important;
    }
    .hero {
        padding: 2.1rem 2.3rem;
        border: 1px solid #f4dce5;
        border-radius: 20px;
        background:
            linear-gradient(135deg, rgba(255, 255, 255, 0.96), rgba(255, 244, 248, 0.94)),
            linear-gradient(135deg, #ffffff, #fff0f5);
        box-shadow: 0 22px 60px rgba(255, 47, 110, 0.11);
    }
    .hero h1 {
        font-size: 2.6rem;
        margin: 0 0 0.7rem 0;
        line-height: 1.15;
        color: #17171a;
        letter-spacing: 0;
    }
    .hero p {
        color: #595962;
        font-size: 1.04rem;
        margin: 0;
    }
    .chip-row {
        display: flex;
        flex-wrap: wrap;
        gap: 0.55rem;
        margin-top: 1rem;
    }
    .chip {
        padding: 0.35rem 0.72rem;
        border-radius: 999px;
        background: #fff0f5;
        border: 1px solid #ffd4e1;
        color: #e6195b;
        font-size: 0.88rem;
        font-weight: 700;
    }
    .metric-card,
    .followup-card {
        padding: 1.15rem 1.25rem;
        border-radius: 16px;
        background: #ffffff;
        border: 1px solid #f0edf1;
        box-shadow: 0 12px 34px rgba(20, 20, 20, 0.05);
        height: 100%;
    }
    .metric-card strong {
        display: block;
        color: #ff2f6e;
        font-size: 0.86rem;
        margin-bottom: 0.3rem;
    }
    .metric-card span {
        color: #242428;
        font-size: 1rem;
    }
    .stButton > button {
        border-radius: 999px;
        font-weight: 700;
        min-height: 3rem;
        background: #ff2f6e;
        border: 1px solid #ff2f6e;
        color: #ffffff;
        box-shadow: 0 10px 24px rgba(255, 47, 110, 0.22);
    }
    .stButton > button:hover {
        background: #e91e63;
        border-color: #e91e63;
        color: #ffffff;
    }
    div[data-testid="stDownloadButton"] > button {
        border-radius: 999px;
        border: 1px solid #ffd1df;
        background: #ffffff;
        color: #ff2f6e;
        font-weight: 700;
    }
    div[data-baseweb="select"] > div,
    div[data-baseweb="base-input"],
    div[data-testid="stTextArea"] textarea {
        background: #ffffff !important;
        border: 1px solid #eee8ed !important;
        color: #242428 !important;
        border-radius: 12px !important;
        box-shadow: 0 8px 24px rgba(20, 20, 20, 0.04);
    }
    div[data-baseweb="select"] span,
    div[data-baseweb="select"] input,
    div[data-testid="stTextArea"] textarea,
    div[data-testid="stTextArea"] textarea::placeholder {
        color: #4d4d55 !important;
        -webkit-text-fill-color: #4d4d55 !important;
    }
    div[data-baseweb="select"] svg,
    div[data-baseweb="tag"] svg {
        color: #242428 !important;
        fill: #242428 !important;
    }
    div[data-baseweb="select"] [aria-selected="true"],
    div[data-baseweb="select"] [role="option"],
    div[data-baseweb="menu"] [role="option"] {
        background: #ffffff !important;
        color: #242428 !important;
    }
    div[data-baseweb="select"] [aria-selected="true"] {
        background: #f1f2f5 !important;
    }
    div[data-baseweb="tag"] {
        background: #ffeef4 !important;
        border-radius: 999px !important;
    }
    div[data-baseweb="tag"] span {
        color: #ff2f6e !important;
        font-weight: 700;
    }
    div[data-baseweb="popover"],
    ul[role="listbox"] {
        background: #ffffff !important;
        color: #242428 !important;
    }
    li[role="option"] {
        color: #242428 !important;
        background: #ffffff !important;
    }
    li[role="option"]:hover {
        background: #fff0f5 !important;
    }
    div[data-testid="stSlider"] * {
        color: #242428 !important;
    }
    div[data-testid="stCheckbox"] label,
    div[data-testid="stCheckbox"] p,
    div[data-testid="stCheckbox"] span {
        color: #242428 !important;
    }
    div[data-testid="stRadio"] label,
    div[data-testid="stRadio"] p,
    div[data-testid="stRadio"] span,
    div[data-testid="stRadio"] div[role="radiogroup"] * {
        color: #242428 !important;
        -webkit-text-fill-color: #242428 !important;
    }
    div[data-testid="stRadio"] div[role="radiogroup"] label {
        background: transparent !important;
    }
    div[data-testid="stRadio"] svg {
        color: #ff4b4b !important;
        fill: #ff4b4b !important;
    }
    div[data-testid="stMarkdownContainer"] h2,
    div[data-testid="stMarkdownContainer"] h3 {
        color: #242428;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
        <h1>🎬 AI 영화 추천 시스템</h1>
        <p>
            오늘의 기분, 좋아하는 장르, 시청 환경을 바탕으로
            최신 트렌드와 작품 정보를 조합해 맞춤형 영화 리스트를 만들어줍니다.
        </p>
        <div class="chip-row">
            <span class="chip">취향 분석</span>
            <span class="chip">최신 영화 검색</span>
            <span class="chip">OTT 추천</span>
            <span class="chip">스포일러 없는 설명</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.write("")

with st.sidebar:
    st.header("추천 조건")

    mood = st.selectbox(
        "오늘 보고 싶은 분위기",
        [
            "가볍고 유쾌한 영화",
            "몰입감 강한 영화",
            "감동적인 영화",
            "긴장감 있는 영화",
            "생각할 거리가 많은 영화",
            "연인/가족/친구와 보기 좋은 영화",
        ],
    )

    genres = st.multiselect(
        "선호 장르",
        [
            "액션",
            "코미디",
            "로맨스",
            "스릴러",
            "공포",
            "SF",
            "판타지",
            "드라마",
            "범죄",
            "애니메이션",
            "다큐멘터리",
        ],
        default=["SF", "스릴러"],
    )

    platforms = st.multiselect(
        "볼 수 있는 플랫폼",
        ["넷플릭스", "디즈니+", "티빙", "웨이브", "쿠팡플레이", "왓챠", "극장", "상관없음"],
        default=["넷플릭스", "극장"],
    )

    age_rating = st.selectbox(
        "관람 등급",
        ["전체 관람가", "12세 이상", "15세 이상", "청소년 관람불가도 괜찮음"],
        index=2,
    )

    recommendation_count = st.slider("추천 개수", min_value=3, max_value=10, value=5)
    include_recent = st.checkbox("최신 개봉/화제작 중심으로 추천", value=True)

st.subheader("추가 취향")

col1, col2 = st.columns(2)

with col1:
    favorite_movies = st.text_area(
        "좋아했던 영화",
        placeholder="예: 인터스텔라, 기생충, 라라랜드",
        height=110,
    )

with col2:
    avoid_movies = st.text_area(
        "피하고 싶은 요소",
        placeholder="예: 잔인한 장면, 너무 긴 러닝타임, 느린 전개",
        height=110,
    )

selected_genres = ", ".join(genres) if genres else "장르 제한 없음"
selected_platforms = ", ".join(platforms) if platforms else "플랫폼 제한 없음"
recent_focus = "최신 개봉작과 최근 화제작 우선" if include_recent else "시대와 무관하게 완성도 중심"

col_a, col_b, col_c = st.columns(3)
with col_a:
    st.markdown(
        f'<div class="metric-card"><strong>분위기</strong><span>{mood}</span></div>',
        unsafe_allow_html=True,
    )
with col_b:
    st.markdown(
        f'<div class="metric-card"><strong>장르</strong><span>{selected_genres}</span></div>',
        unsafe_allow_html=True,
    )
with col_c:
    st.markdown(
        f'<div class="metric-card"><strong>플랫폼</strong><span>{selected_platforms}</span></div>',
        unsafe_allow_html=True,
    )

st.write("")

if st.button("내 취향에 맞는 영화 추천받기", type="primary", use_container_width=True):
    search_context = search_movie_trends(
        f"2026 한국 최신 영화 OTT 추천 {selected_genres} {selected_platforms}"
    )
    prompt = f"""
    아래 조건에 맞춰 영화 {recommendation_count}편을 추천해 주세요.

    사용자 조건:
    - 오늘의 분위기: {mood}
    - 선호 장르: {selected_genres}
    - 시청 가능 플랫폼: {selected_platforms}
    - 관람 등급: {age_rating}
    - 추천 방향: {recent_focus}
    - 좋아했던 영화: {favorite_movies or "입력 없음"}
    - 피하고 싶은 요소: {avoid_movies or "입력 없음"}

    참고할 최신 검색 정보:
    {search_context}

    작성 형식:
    1. 영화별로 제목, 장르, 추천 이유, 보기 좋은 상황, 플랫폼 정보를 적어 주세요.
    2. 피하고 싶은 요소가 있을 경우 주의 문구를 짧게 적어 주세요.
    3. 마지막에 "오늘의 원픽" 1편을 골라 주세요.
    4. 스포일러는 쓰지 마세요.
    """

    try:
        with st.spinner("취향을 분석하고 작품을 고르는 중입니다..."):
            st.session_state.movie_result = ask_openai(prompt)
            st.session_state.followup_result = ""
        st.success("영화 추천이 완성되었습니다!")
    except Exception as exc:
        st.error(str(exc))

if st.session_state.movie_result:
    st.markdown("## 추천 결과")
    with st.container(border=True):
        st.markdown(st.session_state.movie_result)

    st.download_button(
        label="추천 결과 다운로드",
        data=st.session_state.movie_result,
        file_name="movie_recommendations.txt",
        mime="text/plain",
        use_container_width=True,
    )

    st.markdown(
        """
        <div class="followup-card">
            <h3>다음 단계</h3>
            <p>추천 결과가 마음에 안 들거나 조건을 더 좁히고 싶다면 아래에 요청을 입력하세요.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    quick_action = st.radio(
        "빠른 요청",
        [
            "넷플릭스에서 바로 볼 수 있는 작품만 다시 추려줘",
            "라라랜드 감성에 가까운 영화만 따로 추천해줘",
            "가족과 보기 좋은 영화만 다시 골라줘",
            "직접 입력할게",
        ],
    )

    followup_request = st.text_area(
        "추가 요청",
        placeholder="예: 너무 어두운 영화는 빼고, 주말 밤에 보기 좋은 영화 5편만 다시 추천해줘",
        height=100,
    )

    if quick_action != "직접 입력할게" and not followup_request:
        followup_request = quick_action

    if st.button("다음 단계 실행", type="primary", use_container_width=True):
        if not followup_request.strip():
            st.warning("추가 요청을 입력하거나 빠른 요청을 선택해 주세요.")
        else:
            prompt = f"""
            기존 추천 결과:
            {st.session_state.movie_result}

            추가 요청:
            {followup_request}

            기존 결과를 그대로 반복하지 말고, 추가 요청에 맞춰 영화 추천을 다시 정리해 주세요.
            영화 제목, 추천 이유, 플랫폼 또는 관람 상황을 포함하고 스포일러는 쓰지 마세요.
            """
            try:
                with st.spinner("추가 요청을 반영해 다시 큐레이션하는 중입니다..."):
                    st.session_state.followup_result = ask_openai(prompt)
                st.success("다음 단계 결과가 완성되었습니다!")
            except Exception as exc:
                st.error(str(exc))

if st.session_state.followup_result:
    st.markdown("## 다음 단계 결과")
    with st.container(border=True):
        st.markdown(st.session_state.followup_result)

    st.download_button(
        label="다음 단계 결과 다운로드",
        data=st.session_state.followup_result,
        file_name="movie_followup_recommendations.txt",
        mime="text/plain",
        use_container_width=True,
    )
