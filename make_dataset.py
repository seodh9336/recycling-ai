import os
import json
import random
import shutil
from collections import Counter

# ==========================================
# 경로 설정
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), "data")

# 원본 데이터
IMAGE_DIR = os.path.join(DATA_DIR, "jpg")
JSON_DIR = os.path.join(DATA_DIR, "json")

# 새로 만들 AI 학습 데이터
OUTPUT_DIR = os.path.join(BASE_DIR, "dataset")


# ==========================================
# 데이터 분할 비율
# ==========================================

TRAIN_RATIO = 0.70
VAL_RATIO = 0.15
TEST_RATIO = 0.15

# 항상 같은 방식으로 랜덤 분할되도록 설정
random.seed(42)


# ==========================================
# 기존 dataset 폴더가 있으면 주의
# ==========================================

if os.path.exists(OUTPUT_DIR):

    print("주의: 이미 dataset 폴더가 존재합니다.")
    print(os.path.relpath(OUTPUT_DIR, BASE_DIR))
    print()

    answer = input(
        "기존 dataset 폴더를 삭제하고 다시 만들까요? (y/n): "
    )

    if answer.lower() == "y":

        shutil.rmtree(OUTPUT_DIR)

        print("기존 dataset 폴더를 삭제했습니다.")

    else:

        print("작업을 취소합니다.")
        exit()


# ==========================================
# JPG 파일 목록 만들기
# ==========================================

print()
print("=" * 60)
print("JPG 파일 검색 중...")
print("=" * 60)

image_files = {}

for root, dirs, files in os.walk(IMAGE_DIR):

    for file in files:

        if file.lower().endswith(
            (".jpg", ".jpeg", ".png")
        ):

            # 파일명을 소문자로 저장
            key = file.lower()

            image_files[key] = os.path.join(
                root,
                file
            )


print("찾은 이미지:", len(image_files))


# ==========================================
# JSON 파일 찾기
# ==========================================

print()
print("=" * 60)
print("JSON 파일 검색 중...")
print("=" * 60)

json_files = []

for root, dirs, files in os.walk(JSON_DIR):

    for file in files:

        if file.lower().endswith(".json"):

            json_files.append(
                os.path.join(root, file)
            )


print("찾은 JSON:", len(json_files))


# ==========================================
# JSON에서 이미지 + DETAILS 가져오기
# ==========================================

dataset = []

print()
print("=" * 60)
print("JSON과 JPG 연결 중...")
print("=" * 60)


for json_path in json_files:

    try:

        # JSON 읽기
        with open(
            json_path,
            "r",
            encoding="utf-8"
        ) as f:

            data = json.load(f)


        # JPG 파일명
        file_name = data.get("FILE NAME")

        if not file_name:
            continue


        # DETAILS 확인
        bounding = data.get(
            "Bounding",
            []
        )

        if not bounding:
            continue


        details = bounding[0].get(
            "DETAILS"
        )

        if not details:
            continue


        # 실제 JPG 찾기
        image_path = image_files.get(
            file_name.lower()
        )

        if not image_path:
            continue


        # 데이터 저장
        dataset.append(
            {
                "image": image_path,
                "class": details
            }
        )


    except Exception as e:

    print()
    print("JSON 처리 오류:")
    print(os.path.relpath(json_path, JSON_DIR))
    print("오류 유형:", type(e).__name__)


print()
print("사용 가능한 데이터:", len(dataset))


# ==========================================
# 클래스별 데이터 분류
# ==========================================

class_data = {}

for item in dataset:

    class_name = item["class"]

    if class_name not in class_data:

        class_data[class_name] = []

    class_data[class_name].append(item)


print()
print("=" * 60)
print("클래스별 데이터")
print("=" * 60)

for class_name, items in sorted(
    class_data.items()
):

    print(
        f"{class_name:10} : {len(items)}"
    )


# ==========================================
# Train / Validation / Test 폴더 생성
# ==========================================

for split in [
    "train",
    "val",
    "test"
]:

    os.makedirs(
        os.path.join(
            OUTPUT_DIR,
            split
        ),
        exist_ok=True
    )


# ==========================================
# 클래스별로 데이터 분할
# ==========================================

print()
print("=" * 60)
print("Train / Val / Test 분할 중...")
print("=" * 60)


split_counter = Counter()


for class_name, items in class_data.items():

    # 랜덤 섞기
    random.shuffle(items)

    total = len(items)

    # 70%
    train_end = int(
        total * TRAIN_RATIO
    )

    # 70% + 15%
    val_end = train_end + int(
        total * VAL_RATIO
    )


    train_items = items[:train_end]

    val_items = items[
        train_end:val_end
    ]

    test_items = items[
        val_end:
    ]


    splits = {
        "train": train_items,
        "val": val_items,
        "test": test_items
    }


    # --------------------------------------
    # 클래스별 폴더 생성 및 이미지 복사
    # --------------------------------------

    for split_name, split_items in splits.items():

        class_dir = os.path.join(
            OUTPUT_DIR,
            split_name,
            class_name
        )

        os.makedirs(
            class_dir,
            exist_ok=True
        )


        for item in split_items:

            source = item["image"]

            file_name = os.path.basename(
                source
            )

            destination = os.path.join(
                class_dir,
                file_name
            )


            # 이미지 복사
            shutil.copy2(
                source,
                destination
            )


            split_counter[
                split_name
            ] += 1


# ==========================================
# 최종 결과
# ==========================================

print()
print("=" * 60)
print("데이터셋 생성 완료")
print("=" * 60)

print(
    "Train:",
    split_counter["train"]
)

print(
    "Validation:",
    split_counter["val"]
)

print(
    "Test:",
    split_counter["test"]
)

print(
    "전체:",
    sum(split_counter.values())
)


print()
print("저장 위치:")
print(os.path.relpath(OUTPUT_DIR, BASE_DIR))

print()
print("=" * 60)
print("완료")
print("=" * 60)
