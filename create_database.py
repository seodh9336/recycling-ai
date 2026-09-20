import sqlite3

# ==========================================
# SQLite 데이터베이스 생성
# ==========================================

DB_PATH = r"D:\ai\recycling-ai\recycling.db"


# 데이터베이스 연결
conn = sqlite3.connect(DB_PATH)

cursor = conn.cursor()


# ==========================================
# 테이블 생성
# ==========================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS disposal_rules (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    region TEXT NOT NULL,
    standard TEXT NOT NULL,
    item TEXT NOT NULL,
    method TEXT NOT NULL,
    note TEXT
)
""")


# ==========================================
# 테스트 데이터
# ==========================================

test_data = [

    (
        "테스트지역",
        "일반",
        "밥상",
        "분리배출 방법 확인 필요",
        "지역별 대형폐기물 기준을 확인하세요."
    ),

    (
        "테스트지역",
        "일반",
        "의자",
        "분리배출 방법 확인 필요",
        "지역별 대형폐기물 기준을 확인하세요."
    ),

    (
        "테스트지역",
        "일반",
        "소파",
        "분리배출 방법 확인 필요",
        "지역별 대형폐기물 기준을 확인하세요."
    ),

    (
        "테스트지역",
        "일반",
        "책상",
        "분리배출 방법 확인 필요",
        "지역별 대형폐기물 기준을 확인하세요."
    )
]


# ==========================================
# 데이터 삽입
# ==========================================

cursor.executemany("""
INSERT INTO disposal_rules
(region, standard, item, method, note)
VALUES (?, ?, ?, ?, ?)
""", test_data)


# 저장
conn.commit()


# ==========================================
# 데이터 확인
# ==========================================

cursor.execute("""
SELECT *
FROM disposal_rules
""")

rows = cursor.fetchall()


print("=" * 60)
print("분리배출 DB 생성 완료")
print("=" * 60)

for row in rows:
    print(row)


# 연결 종료
conn.close()


print()
print("DB 위치:")
print(DB_PATH)