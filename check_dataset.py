import os
import json

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

IMAGE_DIR = os.path.join(BASE_DIR, "data", "jpg")
JSON_DIR = os.path.join(BASE_DIR, "data", "json")

print("=" * 60)
print("JPG 파일 검색 중...")
print("=" * 60)

image_files = {}

for root, dirs, files in os.walk(IMAGE_DIR):
    for file in files:
        if file.lower().endswith((".jpg", ".jpeg", ".png")):
            image_files[file.lower()] = os.path.join(root, file)

print("찾은 이미지:", len(image_files))


print()
print("=" * 60)
print("JSON 파일 검색 중...")
print("=" * 60)

json_files = []

for root, dirs, files in os.walk(JSON_DIR):
    for file in files:
        if file.lower().endswith(".json"):
            json_files.append(os.path.join(root, file))

print("찾은 JSON:", len(json_files))


matched = []
missing = []

for json_path in json_files:

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    file_name = data.get("FILE NAME")

    if not file_name:
        continue

    file_key = file_name.lower()

    if file_key in image_files:
        matched.append(file_name)
    else:
        missing.append((file_name, json_path))

 

print()
print("=" * 60)
print("최종 결과")
print("=" * 60)

print("전체 JSON :", len(json_files))
print("전체 JPG  :", len(image_files))
print("연결 성공 :", len(matched))
print("연결 실패 :", len(missing))



print()
print("=" * 60)
print("연결되지 않은 JPG 파일")
print("=" * 60)

for file_name, json_path in missing[:30]:

    print()
    print("JSON에서 요구하는 파일:", file_name)
    print("JSON 위치:", os.path.relpath(json_path, JSON_DIR))


print()
print("=" * 60)
print("확인 완료")
print("=" * 60)
