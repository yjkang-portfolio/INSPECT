
from mcp.server.fastmcp import FastMCP
import engine as e

# MCP 서버 생성
mcp = FastMCP("INSPECT")


# 1. 검수 결과 요약
@mcp.tool()
def get_inspection_summary(
    run_id: int | None = None
) -> dict:
    """
    Return inspection counts for a specific run.
    If run_id is omitted, return the latest run.
    """
    return e.run_summary(run_id)


# 2. 오류 유형별 통계
@mcp.tool()
def get_error_statistics(
    run_id: int | None = None
) -> list[dict]:
    """
    Return error counts by reason for an inspection run.
    A product may have multiple errors.
    """
    s = e.run_summary(run_id)

    if not s:
        return []

    return e.run_errors(s["id"])


# 3. 검수 실패 상품 조회
@mcp.tool()
def get_failed_products(
    limit: int = 20,
    run_id: int | None = None
) -> list[dict]:
    """
    Return failed products and error reasons.
    Maximum 100 products.
    """
    s = e.run_summary(run_id)

    if not s:
        return []

    limit = max(1, min(limit, 100))

    products = e.run_products(s["id"])

    return [
        p for p in products
        if p["status"] == "FAIL"
    ][:limit]


# 4. 전체 검수 이력 조회
@mcp.tool()
def get_inspection_history() -> list[dict]:
    """
    Return all inspection runs,
    ordered from newest to oldest.
    """
    return e.history()


# 5. 카테고리별 검수 통계
@mcp.tool()
def get_category_statistics(
    run_id: int | None = None
) -> list[dict]:
    """
    Return product counts, failure counts
    and failure rates by category.
    """
    s = e.run_summary(run_id)

    if not s:
        return []

    data = e.categories(s["id"])

    for row in data:
        row["failure_rate"] = round(
            row["failed"] / row["total"] * 100,
            2
        ) if row["total"] else 0

    return data

# MCP 서버 실행
if __name__ == "__main__":
    mcp.run(transport="stdio")