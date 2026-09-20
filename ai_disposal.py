import os
import json
import sqlite3
import torch

from PIL import Image
from torchvision import transforms, models
from torch import nn


# ==================================================
# 1. 경로 설정
# ==================================================

MODEL_PATH = r"D:\ai\recycling-ai\recycling_model.pth"

CLASS_PATH = r"D:\ai\recycling-ai\classes.json"

DB_PATH = r"D:\ai\recycling-ai\recycling.db"


# ==================================================
# 2. 사용할 이미지
# ==================================================

# 테스트용 이미지 폴더
IMAGE_DIR = r"D:\ai\data\jpg\gaguryu"


# ==================================================
# 3. GPU / CPU 설정
# ==================================================

device = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

print("=" * 60)
print("AI 분리배출 안내 시스템")
print("=" * 60)

print("사용 장치:", device)

if torch.cuda.is_available():

    print(
        "GPU:",
        torch.cuda.get_device_name(0)
    )


# ==================================================
# 4. 클래스 이름 불러오기
# ==================================================

with open(
    CLASS_PATH,
    "r",
    encoding="utf-8"
) as f:

    class_names = json.load(f)


num_classes = len(class_names)


# ==================================================
# 5. AI 모델 불러오기
# ==================================================

model = models.resnet18(
    weights=None
)

model.fc = nn.Linear(
    model.fc.in_features,
    num_classes
)


model.load_state_dict(
    torch.load(
        MODEL_PATH,
        map_location=device
    )
)

model = model.to(device)

model.eval()


# ==================================================
# 6. 이미지 전처리
# ==================================================

transform = transforms.Compose([

    transforms.Resize(
        (224, 224)
    ),

    transforms.ToTensor(),

    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])


# ==================================================
# 7. AI 이미지 인식
# ==================================================

def predict_image(image_path):

    image = Image.open(
        image_path
    ).convert("RGB")


    image_tensor = transform(
        image
    ).unsqueeze(0)


    image_tensor = image_tensor.to(
        device
    )


    with torch.no_grad():

        output = model(
            image_tensor
        )

        probabilities = torch.softmax(
            output,
            dim=1
        )

        confidence, predicted = torch.max(
            probabilities,
            1
        )


    class_name = class_names[
        predicted.item()
    ]

    confidence_value = (
        confidence.item() * 100
    )


    return class_name, confidence_value


# ==================================================
# 8. SQLite 분리배출 정보 검색
# ==================================================

def search_disposal(
    item,
    region="테스트지역",
    standard="일반"
):

    conn = sqlite3.connect(
        DB_PATH
    )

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


# ==================================================
# 9. 테스트 이미지 찾기
# ==================================================

image_list = []

for root, dirs, files in os.walk(
    IMAGE_DIR
):

    for file in files:

        if file.lower().endswith(
            (".jpg", ".jpeg", ".png")
        ):

            image_list.append(
                os.path.join(
                    root,
                    file
                )
            )


if len(image_list) == 0:

    print("테스트 이미지를 찾지 못했습니다.")
    exit()


# 첫 번째 이미지 사용
test_image = image_list[0]


# ==================================================
# 10. AI 인식
# ==================================================

result, confidence = predict_image(
    test_image
)


print()
print("=" * 60)
print("AI 인식 결과")
print("=" * 60)

print("이미지:", test_image)

print(
    "폐기물 종류:",
    result
)

print(
    f"AI 신뢰도: {confidence:.2f}%"
)


# ==================================================
# 11. SQLite 검색
# ==================================================

disposal = search_disposal(
    result
)


print()
print("=" * 60)
print("분리배출 안내")
print("=" * 60)


if disposal:

    item, method, note = disposal

    print(
        "품목:",
        item
    )

    print(
        "배출 방법:",
        method
    )

    print(
        "주의사항:",
        note
    )

else:

    print(
        "현재 선택한 기준에서",
        "해당 품목의 정보를 찾을 수 없습니다."
    )


print()
print("=" * 60)
print("처리 완료")
print("=" * 60)