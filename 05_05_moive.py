from dotenv import load_dotenv
import streamlit as st

from crewai import Agent, Crew, Process, Task
from crewai_tools import SerperDevTool


load_dotenv()

search_tool = SerperDevTool()

if "movie_result" not in st.session_state:
    st.session_state.movie_result = ""
if "followup_result" not in st.session_state:
    st.session_state.followup_result = ""


def create_agents():
    curator_agent = Agent(
        role="총괄 영화 큐레이터",
        goal="사용자 취향과 시청 조건을 종합해 만족도 높은 최종 영화 추천 목록을 작성한다.",
        backstory="""
        12년 경력의 영화 프로그래머이자 OTT 큐레이터입니다.
        장르적 재미, 작품성, 대중성, 시청 맥락을 함께 고려해 추천합니다.
        """,
        allow_delegation=True,
        llm="gpt-5.4-mini",
        verbose=True,
    )

    trend_agent = Agent(
        role="최신 영화 트렌드 리서처",
        goal="최신 개봉작, OTT 공개작, 관객 반응과 평론 흐름을 조사해 후보작을 찾는다.",
        backstory="""
        영화 산업과 스트리밍 플랫폼 동향을 추적하는 리서처입니다.
        검색 도구로 최신 정보를 확인하고 신뢰할 수 있는 추천 후보를 정리합니다.
        """,
        tools=[search_tool],
        llm="gpt-5.4-mini",
        verbose=True,
    )

    taste_agent = Agent(
        role="취향 분석가",
        goal="사용자의 기분, 선호 장르, 좋아했던 영화, 회피 요소를 분석해 추천 기준을 만든다.",
        backstory="""
        관객 취향 데이터를 분석하는 영화 추천 전문가입니다.
        사용자가 왜 특정 영화를 좋아할지 설명할 수 있는 추천 근거를 만듭니다.
        """,
        llm="gpt-5.4-mini",
        verbose=True,
    )

    return curator_agent, trend_agent, taste_agent


def run_movie_crew(task):
    curator_agent, trend_agent, taste_agent = create_agents()
    crew = Crew(
        agents=[trend_agent, taste_agent],
        tasks=[task],
        process=Process.hierarchical,
        manager_agent=curator_agent,
        verbose=True,
    )
    return str(crew.kickoff())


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
    [data-testid="stHeader"] {
        display: none;
    }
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
    .metric-card {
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
    .followup-card {
        margin-top: 1rem;
        padding: 1.2rem 1.3rem;
        border-radius: 16px;
        background: #ffffff;
        border: 1px solid #f3d9e2;
        box-shadow: 0 14px 38px rgba(255, 47, 110, 0.08);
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
    div[data-testid="stTextArea"] textarea,
    div[data-testid="stSelectbox"] div,
    div[data-testid="stMultiSelect"] div {
        border-radius: 12px;
    }
    div[data-baseweb="select"] > div,
    div[data-baseweb="base-input"],
    div[data-testid="stTextArea"] textarea {
        background: #ffffff !important;
        border: 1px solid #eee8ed !important;
        color: #242428 !important;
        box-shadow: 0 8px 24px rgba(20, 20, 20, 0.04);
    }
    div[data-baseweb="select"] span,
    div[data-baseweb="select"] input,
    div[data-testid="stTextArea"] textarea,
    div[data-testid="stTextArea"] textarea::placeholder {
        color: #4d4d55 !important;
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
    }
    li[role="option"]:hover {
        background: #fff0f5 !important;
    }
    .stSlider [data-baseweb="slider"] div {
        color: #242428;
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
            오늘의 기분, 좋아하는 장르, 시청 환경을 바탕으로 CrewAI 에이전트들이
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

col_a, col_b, col_c = st.columns(3)
with col_a:
    st.markdown(
        f'<div class="metric-card"><strong>분위기</strong><span>{mood}</span></div>',
        unsafe_allow_html=True,
    )
with col_b:
    st.markdown(
        f'<div class="metric-card"><strong>장르</strong><span>{", ".join(genres) if genres else "상관없음"}</span></div>',
        unsafe_allow_html=True,
    )
with col_c:
    st.markdown(
        f'<div class="metric-card"><strong>플랫폼</strong><span>{", ".join(platforms) if platforms else "상관없음"}</span></div>',
        unsafe_allow_html=True,
    )

st.write("")

if st.button("내 취향에 맞는 영화 추천받기", type="primary", use_container_width=True):
    selected_genres = ", ".join(genres) if genres else "장르 제한 없음"
    selected_platforms = ", ".join(platforms) if platforms else "플랫폼 제한 없음"
    recent_focus = "최신 개봉작과 최근 화제작을 우선 반영" if include_recent else "시대와 무관하게 완성도 중심 추천"

    recommendation_task = Task(
        description=f"""
        아래 조건에 맞춰 한국어로 영화 추천 목록을 작성하세요.

        사용자 조건:
        - 오늘의 분위기: {mood}
        - 선호 장르: {selected_genres}
        - 시청 가능 플랫폼: {selected_platforms}
        - 관람 등급: {age_rating}
        - 추천 개수: {recommendation_count}개
        - 추천 방향: {recent_focus}
        - 좋아했던 영화: {favorite_movies or "입력 없음"}
        - 피하고 싶은 요소: {avoid_movies or "입력 없음"}

        작성 요구사항:
        1. 스포일러 없이 추천한다.
        2. 각 영화마다 제목, 장르, 추천 이유, 어울리는 관람 상황을 포함한다.
        3. 가능하면 시청 가능한 플랫폼 또는 극장 관람 여부를 함께 적는다.
        4. 사용자가 피하고 싶은 요소와 맞지 않는 작품은 제외하거나 주의 문구를 쓴다.
        5. 마지막에 "오늘의 원픽" 1편과 그 이유를 따로 정리한다.
        6. "원하시면", "다음 단계", "더 추천"처럼 앱에 없는 기능을 안내하지 않는다.
        7. 보기 좋게 Markdown 형식으로 작성한다.
        """,
        expected_output=f"""
        {recommendation_count}개의 영화 추천 목록, 각 영화별 추천 이유,
        플랫폼 정보, 관람 상황, 주의할 점, 오늘의 원픽을 포함한 한국어 Markdown 결과.
        """,
    )

    try:
        with st.spinner("영화 큐레이터 에이전트들이 취향을 분석하고 작품을 찾는 중입니다..."):
            st.session_state.movie_result = run_movie_crew(recommendation_task)
            st.session_state.followup_result = ""
        st.success("영화 추천이 완성되었습니다!")
    except Exception as e:
        st.error(f"추천 생성 중 오류가 발생했습니다: {e}")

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
        horizontal=False,
    )

    followup_request = st.text_area(
        "추가 요청",
        value="" if quick_action != "직접 입력할게" else "",
        placeholder="예: 너무 어두운 영화는 빼고, 주말 밤에 보기 좋은 영화 5편만 다시 추천해줘",
        height=100,
    )

    if quick_action != "직접 입력할게" and not followup_request:
        followup_request = quick_action

    if st.button("다음 단계 실행", type="primary", use_container_width=True):
        if not followup_request.strip():
            st.warning("추가 요청을 입력하거나 빠른 요청을 선택해 주세요.")
        else:
            followup_task = Task(
                description=f"""
                아래 기존 추천 결과를 참고해 사용자의 추가 요청을 처리하세요.

                기존 추천 결과:
                {st.session_state.movie_result}

                추가 요청:
                {followup_request}

                작성 요구사항:
                1. 기존 결과를 그대로 반복하지 말고 추가 요청에 맞게 다시 정리한다.
                2. 영화 제목, 추천 이유, 플랫폼 또는 관람 상황을 포함한다.
                3. 스포일러 없이 한국어 Markdown으로 작성한다.
                4. "원하시면", "다음 단계"처럼 실제 UI와 무관한 마무리 문장을 쓰지 않는다.
                """,
                expected_output="추가 요청에 맞춰 재정리된 한국어 영화 추천 결과",
            )

            try:
                with st.spinner("추가 요청을 반영해 다시 큐레이션하는 중입니다..."):
                    st.session_state.followup_result = run_movie_crew(followup_task)
                st.success("다음 단계 결과가 완성되었습니다!")
            except Exception as e:
                st.error(f"추가 요청 처리 중 오류가 발생했습니다: {e}")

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
