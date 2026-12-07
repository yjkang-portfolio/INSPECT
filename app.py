
import streamlit as st
import pandas as pd
import altair as alt
import engine as e

def decode_csv(file):
    raw = file.getvalue()

    for encoding in ("utf-8-sig", "cp949"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue

    raise ValueError("지원하지 않는 CSV 인코딩 형식입니다.")

# 페이지 기본 설정
st.set_page_config(
    page_title="INSPECT | Operations Intelligence",
    layout="wide",
    page_icon="📊"
)

# UI 스타일
st.markdown("""
<style>
[data-testid="stSidebar"] {
    background: #142238;
}
[data-testid="stSidebar"] * {
    color: #e2e8f0 !important;
}
[data-testid="stSidebar"] [role="radiogroup"] {
    gap: 12px;
}
.block-container {
    padding-top: 2.4rem;
    max-width: 1450px;
}
[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e1e7ef;
    border-radius: 14px;
    padding: 20px;
    box-shadow: 0 3px 12px #14223808;
}
[data-testid="stMetricValue"] {
    font-weight: 700;
}
[data-testid="stVerticalBlockBorderWrapper"] {
    background: white;
    border-radius: 14px;
}
h1 {
    letter-spacing: -1.5px;
}
</style>
""", unsafe_allow_html=True)


# 사이드바 메뉴
with st.sidebar:
    st.markdown("## INSPECT.")
    st.caption("OPERATIONS INTELLIGENCE")
    st.divider()

    page = st.radio(
        "WORKSPACE",
        [
            "Overview",
            "상품 검수",
            "검수 이력",
            "데이터 분석",
            "MCP Integration"
        ],
        label_visibility="collapsed"
    )

    st.divider()
    st.caption("v2.0 · Local workspace")


# 페이지별 제목
titles = {
    "Overview": "검수 현황 대시보드",
    "상품 검수": "신규 상품 검수",
    "검수 이력": "검수 이력 관리",
    "데이터 분석": "데이터 품질 분석",
    "MCP Integration": "MCP 데이터 연동"
}

st.caption("WORKSPACE / " + page)
st.title(titles[page])
st.caption(
    "가상 상품 데이터 및 예시 검수 규칙 · "
    "실제 법적 적합성 판단 아님"
)

# 검수 이력 조회
h = e.history()


# 상품 검수 페이지
if page == "상품 검수":

    with st.container(border=True):
        st.subheader("상품 데이터 등록")

        st.download_button(
            "샘플 CSV 다운로드",
            e.sample().encode("utf-8-sig"),
            "products.csv"
        )

        f = st.file_uploader(
            "상품 CSV 업로드",
            type=["csv"]
        )

        st.caption(
            "파일을 선택하지 않으면 "
            "샘플 100건을 검수합니다."
        )

        if st.button("자동 검수 실행", type="primary"):
            try:
                rid = e.save_run(
                    decode_csv(f)
                    if f else e.sample(),
                    f.name if f else "sample.csv"
                )

                st.success(f"검수 완료 · 실행 #{rid}")
                h = e.history()

            except (ValueError, UnicodeError) as ex:
                st.error(str(ex))



# MCP Integration 페이지
if page == "MCP Integration":

    st.info(
        "MCP(Model Context Protocol)를 기반으로 "
        "외부 클라이언트에서 검수 데이터를 조회할 수 있습니다."
    )

    c1, c2, c3 = st.columns(3)

    c1.metric("등록 도구", "5개")
    c2.metric("Transport", "STDIO")
    c3.metric("Access", "Read Only")

    with st.container(border=True):

        st.subheader("MCP 연동 구조")

        st.code(
            "MCP Client (Inspector)\n"
            "        ↕ STDIO\n"
            "MCP Server (FastMCP)\n"
            "        ↓\n"
            "Python Engine\n"
            "        ↓\n"
            "SQLite Database",
            language=None
        )

    with st.container(border=True):

        st.subheader("MCP 조회 도구")

        tools = pd.DataFrame([
            {
                "Tool": "get_inspection_summary",
                "기능": "검수 결과 요약 조회"
            },
            {
                "Tool": "get_error_statistics",
                "기능": "오류 유형별 발생 건수 조회"
            },
            {
                "Tool": "get_failed_products",
                "기능": "검수 실패 상품 및 오류 사유 조회"
            },
            {
                "Tool": "get_inspection_history",
                "기능": "전체 검수 실행 이력 조회"
            },
            {
                "Tool": "get_category_statistics",
                "기능": "카테고리별 검수 실패율 조회"
            }
        ])

        st.dataframe(
            tools,
            hide_index=True,
            width="stretch"
        )

    with st.container(border=True):

        st.subheader("MCP 호출 검증")

        st.markdown(
            "MCP Inspector를 사용하여 서버 연결, "
            "도구 목록 조회 및 데이터 반환을 검증했습니다."
        )

        st.code(
            "npx @modelcontextprotocol/inspector",
            language="bash"
        )

        st.success(
            "MCP 조회 도구 5종 호출 테스트 완료"
        )

    with st.container(border=True):

        st.subheader("AI 활용 시나리오")

        st.markdown("""
        - 최근 검수 결과 및 통과율 요약
        - 주요 오류 유형과 발생 빈도 분석
        - 검수 실패 상품 및 오류 사유 확인
        - 카테고리별 품질 개선 우선순위 파악
        """)

        st.caption(
            "현재 버전은 MCP 서버 구현 및 Inspector 호출 검증까지 "
            "완료했으며, 실제 AI 모델 연동은 향후 확장 범위입니다."
        )

    st.stop()

# 검수 이력이 없는 경우
if not h:
    st.info(
        "아직 검수 이력이 없습니다. "
        "상품 검수 메뉴에서 샘플을 실행하세요."
    )
    st.stop()


# 검수 이력 페이지
if page == "검수 이력":

    st.subheader("전체 검수 이력")

    history_df = pd.DataFrame(h).rename(columns={
        "id": "검수 ID",
        "created": "검수 일시",
        "filename": "파일명",
        "total": "전체",
        "passed": "통과",
        "failed": "실패"
    })

    st.dataframe(
        history_df,
        hide_index=True,
        width="stretch"
    )


# 검수 회차 선택
ids = [r["id"] for r in h]

labels = {
    r["id"]: (
        f"#{r['id']} · "
        f"{r['created']} · "
        f"{r['filename']}"
    )
    for r in h
}

rid = st.selectbox(
    "검수 실행 선택",
    ids,
    format_func=lambda x: labels[x]
)

s = e.run_summary(rid)


# KPI 및 차트
if page in ("Overview", "상품 검수", "데이터 분석"):

    pass_rate = (
        100 * s["passed"] / s["total"]
        if s["total"] else 0
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("전체 상품", s["total"])
    c2.metric("검수 통과", s["passed"])
    c3.metric("검수 실패", s["failed"])
    c4.metric("통과율", f"{pass_rate:.1f}%")

    left, right = st.columns([1.6, 1])

    # 오류 유형별 막대 차트
    with left:
        with st.container(border=True):

            st.subheader("오류 유형별 분석")

            d = pd.DataFrame(e.run_errors(rid))

            if d.empty:
                st.success("오류 없음")

            else:
                chart = (
                    alt.Chart(d)
                    .mark_bar(
                        cornerRadiusEnd=5,
                        color="#5379D9"
                    )
                    .encode(
                        x=alt.X(
                            "count:Q",
                            title="오류 건수"
                        ),
                        y=alt.Y(
                            "reason:N",
                            sort="-x",
                            title=None
                        ),
                        tooltip=["reason", "count"]
                    )
                    .properties(height=230)
                )

                st.altair_chart(
                    chart,
                    width="stretch"
                )

            st.caption(
                "한 상품에 복수 오류가 "
                "포함될 수 있습니다."
            )

    # 검수 결과 도넛 차트
    with right:
        with st.container(border=True):

            st.subheader("검수 결과 비율")

            d = pd.DataFrame({
                "status": ["통과", "실패"],
                "count": [s["passed"], s["failed"]]
            })

            chart = (
                alt.Chart(d)
                .mark_arc(innerRadius=65)
                .encode(
                    theta="count:Q",
                    color=alt.Color(
                        "status:N",
                        scale=alt.Scale(
                            domain=["통과", "실패"],
                            range=["#20A58B", "#E87970"]
                        ),
                        legend=alt.Legend(title=None)
                    ),
                    tooltip=["status", "count"]
                )
                .properties(height=230)
            )

            st.altair_chart(
                chart,
                width="stretch"
            )


# 카테고리별 데이터 분석
if page == "데이터 분석":

    st.subheader("카테고리별 검수 현황")

    d = pd.DataFrame(e.categories(rid))

    if not d.empty:

        d["실패율(%)"] = (
            100 * d["failed"] / d["total"]
        ).round(1)

        d = d.rename(columns={
            "category": "카테고리",
            "total": "전체 상품",
            "failed": "실패 건수"
        })

        st.dataframe(
            d,
            hide_index=True,
            width="stretch"
        )


# 상품별 상세 조회
with st.container(border=True):

    st.subheader("상품별 검수 결과")

    d = pd.DataFrame(e.run_products(rid))

    a, b = st.columns([2, 1])

    term = a.text_input("상품명 / ID 검색")

    status = b.selectbox(
        "검수 상태",
        ["전체", "PASS", "FAIL"]
    )

    # 검색 조건
    if term:
        d = d[
            d["name"].str.contains(
                term, case=False, regex=False, na=False
            )
            |
            d["product_id"].str.contains(
                term, case=False, regex=False, na=False
            )
        ]

    # 상태 필터
    if status != "전체":
        d = d[d["status"] == status]

    # 테이블 컬럼 설정
    d = d[[
        "product_id",
        "name",
        "category",
        "price",
        "status",
        "reasons"
    ]].rename(columns={
        "product_id": "상품 ID",
        "name": "상품명",
        "category": "카테고리",
        "price": "가격",
        "status": "검수 상태",
        "reasons": "오류 사유"
    })

    st.caption(f"{len(d)}건 표시")

    st.dataframe(
        d,
        hide_index=True,
        width="stretch"
    )

    st.download_button(
        "조회 결과 CSV 다운로드",
        d.to_csv(index=False).encode("utf-8-sig"),
        "inspection_results.csv"
    )