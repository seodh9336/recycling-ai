import sqlite3

DB_PATH = "recycling_test.db"

 

materials = [
    "종이",
    "종이팩",
    "유리병",
    "금속류",
    "무색페트병",
    "플라스틱",
    "비닐류",
    "발포합성수지(스티로폼)",
    "의류",
    "전지류",
    "조명제품",
    "전기전자제품",
    "완구류",
    "폐의약품",
    "폐농약",
    "수은함유 폐기물",
    "폐페인트·광택제·접착제"
]



items = [
    "밥상",
    "서랍장",
    "소파",
    "수납장",
    "싱크대",
    "의자",
    "장롱",
    "책상",
    "침대",
    "협탁",
    "화장대"
]




item_material = {

    "밥상": "플라스틱",

    "서랍장": "플라스틱",

    "소파": "의류",

    "수납장": "플라스틱",

    "싱크대": "금속류",

    "의자": "금속류",

    "장롱": "플라스틱",

    "책상": "금속류",

    "침대": "금속류",

    "협탁": "목재",

    "화장대": "플라스틱"
}



material_methods = {

    "종이":
        "종이류로 분리하여 배출합니다. "
        "테이프, 철핀, 비닐코팅 등 다른 재질은 제거합니다.",

    "종이팩":
        "내용물을 비우고 물로 헹군 후 말려서 "
        "종이팩류로 분리배출합니다.",

    "유리병":
        "내용물을 비우고 이물질을 제거한 후 "
        "유리병류로 배출합니다. "
        "깨지지 않도록 주의합니다.",

    "금속류":
        "내용물을 비우고 다른 재질의 부착물을 "
        "가능한 한 제거한 후 금속류로 배출합니다.",

    "무색페트병":
        "내용물을 비우고 라벨을 제거한 후 "
        "가능한 압착하여 무색페트병으로 배출합니다.",

    "플라스틱":
        "내용물을 비우고 이물질을 제거한 후 "
        "플라스틱류로 배출합니다.",

    "비닐류":
        "내용물을 비우고 이물질을 제거한 후 "
        "비닐류로 배출합니다.",

    "발포합성수지(스티로폼)":
        "내용물과 테이프, 부착물 등을 제거하고 "
        "깨끗한 상태로 배출합니다.",

    "의류":
        "의류수거함 등 지정된 장소에 "
        "깨끗한 상태로 배출합니다.",

    "전지류":
        "일반 생활폐기물과 섞지 않고 "
        "전지류 전용 수거함에 배출합니다.",

    "조명제품":
        "형광등 및 조명제품은 파손되지 않도록 주의하여 "
        "지정된 수거함에 배출합니다.",

    "전기전자제품":
        "전기·전자제품은 일반 재활용품과 구분하여 "
        "전용 수거체계 또는 지정된 배출방법을 이용합니다.",

    "완구류":
        "제품의 재질과 지역별 기준을 확인하여 "
        "재질별 또는 지정된 방법으로 배출합니다.",

    "폐의약품":
        "일반 쓰레기와 섞지 않고 "
        "폐의약품 전용 수거함 등에 배출합니다.",

    "폐농약":
        "일반 생활폐기물과 섞지 않고 "
        "지정된 폐농약 수거체계를 이용합니다.",

    "수은함유 폐기물":
        "일반 생활폐기물과 섞지 않고 "
        "지정된 수거체계를 이용합니다.",

    "폐페인트·광택제·접착제":
        "일반 생활폐기물과 섞지 않고 "
        "해당 지역의 지정된 처리방법을 확인합니다."
}




conn = sqlite3.connect(DB_PATH)

cursor = conn.cursor()




cursor.execute("""
CREATE TABLE IF NOT EXISTS disposal_rules (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    material TEXT NOT NULL,

    item TEXT NOT NULL,

    method TEXT NOT NULL,

    note TEXT
)
""")




cursor.execute(
    "DELETE FROM disposal_rules"
)




count = 0


for item in items:

    # AI 품목에 연결된 기본 재질
    material = item_material.get(
        item,
        "기타"
    )


    # 테스트용 안내문
    method = material_methods.get(
        material,
        "해당 품목의 배출방법을 확인하세요."
    )


    note = (
        f"[테스트 데이터] "
        f"AI가 인식한 '{item}'을(를) "
        f"'{material}' 기준과 연결한 테스트 정보입니다. "
        f"실제 배출 전 지역별 공식 기준을 확인하세요."
    )


    cursor.execute(
        """
        INSERT INTO disposal_rules
        (
            material,
            item,
            method,
            note
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            material,
            item,
            method,
            note
        )
    )


    count += 1




conn.commit()



cursor.execute(
    "SELECT COUNT(*) FROM disposal_rules"
)

total = cursor.fetchone()[0]


print("=" * 60)

print("AI 분리배출 테스트 DB 생성 완료")

print("=" * 60)

print(f"분리배출 기준 수 : {len(materials)}")

print(f"AI 인식 품목 수   : {len(items)}")

print(f"생성된 데이터     : {count}")

print(f"DB 전체 행 수     : {total}")

print("=" * 60)




cursor.execute("""
    SELECT
        material,
        item,
        method
    FROM disposal_rules
""")

rows = cursor.fetchall()


print("\n[생성된 테스트 데이터]")

for row in rows:

    print(
        f"기준: {row[0]} | "
        f"품목: {row[1]}"
    )

    print(
        f"방법: {row[2]}"
    )

    print("-" * 60)




conn.close()

print("\nDB 생성 및 저장 완료")
