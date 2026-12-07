import csv, sqlite3, io, math
from collections import Counter
from pathlib import Path
from contextlib import closing
DB=Path(__file__).with_name('inspect.db')
FIELDS=['product_id','name','category','price','certificate']
def sample():
    out=io.StringIO(); w=csv.writer(out); w.writerow(FIELDS)
    for i in range(1,101):
        w.writerow([f'P{i if i!=20 else 19:03}', '' if i%13==0 else f'상품 {i}', '전기용품' if i%3==0 else '생활용품', -1 if i%11==0 else 1000+i*100, '' if i%6==0 else 'DEMO'])
    return out.getvalue()
def inspect(text, db=DB):
    reader=csv.DictReader(io.StringIO(text));
    if not set(FIELDS).issubset(reader.fieldnames or []): raise ValueError('필수 CSV 열: '+', '.join(FIELDS))
    rows=[{k:(r.get(k) or '').strip() for k in FIELDS} for r in reader]; counts=Counter(r['product_id'] for r in rows)
    with closing(sqlite3.connect(db)) as c, c:
        c.executescript('CREATE TABLE IF NOT EXISTS products (id INTEGER PRIMARY KEY, product_id TEXT, name TEXT, category TEXT, price TEXT, certificate TEXT, status TEXT); CREATE TABLE IF NOT EXISTS errors (row_id INTEGER, reason TEXT);')
        c.execute('DELETE FROM errors'); c.execute('DELETE FROM products')
        for i,r in enumerate(rows,1):
            e=[]
            if not all(r[k] for k in ['product_id','name','category']): e.append('필수 정보 누락')
            if r['product_id'] and counts[r['product_id']]>1: e.append('상품 ID 중복')
            try:
                p=float(r['price']); assert math.isfinite(p) and p>0
            except (ValueError,AssertionError): e.append('가격 오류')
            if r['category']=='전기용품' and not r['certificate']: e.append('가상 인증 정보 누락')
            c.execute('INSERT INTO products VALUES (?,?,?,?,?,?,?)',(i,*[r[k] for k in FIELDS],'FAIL' if e else 'PASS'))
            c.executemany('INSERT INTO errors VALUES (?,?)',[(i,x) for x in e])
    return summary(db)
def query(sql, params=(), db=DB):
    with closing(sqlite3.connect(
        f'{Path(db).resolve().as_uri()}?mode=ro',
        uri=True
    )) as c:
        c.row_factory = sqlite3.Row
        return [dict(r) for r in c.execute(sql, params)]
def summary(db=DB):
    return query("SELECT COUNT(*) total, COALESCE(SUM(status='PASS'),0) passed, COALESCE(SUM(status='FAIL'),0) failed FROM products",db=db)[0]
def errors(db=DB):
    return query('SELECT reason, COUNT(*) count FROM errors GROUP BY reason ORDER BY count DESC, reason',db=db)
def failed(limit=20,db=DB):
    return query("SELECT p.product_id,p.name,p.category,GROUP_CONCAT(e.reason, ', ') reasons FROM products p JOIN errors e ON p.id=e.row_id GROUP BY p.id ORDER BY p.id LIMIT ?",(max(1,min(int(limit),100)),),db)

# 1.0v
# if __name__=='__main__':
#     print(inspect(sample())); print(errors())

# INSPECT 2.0 - 검수 이력 관리
HISTORY_DB = Path(__file__).with_name("inspect_v2.db")


def save_run(text, filename="sample.csv", db=HISTORY_DB):
    import tempfile
    from datetime import datetime

    # 기존 검수 로직을 활용하여 임시 DB에 결과 저장
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d) / "stage.db"
        s = inspect(text, tmp)

        if not s["total"]:
            raise ValueError("상품 데이터가 없습니다.")

        products = query("SELECT * FROM products", db=tmp)
        errs = query("SELECT * FROM errors", db=tmp)

    # 검수 이력 관리 테이블 생성
    with sqlite3.connect(db) as c:
        c.executescript("""
            CREATE TABLE IF NOT EXISTS runs (
                id INTEGER PRIMARY KEY,
                created TEXT,
                filename TEXT,
                total INTEGER,
                passed INTEGER,
                failed INTEGER
            );

            CREATE TABLE IF NOT EXISTS results (
                run_id INTEGER,
                row_id INTEGER,
                product_id TEXT,
                name TEXT,
                category TEXT,
                price TEXT,
                certificate TEXT,
                status TEXT,
                PRIMARY KEY (run_id, row_id)
            );

            CREATE TABLE IF NOT EXISTS issues (
                run_id INTEGER,
                row_id INTEGER,
                reason TEXT
            );
        """)

        # 검수 회차 등록
        rid = c.execute(
            """
            INSERT INTO runs
            (created, filename, total, passed, failed)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                datetime.now().isoformat(timespec="seconds"),
                filename,
                s["total"],
                s["passed"],
                s["failed"]
            )
        ).lastrowid

        # 상품별 검수 결과 저장
        c.executemany(
            "INSERT INTO results VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            [
                (rid, p["id"], *[p[k] for k in FIELDS], p["status"])
                for p in products
            ]
        )

        # 상품별 오류 정보 저장
        c.executemany(
            "INSERT INTO issues VALUES (?, ?, ?)",
            [(rid, x["row_id"], x["reason"]) for x in errs]
        )

    return rid


# 전체 검수 이력 조회
def history(db=HISTORY_DB):
    if not Path(db).exists():
        return []

    return query(
        "SELECT * FROM runs ORDER BY id DESC",
        db=db
    )


# 특정 검수 회차 요약 조회
def run_summary(run_id=None, db=HISTORY_DB):
    h = history(db)

    return next(
        (r for r in h if run_id is None or r["id"] == run_id),
        {}
    )


# 오류 유형별 통계
def run_errors(run_id, db=HISTORY_DB):
    return query(
        """
        SELECT reason, COUNT(*) AS count
        FROM issues
        WHERE run_id = ?
        GROUP BY reason
        ORDER BY count DESC
        """,
        (run_id,),
        db
    )


# 상품별 검수 상세 결과
def run_products(run_id, db=HISTORY_DB):
    return query(
        """
        SELECT r.*,
               COALESCE(
                   (
                       SELECT GROUP_CONCAT(i.reason, ', ')
                       FROM issues i
                       WHERE i.run_id = r.run_id
                         AND i.row_id = r.row_id
                   ),
                   ''
               ) AS reasons
        FROM results r
        WHERE run_id = ?
        ORDER BY row_id
        """,
        (run_id,),
        db
    )


# 카테고리별 검수 통계
def categories(run_id, db=HISTORY_DB):
    return query(
        """
        SELECT category,
               COUNT(*) AS total,
               SUM(status = 'FAIL') AS failed
        FROM results
        WHERE run_id = ?
        GROUP BY category
        ORDER BY failed DESC
        """,
        (run_id,),
        db
    )