import os
import json
import torch

from PIL import Image
from torchvision import transforms, models
from torch import nn


# ==================================================
# 1. 경로 설정
# ==================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), "data")

MODEL_PATH = os.path.join(BASE_DIR, "recycling_model.pth")

CLASS_PATH = os.path.join(BASE_DIR, "classes.json")

# 테스트할 이미지
IMAGE_PATH = os.path.join(DATA_DIR, "jpg", "gaguryu")


# ==================================================
# 2. GPU / CPU 설정
# ==================================================

device = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

print("사용 장치:", device)

if torch.cuda.is_available():
    print(
        "GPU:",
        torch.cuda.get_device_name(0)
    )


# ==================================================
# 3. 클래스 이름 불러오기
# ==================================================

with open(
    CLASS_PATH,
    "r",
    encoding="utf-8"
) as f:

    class_names = json.load(f)


num_classes = len(class_names)


print()
print("클래스:", class_names)


# ==================================================
# 4. 학습된 ResNet18 모델 준비
# ==================================================

model = models.resnet18(
    weights=None
)

model.fc = nn.Linear(
    model.fc.in_features,
    num_classes
)


# 학습된 모델 불러오기
model.load_state_dict(
    torch.load(
    MODEL_PATH,
    map_location=device,
    weights_only=True
    )
)

model = model.to(device)

model.eval()


# ==================================================
# 5. 이미지 전처리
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
# 6. 이미지 예측 함수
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


    # AI 예측
    with torch.no_grad():

        output = model(
            image_tensor
        )


        # 확률 계산
        probabilities = torch.softmax(
            output,
            dim=1
        )


        # 가장 높은 결과
        confidence, predicted = torch.max(
            probabilities,
            1
        )


    class_name = class_names[
        predicted.item()
    ]

    confidence = confidence.item() * 100


    return class_name, confidence


# ==================================================
# 7. 테스트할 이미지 선택
# ==================================================

print()
print("=" * 60)
print("테스트할 이미지")
print("=" * 60)

# 폴더 안의 JPG 찾기
image_list = []

for root, dirs, files in os.walk(
    IMAGE_PATH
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


print(
    "찾은 이미지:",
    len(image_list)
)


# 첫 번째 이미지로 테스트
if len(image_list) == 0:

    print("이미지를 찾지 못했습니다.")

    exit()


test_image = image_list[0]


print()
print("테스트 이미지:")
print(os.path.basename(test_image))


# ==================================================
# 8. 예측
# ==================================================

result, confidence = predict_image(
    test_image
)


print()
print("=" * 60)
print("AI 예측 결과")
print("=" * 60)

print(
    "예측 결과:",
    result
)

print(
    f"신뢰도: {confidence:.2f}%"
)

print("=" * 60)
