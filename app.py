import json
import sqlite3

import streamlit as st
import torch

from PIL import Image
from torchvision import transforms, models
from torch import nn


# ==================================================
# 1. 기본 설정
# ==================================================

MODEL_PATH = "recycling_model.pth"

CLASS_PATH = "classes.json"

DB_PATH = "recycling.db"


# ==================================================
# 2. Streamlit 화면 설정
# ==================================================

st.set_page_config(
    page_title="AI 분리배출 안내",
    page_icon="♻️",
    layout="centered"
)


st.title("♻️ AI 분리배출 안내 시스템")

st.write(
    "폐기물 사진을 업로드하면 AI가 인식하여 "
    "올바른 분리배출 정보를 안내합니다."
)


# ==================================================
# 3. GPU / CPU
# ==================================================

device = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)


# ==================================================
# 4. 클래스 정보 불러오기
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

@st.cache_resource
def load_model():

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

    return model


model = load_model()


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
# 7. AI 이미지 인식 함수
# ==================================================

def predict_image(image):

    image = image.convert("RGB")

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
# 8. 분리배출 DB 검색
# ==================================================

def search_disposal(
    item,
    region,
    standard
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
# 9. 지역 / 기준 선택
# ==================================================

st.subheader("📍 분리배출 기준")

region = st.selectbox(
    "지역",
    [
        "테스트지역"
    ]
)

standard = st.selectbox(
    "분리배출 기준",
    [
        "일반"
    ]
)


# ==================================================
# 10. 이미지 업로드
# ==================================================

st.subheader("📷 쓰레기 사진")

uploaded_file = st.file_uploader(
    "이미지를 선택하세요",
    type=[
        "jpg",
        "jpeg",
        "png"
    ]
)


# ==================================================
# 11. 이미지 분석
# ==================================================

if uploaded_file is not None:

    image = Image.open(
        uploaded_file
    )


    # 이미지 표시
    st.image(
        image,
        caption="업로드한 이미지",
        use_container_width=True
    )


    # 분석 버튼
    if st.button(
        "🔍 AI 분석하기",
        type="primary"
    ):

        with st.spinner(
            "AI가 이미지를 분석하고 있습니다..."
        ):

            result, confidence = predict_image(
                image
            )


        # ------------------------------------------
        # AI 결과
        # ------------------------------------------

        st.subheader(
            "🤖 AI 인식 결과"
        )


        st.success(
            f"인식 결과: **{result}**"
        )


        st.write(
            f"AI 신뢰도: **{confidence:.2f}%**"
        )


        # ------------------------------------------
        # DB 검색
        # ------------------------------------------

        disposal = search_disposal(
            result,
            region,
            standard
        )


        st.subheader(
            "♻️ 분리배출 안내"
        )


        if disposal:

            item, method, note = disposal


            st.info(
                f"**품목:** {item}"
            )


            st.write(
                f"**배출 방법:** {method}"
            )


            if note:

                st.warning(
                    f"⚠️ **주의사항:** {note}"
                )


        else:

            st.warning(
                "선택한 지역 및 기준에서 "
                "해당 품목의 정보를 찾을 수 없습니다."
            )


            st.write(
                "일반적인 분리배출 기준을 "
                "확인해야 합니다."
            )


# ==================================================
# 12. 하단 정보
# ==================================================

st.divider()

st.caption(
    "AI 이미지 분류 모델 + SQLite 분리배출 데이터베이스"
)   