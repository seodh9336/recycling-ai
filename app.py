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

MODEL_PATH = "recycling_model_all_v1.pth"
CLASS_PATH = "classes_all_v1.json"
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
# 원본 폴더 구조 기준: 세부 품목 -> 상위 분류
# "기타" 클래스는 상위 분류에서 제외합니다.
# =========================================================
CATEGORY_MAPPING = {'가구류': ['밥상', '서랍장', '소파', '수납장', '의자', '책상', '협탁', '액자'], '고철류': ['고철', '비철금속', '철옷걸이', '프라이팬'], '나무': ['도마'], '도기류': ['그릇류', '뚝배기', '컵', '화분', '받침', '장식품'], '비닐': ['과자봉지', '봉투', '에어캡', '포장재', '보호재'], '스티로폼': ['스티로폼'], '유리병': ['맥주병', '박카스병', '소주병', '음료수병'], '의류': ['레깅스', '상의', '외투', '원피스', '하의'], '전자제품': ['TV', '가습기', '냉장고', '믹서', '비디오플레이어', '선풍기', '오디오', '전기밥솥', '전기오븐', '전기히터', '전자레인지', '청소기', '컴퓨터', '프린터'], '종이류': ['상자류', '음료수곽', '종이봉투', '책자', '포장상자'], '캔류': ['맥주캔', '스팸류', '음료수캔', '커피캔', '통조림캔'], '페트': ['페트병'], '플라스틱류': ['대용량플라스틱통', '리필용기', '바구니', '욕실용품', '일회용음료수잔', '장남감', '주방용기', '포장용기'], '형광등': ['LED전구', '백열전구', '안정기내장형', '직관형', '콤팩트형', '환형']}

def get_category(item_name):
    """세부 품목명을 원본 폴더명에 해당하는 상위 분류로 변환합니다."""
    if item_name == "기타":
        return None
    for category, items in CATEGORY_MAPPING.items():
        if item_name in items:
            return category
    return None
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
        "recycling_model_all_v1.pth 파일이 app.py와 같은 폴더에 "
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
# 지역 선택 목록
# 생활폐기물 분리배출 누리집의 "지역별 분리배출 방법" 페이지 기준
# =========================================================
REGION_MAPPING = {'서울특별시': ['종로구', '중구', '용산구', '성동구', '광진구', '동대문구', '중랑구', '성북구', '강북구', '도봉구', '노원구', '은평구', '서대문구', '마포구', '양천구', '강서구', '구로구', '금천구', '영등포구', '동작구', '관악구', '서초구', '강남구', '송파구', '강동구'], '전남광주통합특별시': ['목포시', '여수시', '순천시', '나주시', '광양시', '동구', '서구', '남구', '북구', '광산구', '담양군', '곡성군', '구례군', '고흥군', '보성군', '화순군', '장흥군', '강진군', '해남군', '영암군', '무안군', '함평군', '영광군', '장성군', '완도군', '진도군', '신안군'], '부산광역시': ['중구', '서구', '동구', '영도구', '부산진구', '동래구', '남구', '북구', '해운대구', '사하구', '금정구', '강서구', '연제구', '수영구', '사상구', '기장군'], '대구광역시': ['중구', '동구', '서구', '남구', '북구', '수성구', '달서구', '달성군', '군위군'], '인천광역시': ['강화군', '옹진군', '제물포구', '영종구', '미추홀구', '연수구', '남동구', '부평구', '계양구', '서해구', '검단구'], '대전광역시': ['동구', '중구', '서구', '유성구', '대덕구'], '울산광역시': ['중구', '남구', '동구', '북구', '울주군'], '세종특별자치시': ['세종시'], '경기도': ['수원시', '성남시', '의정부시', '안양시', '부천시', '광명시', '평택시', '동두천시', '안산시', '고양시', '과천시', '구리시', '남양주시', '오산시', '시흥시', '군포시', '의왕시', '하남시', '용인시', '파주시', '이천시', '안성시', '김포시', '화성시', '광주시', '양주시', '포천시', '여주시', '연천군', '가평군', '양평군'], '강원특별자치도': ['춘천시', '원주시', '강릉시', '동해시', '태백시', '속초시', '삼척시', '홍천군', '횡성군', '영월군', '평창군', '정선군', '철원군', '화천군', '양구군', '인제군', '고성군', '양양군'], '충청북도': ['청주시', '충주시', '제천시', '보은군', '옥천군', '영동군', '증평군', '진천군', '괴산군', '음성군', '단양군'], '충청남도': ['천안시', '공주시', '당진시', '보령시', '아산시', '서산시', '논산시', '계룡시', '금산군', '부여군', '서천군', '청양군', '홍성군', '예산군', '태안군'], '전북특별자치도': ['전주시', '군산시', '익산시', '정읍시', '남원시', '김제시', '완주군', '진안군', '무주군', '장수군', '임실군', '순창군', '고창군', '부안군'], '경상북도': ['포항시', '경주시', '김천시', '안동시', '구미시', '영주시', '영천시', '상주시', '문경시', '경산시', '의성군', '청송군', '영양군', '영덕군', '청도군', '고령군', '성주군', '칠곡군', '예천군', '봉화군', '울진군', '울릉군'], '경상남도': ['창원시', '진주시', '통영시', '사천시', '김해시', '밀양시', '거제시', '양산시', '의령군', '함안군', '창녕군', '고성군', '남해군', '하동군', '산청군', '함양군', '거창군', '합천군'], '제주특별자치도': ['제주시', '서귀포시']}


# =========================================================
# 9. 분리배출 기준 목록
# =========================================================

materials = [
    "가구류",
    "고철류",
    "나무",
    "도기류",
    "비닐",
    "스티로폼",
    "유리병",
    "의류",
    "전자제품",
    "종이류",
    "캔류",
    "페트",
    "플라스틱류",
    "형광등"
]


# =========================================================
# 10. 분리배출 데이터베이스 검색 함수
# =========================================================

def search_disposal(item, selected_category):

    conn = sqlite3.connect(DB_PATH)

    try:
        cursor = conn.cursor()

        # 선택한 상위 분류가 AI가 예측한 세부 품목의 상위 분류와 일치하는지 확인
        predicted_category = get_category(item)
        category_matches = (
            predicted_category is not None
            and predicted_category == selected_category
        )

        # DB의 material 열은 실제 배출 재질/기준명이므로,
        # 상위 분류(가구류, 고철류 등)와 직접 비교하지 않습니다.
        # 세부 품목명으로 검색하여 기존 DB 정보를 유지합니다.
        cursor.execute("""
            SELECT material, item, method, note
            FROM disposal_rules
            WHERE item = ?
            LIMIT 1
        """, (item,))

        result = cursor.fetchone()

        if result:
            return result, not category_matches

        return None, False

    finally:
        conn.close()


# =========================================================
# 10-1. 지역 선택 (시/도 + 시/군/구)
# =========================================================

st.markdown(
    '<div class="section-title">📍 지역 선택</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="material-card">'
    '💡 <b>거주 지역을 선택해주세요.</b><br>'
    '<span style="color:#6b786f;">'
    '첫 번째 칸에서 시·도를 선택하면 두 번째 칸에 해당 지역이 표시됩니다.'
    '</span>'
    '</div>',
    unsafe_allow_html=True
)

region_col1, region_col2 = st.columns(2)

with region_col1:
    selected_sido = st.selectbox(
        "시·도",
        list(REGION_MAPPING.keys()),
        key="selected_sido"
    )

with region_col2:
    selected_sigungu = st.selectbox(
        "시·군·구",
        REGION_MAPPING[selected_sido],
        key="selected_sigungu"
    )

selected_region = f"{selected_sido} {selected_sigungu}"


# =========================================================
# 11. 분리배출 기준 선택
# =========================================================

st.markdown(
    '<div class="section-title">♻️ 분리배출 기준</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="material-card">'
    '💡 <b>분류할 상위 항목을 선택해주세요.</b><br>'
    '<span style="color:#6b786f;">'
    '가구류, 나무, 전자제품 등 원본 데이터 폴더의 상위 분류를 선택합니다.'
    '</span>'
    '</div>',
    unsafe_allow_html=True
)

selected_material = st.selectbox(
    "분류 항목",
    materials,
    label_visibility="collapsed"
)

st.caption(f"선택한 지역: {selected_region}")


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


        display_result = get_category(result) or result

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
            f"### ♻️ {display_result}"
        )

        st.caption(f"세부 인식 품목: {result}")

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