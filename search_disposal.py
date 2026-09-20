import sqlite3

# ==========================================
# DB 위치
# ==========================================

DB_PATH = r"D:\ai\recycling-ai\recycling.db"


# ==========================================
# 분리배출 정보 검색 함수
# ==========================================

def search_disposal(item, region="테스트지역", standard="일반"):

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute("""
        SELECT item, method, note
        FROM disposal_rules
        WHERE region = ?
        AND standard = ?
        AND item = ?
    """, (
        region,
        standard,
        item
    ))

    result = cursor.fetchone()

    conn.close()

    return result


# ==========================================
# 테스트
# ==========================================

ai_result = "밥상"

print("=" * 60)
print("AI 인식 결과")
print("=" * 60)

print("폐기물:", ai_result)


# DB 검색
result = search_disposal(
    ai_result
)


print()
print("=" * 60)
print("분리배출 안내")
print("=" * 60)


if result:

    item, method, note = result

    print("품목:", item)
    print("배출 방법:", method)
    print("주의사항:", note)

else:

    print("선택한 지역 기준에서 해당 정보를 찾을 수 없습니다.")
    print("일반적인 분리배출 방법을 확인해야 합니다.")