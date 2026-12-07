
# INSPECT
### Operations Intelligence · v2.0

상품 검수 자동화 및 운영 데이터 분석 시스템

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![MCP](https://img.shields.io/badge/MCP-FastMCP-17365D)
![Version](https://img.shields.io/badge/Version-2.0-17365D)

## 1. 프로젝트 개요

INSPECT는 반복적인 상품 검수 업무를 자동화하고,
검수 결과를 기반으로 운영 현황과 데이터 품질을
분석할 수 있도록 구현한 개인 프로젝트입니다.

상품 정보의 누락, 중복, 가격 오류 등을 자동으로
검출하고 검수 결과를 데이터베이스에 저장합니다.
SQL 기반 통계 분석과 MCP 조회 도구를 통해
검수 데이터를 다양한 방식으로 활용할 수 있도록
구성했습니다.

※ 가상 상품 데이터와 예시 검수 규칙을 사용한 PoC이며,
실제 기업의 내부 시스템이나 법적 검수 기준과는 무관합니다.

## 2. 개발 목적

- 반복적인 상품 검수 업무 자동화
- 상품 데이터의 오류 및 누락 검출
- 검수 이력 관리 및 회차별 결과 조회
- 오류 유형과 카테고리별 데이터 품질 분석
- MCP 기반 외부 클라이언트 데이터 조회

## 3. 주요 기능

| 메뉴 | 주요 기능 |
|---|---|
| Overview | 검수 현황 KPI 및 오류 통계 시각화 |
| 상품 검수 | CSV 업로드, 자동 검수, 오류 검출 |
| 검수 이력 | 실행 이력 저장 및 회차별 결과 조회 |
| 데이터 분석 | 오류 유형 및 카테고리별 실패율 분석 |
| MCP Integration | MCP 서버 구조 및 조회 도구 안내 |

상품명 및 상품 ID 검색, 검수 상태 필터링,
조회 결과 CSV 다운로드 기능을 제공합니다.

## 4. 기술 스택

| 구분 | 기술 | 활용 내용 |
|---|---|---|
| Language | Python | 검수 로직 및 데이터 처리 |
| Database | SQLite | 검수 결과 및 실행 이력 저장 |
| Query | SQL | 오류 통계 및 카테고리별 집계 |
| Data Processing | Pandas | 데이터 가공 및 필터링 |
| Frontend | Streamlit | 운영 대시보드 및 사용자 인터페이스 |
| Visualization | Altair | 막대 차트 및 도넛 차트 |
| Integration | MCP / FastMCP | 외부 클라이언트 데이터 조회 |
| Testing | MCP Inspector | 서버 연결 및 도구 호출 검증 |

## 5. 시스템 아키텍처

```mermaid
flowchart TD
    A[상품 CSV] --> B[Streamlit Web UI]
    B --> C[Python Inspection Engine]
    C --> D[(SQLite Database)]
    D --> E[SQL Analytics]
    E --> B
    F[MCP Inspector] <-->|STDIO| G[FastMCP Server]
    G --> C
```

### 데이터 처리 과정

1. 상품 CSV 업로드
2. Python 기반 검수 규칙 적용
3. 상품별 PASS / FAIL 판정
4. 검수 결과 및 오류 사유 저장
5. SQL 기반 데이터 집계
6. 대시보드 시각화 및 MCP 데이터 조회

## 6. Python 기반 검수 자동화

다음과 같은 예시 검수 규칙을 적용합니다.

- 필수 상품 정보 누락
- 상품 ID 중복
- 유효하지 않은 가격
- 가상 전기용품 인증 정보 누락

하나의 상품에서 복수 오류가 발생할 수 있으며,
상품별 검수 결과와 오류 사유를 확인할 수 있습니다.

## 7. SQL 기반 데이터 분석

검수 실행 단위로 데이터를 저장하고,
검수 회차별 결과를 조회할 수 있도록 구성했습니다.

### 데이터베이스 구조

| 테이블 | 설명 |
|---|---|
| runs | 검수 실행 정보 및 결과 요약 |
| results | 상품별 검수 결과 |
| issues | 상품별 오류 사유 |

### SQL 활용 항목

- 검수 회차별 전체·통과·실패 건수 조회
- GROUP BY 기반 오류 유형별 발생 건수 집계
- 카테고리별 검수 실패 건수 집계
- GROUP_CONCAT을 활용한 상품별 오류 사유 조회
- 검수 이력 및 상품 상세 데이터 조회

## 8. MCP Integration

FastMCP를 사용하여 검수 데이터를 조회할 수 있는
읽기 전용 MCP 서버를 구성했습니다.

### MCP Tools

| Tool | 기능 |
|---|---|
| get_inspection_summary | 검수 결과 요약 조회 |
| get_error_statistics | 오류 유형별 통계 조회 |
| get_failed_products | 검수 실패 상품 및 오류 사유 조회 |
| get_inspection_history | 전체 검수 이력 조회 |
| get_category_statistics | 카테고리별 검수 통계 및 실패율 조회 |

### 검증 결과

- STDIO 방식 MCP 서버 연결
- tools/list를 통한 도구 목록 조회
- tools/call을 통한 도구 호출
- 조회 도구 5종 데이터 반환 확인

MCP Inspector를 통해 서버 연결과 도구 호출을
검증했습니다.

현재 버전은 MCP 서버 구현 및 호출 검증까지
완료했으며, 실제 AI 모델 연동은 향후 확장 범위입니다.

## 9. 샘플 데이터 검수 결과

| 항목 | 결과 |
|---|---:|
| 전체 상품 | 100건 |
| 검수 통과 | 68건 |
| 검수 실패 | 32건 |
| 통과율 | 68% |

가상 상품 데이터를 대상으로 실행한 결과이며,
실제 운영 환경에서 측정한 업무 개선 성과는 아닙니다.

## 10. 실행 방법

Python 3.11 이상 권장

### 가상환경 생성 및 라이브러리 설치

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 웹 애플리케이션 실행

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

접속 주소: http://localhost:8501

상품 검수 메뉴에서 자동 검수를 실행하면
샘플 데이터 100건을 처리할 수 있습니다.

### MCP Inspector 실행

Node.js 설치 환경에서 실행합니다.

```powershell
npx @modelcontextprotocol/inspector
```

MCP 서버 연결 설정:

- Transport: STDIO
- Command: 프로젝트 가상환경의 python.exe 절대 경로
- Arguments: mcp_server.py 절대 경로
- Working Directory: INSPECT 프로젝트 경로

검수 데이터 조회 전 웹에서 자동 검수를 실행하여
검수 이력을 생성해야 합니다.

## 11. 프로젝트 구조

```text
INSPECT/
├── .streamlit/
│   └── config.toml
├── tests/
│   └── test_engine.py
├── app.py
├── engine.py
├── mcp_server.py
├── requirements.txt
├── .gitignore
└── README.md
```

## 12. 프로젝트 수행 및 AI 활용

생성형 AI(ChatGPT)를 활용하여 초기 코드 작성과
기능 개선을 진행했습니다.

프로젝트 요구사항 및 화면 구성 결정,
로컬 실행 환경 구성, 기능 테스트,
오류 확인 및 수정 사항 적용,
MCP 서버 연결과 도구 호출 검증을 수행했습니다.

## 13. 향후 개선 방향

- 실제 AI 모델과 MCP 서버 연동
- 검수 규칙 설정 및 관리 기능
- 외부 시스템 API 연동
- 검수 결과 기반 알림 자동화
- 검수 이력 기반 추세 분석