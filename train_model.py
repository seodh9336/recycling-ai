import os
import json
import torch

from torch import nn, optim
from torch.utils.data import DataLoader
from torchvision import datasets, transforms, models
from torchvision.models import ResNet18_Weights


# ==================================================
# 1. 기본 설정
# ==================================================

DATASET_DIR = r"D:\ai\recycling-ai\dataset"

BATCH_SIZE = 16
NUM_EPOCHS = 10
LEARNING_RATE = 0.0001

IMAGE_SIZE = 224


# ==================================================
# 2. GPU 확인
# ==================================================

device = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

print("=" * 60)
print("사용 장치")
print("=" * 60)

print("Device:", device)

if torch.cuda.is_available():
    print("GPU:", torch.cuda.get_device_name(0))
    print("CUDA:", torch.version.cuda)

print()


# ==================================================
# 3. 이미지 전처리
# ==================================================

train_transform = transforms.Compose([

    transforms.Resize(
        (IMAGE_SIZE, IMAGE_SIZE)
    ),

    # 학습 데이터만 약간 변형
    transforms.RandomHorizontalFlip(),

    transforms.RandomRotation(10),

    transforms.ToTensor(),

    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])


val_test_transform = transforms.Compose([

    transforms.Resize(
        (IMAGE_SIZE, IMAGE_SIZE)
    ),

    transforms.ToTensor(),

    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])


# ==================================================
# 4. 데이터셋 불러오기
# ==================================================

train_dataset = datasets.ImageFolder(
    os.path.join(DATASET_DIR, "train"),
    transform=train_transform
)

val_dataset = datasets.ImageFolder(
    os.path.join(DATASET_DIR, "val"),
    transform=val_test_transform
)

test_dataset = datasets.ImageFolder(
    os.path.join(DATASET_DIR, "test"),
    transform=val_test_transform
)


# ==================================================
# 5. 클래스 확인
# ==================================================

class_names = train_dataset.classes

num_classes = len(class_names)


print("=" * 60)
print("클래스 정보")
print("=" * 60)

print("클래스 수:", num_classes)

for i, name in enumerate(class_names):
    print(i, ":", name)

print()


# ==================================================
# 6. 데이터 개수
# ==================================================

print("=" * 60)
print("데이터 개수")
print("=" * 60)

print("Train:", len(train_dataset))
print("Validation:", len(val_dataset))
print("Test:", len(test_dataset))

print()


# ==================================================
# 7. DataLoader
# ==================================================

train_loader = DataLoader(
    train_dataset,
    batch_size=BATCH_SIZE,
    shuffle=True,
    num_workers=0
)

val_loader = DataLoader(
    val_dataset,
    batch_size=BATCH_SIZE,
    shuffle=False,
    num_workers=0
)

test_loader = DataLoader(
    test_dataset,
    batch_size=BATCH_SIZE,
    shuffle=False,
    num_workers=0
)


# ==================================================
# 8. ResNet18 모델 불러오기
# ==================================================

print("=" * 60)
print("ResNet18 모델 준비")
print("=" * 60)

weights = ResNet18_Weights.DEFAULT

model = models.resnet18(
    weights=weights
)


# 마지막 분류층 변경
model.fc = nn.Linear(
    model.fc.in_features,
    num_classes
)


# GPU 사용
model = model.to(device)


print("모델 준비 완료")
print()


# ==================================================
# 9. 손실 함수 / 옵티마이저
# ==================================================

criterion = nn.CrossEntropyLoss()

optimizer = optim.Adam(
    model.parameters(),
    lr=LEARNING_RATE
)


# ==================================================
# 10. 모델 저장 위치
# ==================================================

MODEL_PATH = r"D:\ai\recycling-ai\recycling_model.pth"

CLASS_PATH = r"D:\ai\recycling-ai\classes.json"


# ==================================================
# 11. 학습 시작
# ==================================================

best_val_accuracy = 0.0


print("=" * 60)
print("AI 학습 시작")
print("=" * 60)


for epoch in range(NUM_EPOCHS):

    # ----------------------------------------------
    # Training
    # ----------------------------------------------

    model.train()

    train_loss = 0.0
    train_correct = 0
    train_total = 0


    for images, labels in train_loader:

        images = images.to(device)
        labels = labels.to(device)


        # 이전 gradient 초기화
        optimizer.zero_grad()


        # 예측
        outputs = model(images)


        # 손실 계산
        loss = criterion(
            outputs,
            labels
        )


        # 역전파
        loss.backward()


        # 가중치 업데이트
        optimizer.step()


        # 통계
        train_loss += loss.item()

        _, predicted = torch.max(
            outputs,
            1
        )

        train_total += labels.size(0)

        train_correct += (
            predicted == labels
        ).sum().item()


    train_accuracy = (
        train_correct / train_total
    ) * 100


    # ----------------------------------------------
    # Validation
    # ----------------------------------------------

    model.eval()

    val_loss = 0.0
    val_correct = 0
    val_total = 0


    with torch.no_grad():

        for images, labels in val_loader:

            images = images.to(device)
            labels = labels.to(device)


            outputs = model(images)


            loss = criterion(
                outputs,
                labels
            )


            val_loss += loss.item()


            _, predicted = torch.max(
                outputs,
                1
            )


            val_total += labels.size(0)

            val_correct += (
                predicted == labels
            ).sum().item()


    val_accuracy = (
        val_correct / val_total
    ) * 100


    # ----------------------------------------------
    # 결과 출력
    # ----------------------------------------------

    print(
        f"Epoch [{epoch + 1}/{NUM_EPOCHS}] "
        f"Train Loss: {train_loss / len(train_loader):.4f} "
        f"Train Acc: {train_accuracy:.2f}% "
        f"Val Acc: {val_accuracy:.2f}%"
    )


    # ----------------------------------------------
    # 가장 좋은 모델 저장
    # ----------------------------------------------

    if val_accuracy > best_val_accuracy:

        best_val_accuracy = val_accuracy

        torch.save(
            model.state_dict(),
            MODEL_PATH
        )

        print(
            f"  → 현재 최고 모델 저장 "
            f"({best_val_accuracy:.2f}%)"
        )


# ==================================================
# 12. 클래스 이름 저장
# ==================================================

with open(
    CLASS_PATH,
    "w",
    encoding="utf-8"
) as f:

    json.dump(
        class_names,
        f,
        ensure_ascii=False,
        indent=4
    )


# ==================================================
# 13. 테스트 데이터 평가
# ==================================================

print()
print("=" * 60)
print("Test 데이터 평가")
print("=" * 60)


# 최고 모델 불러오기
model.load_state_dict(
    torch.load(
        MODEL_PATH,
        map_location=device
    )
)

model.eval()


test_correct = 0
test_total = 0


with torch.no_grad():

    for images, labels in test_loader:

        images = images.to(device)
        labels = labels.to(device)


        outputs = model(images)


        _, predicted = torch.max(
            outputs,
            1
        )


        test_total += labels.size(0)

        test_correct += (
            predicted == labels
        ).sum().item()


test_accuracy = (
    test_correct / test_total
) * 100


print(
    f"Test Accuracy: {test_accuracy:.2f}%"
)


print()
print("=" * 60)
print("학습 완료")
print("=" * 60)

print("모델 저장:")
print(MODEL_PATH)

print()

print("클래스 정보 저장:")
print(CLASS_PATH)