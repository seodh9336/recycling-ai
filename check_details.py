import os
import json
from collections import Counter

# ==========================================
# 생활폐기물 세부 품목 확인
# ==========================================

IMAGE_DIR = r"D:\ai\data\jpg"
JSON_DIR = r"D:\ai\data\json"


# ------------------------------------------
# JPG 파일 목록
# ------------------------------------------

image_files = {}

for root, dirs, files in os.walk(IMAGE_DIR):

    for file in files:

        if file.lower().endswith((".jpg", ".jpeg", ".png")):

            image_files[file.lower()] = os.path.join(
                root,
                file
            )


# ------------------------------------------
# JSON 파일 목록
# ------------------------------------------

json_files = []

for root, dirs, files in os.walk(JSON_DIR):

    for file in files:

        if file.lower().endswith(".json"):

            json_files.append(
                os.path.join(root, file)
            )


# ------------------------------------------
# CLASS / DETAILS 개수
# ------------------------------------------

class_counter = Counter()
details_counter = Counter()

matched_count = 0


for json_path in json_files:

    try:

        with open(
            json_path,
            "r",
            encoding="utf-8"
        ) as f:

            data = json.load(f)


        file_name = data.get("FILE NAME")

        if not file_name:
            continue


        # JPG가 실제로 존재하는 경우만 계산
        if file_name.lower() not in image_files:
            continue


        bounding = data.get("Bounding", [])

        if not bounding:
            continue


        # 첫 번째 객체
        obj = bounding[0]

        class_name = obj.get("CLASS")
        details = obj.get("DETAILS")


        if class_name:
            class_counter[class_name] += 1

        if details:
            details_counter[details] += 1

        matched_count += 1


    except Exception as e:

        print("오류:", json_path)
        print(e)


# ------------------------------------------
# 결과
# ------------------------------------------

print()
print("=" * 60)
print("사용 가능한 이미지-JSON 데이터")
print("=" * 60)

print("연결 성공:", matched_count)


print()
print("=" * 60)
print("CLASS")
print("=" * 60)

for name, count in class_counter.most_common():

    print(f"{name:20} : {count}")


print()
print("=" * 60)
print("DETAILS - 세부 품목")
print("=" * 60)

for name, count in details_counter.most_common():

    print(f"{name:20} : {count}")


print()
print("=" * 60)
print("세부 품목 종류 수:", len(details_counter))
print("=" * 60)