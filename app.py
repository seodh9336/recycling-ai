import json
import sqlite3
import streamlit as st
import torch
from PIL import Image
from torchvision import transforms, models
from torch import nn


# =========================================================
# 1. 기본 설정
# =========================================================

MODEL_PATH = "recycling_model.pth"
CLASS_PATH = "classes.json"
DB_PATH = "recycling.db"

st.set_page_config(
    page_title="AI 분리배출 안내",
    page_icon="♻️",
    layout="centered"
)


# =========================================================
# 2. 화면 디자인
# =========================================================

st.markdown("""
<style>
html, body, [class*="css"] {
    font-family: "Malgun Gothic", sans-serif;
}

/* 전체 배경 */
.stApp {
    background: linear-gradient(
        180deg,
        #eaf7ef 0%,
        #f7fbf8 45%,
        #ffffff 100%
    );
}

/* 상단 여백 */
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 850px;
}

/* 메인 제목 */
.main-title {
    font-size: 38px;
    font-weight: 800;
    text-align: center;
    color: #1b5e20;
    margin-bottom: 8px;
}

/* 부제목 */
.sub-title {
    text-align: center;
    color: #5f6f64;
    font-size: 16px;
    line-height: 1.7;
    margin-bottom: 30px;
}

/* 섹션 제목 */
.section-title {
    font-size: 22px;
    font-weight: 700;
    color: #245c35;
    margin-top: 25px;
    margin-bottom: 12px;
}

/* 기준 선택 카드 */
.material-card {
    background: rgba(255, 255, 255, 0.9);
    border: 1px solid #d8eadc;
    border-radius: 18px;
    padding: 20px;
    margin-bottom: 18px;
    box-shadow: 0 4px 15px rgba(60, 100, 70, 0.08);
}

/* 이미지 카드 */
.image-card {
    background: rgba(255, 255, 255, 0.95);
    border: 1px solid #dcebe0;
    border-radius: 18px;
    padding: 18px;
    margin-top: 10px;
    margin-bottom: 20px;
    box-shadow: 0 4px 15px rgba(60, 100, 70, 0.08);
}

/* AI 결과 카드 */
.ai-result-card {
    background: linear-gradient(
        135deg,
        #f1fff4,
        #ffffff
    );
    border: 1px solid #bfe3c7;
    border-radius: 18px;
    padding: 22px;
    margin-top: 15px;
    margin-bottom: 20px;
    box-shadow: 0 5px 18px rgba(45, 100, 60, 0.10);
}

/* 분리배출 결과 카드 */
.result-box {
    padding: 22px;
    border-radius: 18px;
    background: rgba(255, 255, 255, 0.96);
    border: 1px solid #d5e8d9;
    margin-top: 15px;
    margin-bottom: 15px;
    box-shadow: 0 5px 18px rgba(45, 100, 60, 0.10);
}

/* 정보 박스 */
.info-box {
    padding: 15px 18px;
    border-radius: 14px;
    background: #f1f8f3;
    border-left: 5px solid #4caf50;
    margin: 10px 0;
}

/* 전체 기준 검색 안내 박스 */
.fallback-box {
    padding: 16px 18px;
    border-radius: 14px;
    background: #fff8e1;
    border-left: 5px solid #ffb300;
    margin: 12px 0;
}

/* 하단 안내 */
.footer {
    text-align: center;
    color: #7b897f;
    font-size: 13px;
    margin-top: 25px;
    line-height: 1.7;
}

/* 파일 업로더와 카메라 */
[data-testid="stFileUploader"],
[data-testid="stCameraInput"] {
    background-color: rgba(255, 255, 255, 0.8);
    border-radius: 15px;
    padding: 8px;
}

/* 버튼 */
.stButton > button {
    border-radius: 12px;
    font-weight: 700;
    min-height: 48px;
}

/* 선택 상자 */
[data-baseweb="select"] > div {
    border-radius: 12px;
}

/* 구분선 */
hr {
    border-color: #dcebe0;
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. 제목
# =========================================================

st.markdown(
    '<div class="main-title">♻️ AI 분리배출 안내 시스템</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">'
    '📷 카메라로 촬영하거나 사진을 업로드하면<br>'
    '🤖 AI가 학습한 품목을 인식하고<br>'
    '♻️ 선택한 분리배출 기준에 맞는 정보를 안내합니다.'
    '</div>',
    unsafe_allow_html=True
)


# =========================================================
# 4. 장치 설정
# =========================================================

if torch.cuda.is_available():
    device = torch.device("cuda")
else:
    device = torch.device("cpu")


# =========================================================
# 5. AI 클래스 불러오기
# =========================================================

try:
    with open(CLASS_PATH, "r", encoding="utf-8") as f:
        class_names = json.load(f)

except FileNotFoundError:
    st.error(
        f"❌ '{CLASS_PATH}' 파일을 찾을 수 없습니다. "
        "app.py와 같은 폴더에 있는지 확인하세요."
    )
    st.stop()


num_classes = len(class_names)


# =========================================================
# 6. AI 모델 불러오기
# =========================================================

@st.cache_resource
def load_model():
    model = models.resnet18(weights=None)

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


try:
    model = load_model()

except Exception as e:
    st.error("❌ AI 모델을 불러오는 중 오류가 발생했습니다.")
    st.code(str(e))
    st.info(
        "recycling_model.pth 파일이 app.py와 같은 폴더에 "
        "있는지 확인하세요."
    )
    st.stop()


# =========================================================
# 7. 이미지 전처리
# =========================================================

transform = transforms.Compose([
    transforms.Resize((224, 224)),

    transforms.ToTensor(),

    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])


# =========================================================
# 8. AI 이미지 예측
# =========================================================

def predict_image(image):

    # 이미지를 RGB 형식으로 변환
    image = image.convert("RGB")

    # AI 모델 입력 형식으로 변환
    image_tensor = transform(image)

    # 이미지에 배치 차원 추가
    image_tensor = image_tensor.unsqueeze(0)

    # GPU 또는 CPU로 이동
    image_tensor = image_tensor.to(device)

    # 예측 과정에서는 기울기를 계산하지 않음
    with torch.no_grad():

        output = model(image_tensor)

        # 모델 출력을 확률로 변환
        probabilities = torch.softmax(
            output,
            dim=1
        )

        # 가장 높은 확률과 예측 클래스 선택
        confidence, predicted = torch.max(
            probabilities,
            1
        )

    # 예측된 품목 이름
    class_name = class_names[predicted.item()]

    # 신뢰도를 백분율로 변환
    confidence_value = confidence.item() * 100

    return class_name, confidence_value


# =========================================================
# 9. 분리배출 기준 목록
# =========================================================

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


# =========================================================
# 10. 분리배출 데이터베이스 검색 함수
# =========================================================

def search_disposal(item, material):

    conn = sqlite3.connect(DB_PATH)

    try:
        cursor = conn.cursor()

        # -------------------------------------------------
        # 1차 검색
        # 선택한 기준과 AI 인식 품목이 모두 일치하는 정보
        # -------------------------------------------------

        cursor.execute("""
            SELECT material, item, method, note
            FROM disposal_rules
            WHERE material = ?
              AND item = ?
            LIMIT 1
        """, (
            material,
            item
        ))

        result = cursor.fetchone()

        if result:
            return result, False

        # -------------------------------------------------
        # 2차 검색
        # 선택한 기준에서 찾지 못하면 전체 기준에서 검색
        # -------------------------------------------------

        cursor.execute("""
            SELECT material, item, method, note
            FROM disposal_rules
            WHERE item = ?
            LIMIT 1
        """, (
            item,
        ))

        result = cursor.fetchone()

        if result:
            return result, True

        return None, False

    finally:
        conn.close()


# =========================================================
# 11. 분리배출 기준 선택
# =========================================================

st.markdown(
    '<div class="section-title">♻️ 분리배출 기준</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="material-card">'
    '💡 <b>사용할 분리배출 기준을 선택해주세요.</b><br>'
    '<span style="color:#6b786f;">'
    '선택한 기준에서 정보를 찾지 못하면 전체 기준에서 다시 검색합니다.'
    '</span>'
    '</div>',
    unsafe_allow_html=True
)

selected_material = st.selectbox(
    "분리배출 기준",
    materials,
    label_visibility="collapsed"
)


# =========================================================
# 12. 카메라 촬영 또는 사진 업로드
# =========================================================

st.markdown(
    '<div class="section-title">📷 쓰레기 사진</div>',
    unsafe_allow_html=True
)

# 사용자가 사진 입력 방법 선택
input_method = st.radio(
    "사진 입력 방법을 선택하세요.",
    [
        "📸 카메라 촬영",
        "🖼️ 사진 업로드"
    ],
    horizontal=True
)


# 선택한 방법에 따라 사진 입력
if input_method == "📸 카메라 촬영":

    uploaded_file = st.camera_input(
        "폐기물을 화면에 맞춘 뒤 촬영하세요."
    )

else:

    uploaded_file = st.file_uploader(
        "이미지를 선택하세요.",
        type=[
            "jpg",
            "jpeg",
            "png"
        ]
    )


# =========================================================
# 13. 이미지 표시 및 AI 분석
# =========================================================

if uploaded_file is not None:

    # -----------------------------------------------------
    # 이미지 불러오기
    # -----------------------------------------------------

    try:
        image = Image.open(uploaded_file)

        # 이미지 데이터를 메모리에 완전히 불러오기
        image.load()

        st.markdown(
            '<div class="image-card">',
            unsafe_allow_html=True
        )

        st.image(
            image,
            caption="📸 선택한 폐기물 이미지",
            use_container_width=True
        )

        st.markdown(
            '</div>',
            unsafe_allow_html=True
        )

    except Exception as e:
        st.error("❌ 이미지를 불러오는 중 오류가 발생했습니다.")
        st.code(str(e))
        st.stop()


    # -----------------------------------------------------
    # AI 분석 버튼
    # -----------------------------------------------------

    if st.button(
        "🔍 AI 분석하기",
        type="primary",
        use_container_width=True
    ):

        with st.spinner(
            "🤖 AI가 이미지를 분석하고 있습니다..."
        ):

            try:
                result, confidence = predict_image(image)

            except Exception as e:
                st.error("❌ AI 이미지 분석 중 오류가 발생했습니다.")
                st.code(str(e))
                st.stop()


        # =================================================
        # 14. AI 인식 결과
        # =================================================

        st.markdown(
            '<div class="section-title">🤖 AI 인식 결과</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="ai-result-card">',
            unsafe_allow_html=True
        )

        st.markdown(
            f"### ♻️ {result}"
        )

        st.write(
            f"AI 신뢰도: **{confidence:.2f}%**"
        )

        st.progress(
            min(int(confidence), 100)
        )

        st.caption(
            "※ AI 신뢰도는 모델이 해당 결과를 얼마나 높은 확률로 "
            "예측했는지를 나타내며, 실제 정답률을 의미하지 않습니다."
        )

        st.markdown(
            '</div>',
            unsafe_allow_html=True
        )


        # =================================================
        # 15. 데이터베이스 검색
        # =================================================

        try:
            disposal, is_fallback = search_disposal(
                result,
                selected_material
            )

        except sqlite3.Error as e:
            st.error("❌ 분리배출 데이터베이스를 조회하지 못했습니다.")
            st.code(str(e))

            st.info(
                "recycling.db의 disposal_rules 테이블에 "
                "material, item, method, note 열이 있는지 확인하세요."
            )

            st.stop()


        # =================================================
        # 16. 분리배출 안내
        # =================================================

        st.markdown(
            '<div class="section-title">♻️ 분리배출 안내</div>',
            unsafe_allow_html=True
        )


        # -------------------------------------------------
        # 검색 결과가 있는 경우
        # -------------------------------------------------

        if disposal:

            material_name = disposal[0]
            item_name = disposal[1]
            method = disposal[2]
            note = disposal[3]


            # 선택한 기준에서 정보를 찾은 경우
            if not is_fallback:

                st.markdown(
                    '<div class="info-box">'
                    f'✅ 선택한 기준 <b>{selected_material}</b>에서 '
                    f'<b>{result}</b> 정보를 찾았습니다.'
                    '</div>',
                    unsafe_allow_html=True
                )


            # 전체 기준에서 정보를 찾은 경우
            else:

                st.markdown(
                    '<div class="fallback-box">'
                    f'⚠️ 선택한 기준 <b>{selected_material}</b>에서는 '
                    f'<b>{result}</b> 정보를 찾지 못했습니다.'
                    '<br><br>'
                    '🔎 전체 기준에서 다시 검색하여 '
                    f'<b>{material_name}</b> 기준의 정보를 안내합니다.'
                    '</div>',
                    unsafe_allow_html=True
                )


            # -------------------------------------------------
            # 분리배출 결과 카드
            # -------------------------------------------------

            st.markdown(
                '<div class="result-box">',
                unsafe_allow_html=True
            )

            st.markdown(
                f"### 📦 {item_name}"
            )

            st.write(
                f"**🏷️ 재질 / 분류:** {material_name}"
            )

            st.write(
                f"**♻️ 배출 방법:** {method}"
            )

            if note:
                st.warning(
                    f"⚠️ **주의사항:** {note}"
                )

            st.markdown(
                '</div>',
                unsafe_allow_html=True
            )


        # -------------------------------------------------
        # 검색 결과가 없는 경우
        # -------------------------------------------------

        else:

            st.error(
                f"❌ '{result}'에 대한 분리배출 정보를 찾을 수 없습니다."
            )

            st.info(
                "현재 등록된 분리배출 기준 데이터에 "
                "해당 품목의 정보가 없습니다."
            )


# =========================================================
# 17. 사진이 없을 때 사용 방법 안내
# =========================================================

else:

    st.markdown(
        '<div class="info-box">'
        '📌 <b>사용 방법</b><br><br>'
        '① 분리배출 기준을 선택하세요.<br>'
        '② 카메라 촬영 또는 사진 업로드를 선택하세요.<br>'
        '③ 사진을 촬영하거나 이미지를 선택하세요.<br>'
        '④ 「🔍 AI 분석하기」 버튼을 누르세요.<br>'
        '⑤ AI 인식 결과와 등록된 분리배출 방법을 확인하세요.'
        '</div>',
        unsafe_allow_html=True
    )


# =========================================================
# 18. 하단 안내
# =========================================================

st.divider()

st.markdown(
    '<div class="footer">'
    '♻️ <b>AI 이미지 분류 모델 + SQLite 분리배출 데이터베이스</b><br>'
    '분리배출 방법은 지역 및 배출시설 등에 따라 달라질 수 있습니다.<br>'
    '실제 배출 시 해당 지역의 공식 안내를 확인하세요.'
    '</div>',
    unsafe_allow_html=True
)