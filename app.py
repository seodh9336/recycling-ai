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

.stApp {
    background: linear-gradient(180deg, #eaf7ef 0%, #f7fbf8 45%, #ffffff 100%);
    color: #234734;
}

.main .block-container,
[data-testid="stMainBlockContainer"] {
    max-width: 1400px;
    padding-top: 4.8rem !important;
    padding-bottom: 2.5rem !important;
}

header[data-testid="stHeader"] {
    background: rgba(0,0,0,0);
}

.brand-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 1rem;
    color: #234734;
}

.brand-left {
    display: flex;
    align-items: center;
    gap: 12px;
}

.brand-icon {
    width: 54px;
    height: 54px;
    border-radius: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 28px;
    background: linear-gradient(180deg, #dcf3e2, #c5e9d0);
    box-shadow: 0 8px 18px rgba(36, 92, 53, 0.10);
    border: 2px solid #356247;
}

.brand-name {
    font-size: 2.05rem;
    font-weight: 800;
    letter-spacing: -0.03em;
}

.brand-sub {
    color: #6c8876;
    font-size: 0.96rem;
    margin-top: 3px;
}

.brand-actions {
    display: flex;
    gap: 10px;
}

.icon-pill {
    width: 48px;
    height: 48px;
    border-radius: 999px;
    border: 1px solid #d7e9dc;
    background: rgba(255,255,255,0.95);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.15rem;
    box-shadow: 0 6px 14px rgba(36, 92, 53, 0.06);
}

.main-board {
    background: rgba(255,255,255,0.95);
    border: 3px solid #3d684b;
    border-radius: 34px;
    box-shadow: 0 18px 35px rgba(36, 92, 53, 0.08);
    overflow: hidden;
    margin-bottom: 1.4rem;
}

.board-toolbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    padding: 16px 18px;
    border-bottom: 1px solid #dcebe0;
    flex-wrap: wrap;
}

.toolbar-left, .toolbar-right {
    display: flex;
    gap: 10px;
    align-items: center;
    flex-wrap: wrap;
}

.pill, .pill-active, .tool-btn {
    border-radius: 14px;
    padding: 9px 16px;
    background: #f3faf5;
    border: 1px solid #d5e8d9;
    font-size: 0.98rem;
    color: #345b42;
    font-weight: 700;
}

.pill-active {
    background: #dbf2e3;
    border: 2px solid #5a8c68;
}

.tool-btn {
    background: #ffffff;
    font-weight: 600;
}

.board-inner {
    padding: 18px;
}

.hero-wrap {
    border: 2px dashed #d6e8db;
    border-radius: 28px;
    padding: 28px;
    background:
        linear-gradient(rgba(248, 253, 249, 0.96), rgba(248, 253, 249, 0.96)),
        radial-gradient(circle at 25px 22px, rgba(199, 233, 209, 0.24) 2px, transparent 3px);
}

.hero-left-card, .hero-right-card {
    height: 100%;
    border-radius: 26px;
    background: rgba(255,255,255,0.12);
}

.ai-label {
    display: inline-block;
    padding: 10px 18px;
    border-radius: 999px;
    background: #dff1e4;
    color: #355a42;
    font-weight: 700;
    font-size: 1rem;
    margin-bottom: 8px;
}

.version-badge {
    display: inline-block;
    padding: 6px 14px;
    border-radius: 999px;
    background: #edf5ef;
    color: #6b8773;
    font-weight: 700;
    font-size: 0.95rem;
    margin-bottom: 24px;
}

.hero-title {
    font-size: 4rem;
    line-height: 1.03;
    font-weight: 900;
    letter-spacing: -0.06em;
    color: #245c35;
    margin: 0;
}

.hero-highlight {
    display: inline-block;
    position: relative;
}

.hero-highlight::after {
    content: "";
    position: absolute;
    left: 0;
    right: 0;
    bottom: 10px;
    height: 18px;
    background: rgba(186, 226, 196, 0.78);
    z-index: -1;
}

.hero-desc {
    margin-top: 24px;
    font-size: 1.08rem;
    line-height: 1.8;
    color: #5f7868;
}

.mascot {
    width: 108px;
    height: 108px;
    border-radius: 28px;
    background: linear-gradient(180deg, #daf1e1, #bfe3c7);
    border: 4px solid #3f6c4e;
    box-shadow: 0 10px 18px rgba(36,92,53,0.08);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 54px;
    margin-bottom: 18px;
}

.upload-title {
    font-size: 2.05rem;
    font-weight: 900;
    color: #245c35;
    letter-spacing: -0.03em;
    margin-top: 14px;
    margin-bottom: 10px;
    text-align: center;
}

.upload-subtitle {
    color: #6b8574;
    font-size: 1rem;
    margin-bottom: 14px;
    text-align: center;
}

.helper-line {
    text-align: center;
    color: #6a7f71;
    font-size: 0.98rem;
    margin: 12px 0 10px 0;
}

.examples-line {
    text-align: center;
    color: #4d6957;
    font-size: 1rem;
    font-weight: 700;
    margin: 16px 0 10px 0;
}

.examples-grid {
    display: flex;
    gap: 10px;
    justify-content: center;
    flex-wrap: wrap;
}

.example-thumb {
    width: 78px;
    height: 52px;
    border-radius: 14px;
    border: 2px solid #4b7a5a;
    background: linear-gradient(135deg, #e4f6e8, #cfead7);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.4rem;
}

.section-shell {
    background: rgba(255,255,255,0.96);
    border: 3px solid #3d684b;
    border-radius: 34px;
    box-shadow: 0 18px 35px rgba(36, 92, 53, 0.08);
    padding: 26px 26px 18px 26px;
    margin-bottom: 1.2rem;
}

.section-title {
    font-size: 1.8rem;
    font-weight: 900;
    color: #245c35;
    margin-bottom: 0.35rem;
    letter-spacing: -0.04em;
}

.section-sub {
    color: #637b69;
    line-height: 1.7;
    margin-bottom: 1rem;
}

.note-box {
    padding: 15px 16px;
    border-radius: 16px;
    background: #edf8ef;
    border: 1px solid #cce7d3;
    color: #376047;
    margin-bottom: 1rem;
}

.result-card {
    background: rgba(255,255,255,0.98);
    border: 2px solid #d8eadc;
    border-radius: 24px;
    padding: 20px;
    box-shadow: 0 10px 22px rgba(36, 92, 53, 0.05);
    margin-top: 10px;
    margin-bottom: 12px;
}

.result-title {
    font-size: 1.3rem;
    font-weight: 800;
    color: #245c35;
    margin-bottom: 0.45rem;
}

.info-ok {
    padding: 14px 16px;
    border-radius: 16px;
    background: #edf8ef;
    border: 1px solid #cce7d3;
    color: #2c5f3a;
    margin-bottom: 12px;
}

.info-warn {
    padding: 14px 16px;
    border-radius: 16px;
    background: #fff8e1;
    border: 1px solid #f0dfaa;
    color: #7a6521;
    margin-bottom: 12px;
}

.footer-box {
    text-align: center;
    color: #728778;
    line-height: 1.7;
    font-size: 0.96rem;
    padding: 8px 0 10px 0;
}

[data-testid="stFileUploader"],
[data-testid="stCameraInput"] {
    background: rgba(255,255,255,0.94);
    border: 2px dashed #d6e8db;
    border-radius: 22px;
    padding: 14px;
}

[data-baseweb="select"] > div,
[data-testid="stRadio"] label {
    border-radius: 14px !important;
}

.stButton > button {
    min-height: 50px;
    border-radius: 16px;
    font-weight: 800;
    font-size: 1rem;
    border: 2px solid #3f6a4d;
    background: linear-gradient(180deg, #dcf2e2, #bfe3c7);
    color: #245c35;
    box-shadow: 0 6px 0 rgba(53, 98, 71, 0.18);
}

.stButton > button:hover {
    border-color: #3f6a4d;
    color: #245c35;
}

[data-testid="stMarkdownContainer"] p {
    line-height: 1.7;
}

/* =====================================================
   반응형: 태블릿
   ===================================================== */
@media (max-width: 900px) {
    .main .block-container,
    [data-testid="stMainBlockContainer"] {
        width: 100% !important;
        max-width: 100% !important;
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }

    .brand-bar {
        gap: 10px;
    }

    .brand-name {
        font-size: 1.75rem;
    }

    .hero-title {
        font-size: 3rem;
    }

    .section-shell,
    .main-board {
        width: 100%;
        box-sizing: border-box;
    }
}

/* =====================================================
   반응형: 휴대폰
   ===================================================== */
@media (max-width: 600px) {
    html, body {
        overflow-x: hidden !important;
    }

    .stApp {
        width: 100% !important;
        overflow-x: hidden !important;
    }

    .main .block-container,
    [data-testid="stMainBlockContainer"] {
        width: 100% !important;
        max-width: 100% !important;
        padding: 4rem 0.7rem 1.6rem !important;
        box-sizing: border-box !important;
    }

    /* 상단 로고 */
    .brand-bar {
        flex-direction: row;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        margin-bottom: 0.7rem;
    }

    .brand-left {
        min-width: 0;
        gap: 8px;
    }

    .brand-icon {
        width: 42px;
        height: 42px;
        min-width: 42px;
        border-radius: 13px;
        font-size: 22px;
    }

    .brand-name {
        font-size: 1.28rem;
        line-height: 1.15;
        white-space: nowrap;
    }

    .brand-sub {
        font-size: 0.72rem;
        line-height: 1.35;
        margin-top: 2px;
    }

    /* 우측 장식 아이콘은 모바일에서 공간을 많이 차지하므로 숨김 */
    .brand-actions {
        display: none;
    }

    /* 카드 */
    .main-board,
    .section-shell {
        width: 100%;
        max-width: 100%;
        border-width: 2px;
        border-radius: 22px;
        box-sizing: border-box;
    }

    .board-inner {
        padding: 10px;
    }

    .hero-wrap {
        padding: 16px 12px;
        border-radius: 20px;
    }

    .section-shell {
        padding: 18px 14px 14px 14px;
    }

    /* 텍스트 */
    .hero-title {
        font-size: 2.25rem;
        line-height: 1.08;
    }

    .hero-desc {
        margin-top: 17px;
        font-size: 0.92rem;
        line-height: 1.7;
    }

    .section-title {
        font-size: 1.45rem;
    }

    .section-sub,
    .upload-subtitle,
    .helper-line {
        font-size: 0.88rem;
    }

    .upload-title {
        font-size: 1.5rem;
    }

    .mascot {
        width: 78px;
        height: 78px;
        border-radius: 22px;
        border-width: 3px;
        font-size: 38px;
    }

    .ai-label {
        font-size: 0.88rem;
        padding: 8px 13px;
    }

    .version-badge {
        font-size: 0.78rem;
        padding: 5px 10px;
        margin-bottom: 16px;
    }

    /* 입력 컨트롤은 화면 폭에 맞춤 */
    [data-testid="stFileUploader"],
    [data-testid="stCameraInput"],
    [data-baseweb="select"],
    [data-testid="stSelectbox"],
    [data-testid="stRadio"] {
        width: 100% !important;
        max-width: 100% !important;
        box-sizing: border-box !important;
    }

    [data-testid="stFileUploader"],
    [data-testid="stCameraInput"] {
        padding: 8px;
        border-radius: 17px;
    }

    /* 버튼 */
    .stButton > button {
        min-height: 44px;
        padding: 0.45rem 0.55rem;
        border-radius: 13px;
        font-size: 0.86rem;
        white-space: nowrap;
    }

    /* 상단 메뉴 3개는 모바일에서도 한 줄 유지 */
    [data-testid="stHorizontalBlock"]:has(button[key="nav_home"]) {
        flex-wrap: nowrap !important;
        gap: 0.35rem !important;
    }

    /* Streamlit 버전에 따라 :has가 적용되지 않아도 기본 columns가 동작하도록
       모든 컬럼 자체의 최소 너비를 제한 */
    [data-testid="column"] {
        min-width: 0 !important;
    }

    /* 이미지가 화면 밖으로 나가지 않게 */
    [data-testid="stImage"] img,
    img {
        max-width: 100% !important;
        height: auto !important;
    }

    .note-box,
    .result-card,
    .info-ok,
    .info-warn {
        font-size: 0.9rem;
        overflow-wrap: anywhere;
    }

    .footer-box {
        font-size: 0.78rem;
        padding-left: 4px;
        padding-right: 4px;
    }
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# 3. 상단 브랜드
# =========================================================
st.markdown(
    """
    <div class="brand-bar">
        <div class="brand-left">
            <div class="brand-icon">♻️</div>
            <div>
                <div class="brand-name">AI 분리배출 안내</div>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# =========================================================
# 4. 장치 설정
# =========================================================
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# =========================================================
# 5. AI 클래스 불러오기
# =========================================================
try:
    with open(CLASS_PATH, "r", encoding="utf-8") as f:
        class_names = json.load(f)
except FileNotFoundError:
    st.error(f"❌ '{CLASS_PATH}' 파일을 찾을 수 없습니다. app.py와 같은 폴더에 있는지 확인하세요.")
    st.stop()

num_classes = len(class_names)

CATEGORY_MAPPING = {
    '가구류': ['밥상', '서랍장', '소파', '수납장', '의자', '책상', '협탁', '액자'],
    '고철류': ['고철', '비철금속', '철옷걸이', '프라이팬'],
    '나무': ['도마'],
    '도기류': ['그릇류', '뚝배기', '컵', '화분', '받침', '장식품'],
    '비닐': ['과자봉지', '봉투', '에어캡', '포장재', '보호재'],
    '스티로폼': ['스티로폼'],
    '유리병': ['맥주병', '박카스병', '소주병', '음료수병'],
    '의류': ['레깅스', '상의', '외투', '원피스', '하의'],
    '전자제품': ['TV', '가습기', '냉장고', '믹서', '비디오플레이어', '선풍기', '오디오', '전기밥솥', '전기오븐', '전기히터', '전자레인지', '청소기', '컴퓨터', '프린터'],
    '종이류': ['상자류', '음료수곽', '종이봉투', '책자', '포장상자'],
    '캔류': ['맥주캔', '스팸류', '음료수캔', '커피캔', '통조림캔'],
    '페트': ['페트병'],
    '플라스틱류': ['대용량플라스틱통', '리필용기', '바구니', '욕실용품', '일회용음료수잔', '장남감', '주방용기', '포장용기'],
    '형광등': ['LED전구', '백열전구', '안정기내장형', '직관형', '콤팩트형', '환형']
}

def get_category(item_name):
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
    model.fc = nn.Linear(model.fc.in_features, num_classes)
    model.load_state_dict(torch.load(MODEL_PATH, map_location=device))
    model = model.to(device)
    model.eval()
    return model

try:
    model = load_model()
except Exception as e:
    st.error("❌ AI 모델을 불러오는 중 오류가 발생했습니다.")
    st.code(str(e))
    st.info("recycling_model_all_v1.pth 파일이 app.py와 같은 폴더에 있는지 확인하세요.")
    st.stop()

# =========================================================
# 7. 이미지 전처리
# =========================================================
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

# =========================================================
# 8. AI 이미지 예측
# =========================================================
def predict_image(image):
    image = image.convert("RGB")
    image_tensor = transform(image)
    image_tensor = image_tensor.unsqueeze(0).to(device)
    with torch.no_grad():
        output = model(image_tensor)
        probabilities = torch.softmax(output, dim=1)
        confidence, predicted = torch.max(probabilities, 1)
    class_name = class_names[predicted.item()]
    confidence_value = confidence.item() * 100
    return class_name, confidence_value

# =========================================================
# 9. 지역 목록 / 기준 목록
# =========================================================
REGION_MAPPING = {'서울특별시': ['종로구', '중구', '용산구', '성동구', '광진구', '동대문구', '중랑구', '성북구', '강북구', '도봉구', '노원구', '은평구', '서대문구', '마포구', '양천구', '강서구', '구로구', '금천구', '영등포구', '동작구', '관악구', '서초구', '강남구', '송파구', '강동구'], '전남광주통합특별시': ['목포시', '여수시', '순천시', '나주시', '광양시', '동구', '서구', '남구', '북구', '광산구', '담양군', '곡성군', '구례군', '고흥군', '보성군', '화순군', '장흥군', '강진군', '해남군', '영암군', '무안군', '함평군', '영광군', '장성군', '완도군', '진도군', '신안군'], '부산광역시': ['중구', '서구', '동구', '영도구', '부산진구', '동래구', '남구', '북구', '해운대구', '사하구', '금정구', '강서구', '연제구', '수영구', '사상구', '기장군'], '대구광역시': ['중구', '동구', '서구', '남구', '북구', '수성구', '달서구', '달성군', '군위군'], '인천광역시': ['강화군', '옹진군', '제물포구', '영종구', '미추홀구', '연수구', '남동구', '부평구', '계양구', '서해구', '검단구'], '대전광역시': ['동구', '중구', '서구', '유성구', '대덕구'], '울산광역시': ['중구', '남구', '동구', '북구', '울주군'], '세종특별자치시': ['세종시'], '경기도': ['수원시', '성남시', '의정부시', '안양시', '부천시', '광명시', '평택시', '동두천시', '안산시', '고양시', '과천시', '구리시', '남양주시', '오산시', '시흥시', '군포시', '의왕시', '하남시', '용인시', '파주시', '이천시', '안성시', '김포시', '화성시', '광주시', '양주시', '포천시', '여주시', '연천군', '가평군', '양평군'], '강원특별자치도': ['춘천시', '원주시', '강릉시', '동해시', '태백시', '속초시', '삼척시', '홍천군', '횡성군', '영월군', '평창군', '정선군', '철원군', '화천군', '양구군', '인제군', '고성군', '양양군'], '충청북도': ['청주시', '충주시', '제천시', '보은군', '옥천군', '영동군', '증평군', '진천군', '괴산군', '음성군', '단양군'], '충청남도': ['천안시', '공주시', '당진시', '보령시', '아산시', '서산시', '논산시', '계룡시', '금산군', '부여군', '서천군', '청양군', '홍성군', '예산군', '태안군'], '전북특별자치도': ['전주시', '군산시', '익산시', '정읍시', '남원시', '김제시', '완주군', '진안군', '무주군', '장수군', '임실군', '순창군', '고창군', '부안군'], '경상북도': ['포항시', '경주시', '김천시', '안동시', '구미시', '영주시', '영천시', '상주시', '문경시', '경산시', '의성군', '청송군', '영양군', '영덕군', '청도군', '고령군', '성주군', '칠곡군', '예천군', '봉화군', '울진군', '울릉군'], '경상남도': ['창원시', '진주시', '통영시', '사천시', '김해시', '밀양시', '거제시', '양산시', '의령군', '함안군', '창녕군', '고성군', '남해군', '하동군', '산청군', '함양군', '거창군', '합천군'], '제주특별자치도': ['제주시', '서귀포시']}
materials = ["가구류", "고철류", "나무", "도기류", "비닐", "스티로폼", "유리병", "의류", "전자제품", "종이류", "캔류", "페트", "플라스틱류", "형광등"]

# =========================================================
# 10. DB 검색
# =========================================================
def search_disposal(item, selected_category):
    conn = sqlite3.connect(DB_PATH)
    try:
        cursor = conn.cursor()
        predicted_category = get_category(item)
        category_matches = predicted_category is not None and predicted_category == selected_category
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
# 11. 메인 상단 보드
# =========================================================
# =========================================================
# 11. 화면 전환 상태
# =========================================================
if "current_page" not in st.session_state:
    st.session_state.current_page = "AI 분리배출"

if "selected_sido" not in st.session_state:
    st.session_state.selected_sido = list(REGION_MAPPING.keys())[0]

if "selected_sigungu" not in st.session_state:
    st.session_state.selected_sigungu = REGION_MAPPING[st.session_state.selected_sido][0]

if "selected_material" not in st.session_state:
    st.session_state.selected_material = materials[0]


def change_page(page_name):
    st.session_state.current_page = page_name
    st.rerun()


# =========================================================
# 12. 상단 기능 버튼
# =========================================================
nav1, nav2, nav3, nav_space = st.columns([1.1, 1.1, 1.1, 5.7])

with nav1:
    if st.button(
        "AI 분리배출",
        key="nav_home",
        type="primary" if st.session_state.current_page == "AI 분리배출" else "secondary",
        use_container_width=True,
    ):
        change_page("AI 분리배출")

with nav2:
    if st.button(
        "기준 선택",
        key="nav_standard",
        type="primary" if st.session_state.current_page == "기준 선택" else "secondary",
        use_container_width=True,
    ):
        change_page("기준 선택")

with nav3:
    if st.button(
        "사진 업로드",
        key="nav_upload",
        type="primary" if st.session_state.current_page == "사진 업로드" else "secondary",
        use_container_width=True,
    ):
        change_page("사진 업로드")

st.markdown('<div style="height:0.7rem;"></div>', unsafe_allow_html=True)


# =========================================================
# 13. AI 분리배출 - 기본 화면
# =========================================================
if st.session_state.current_page == "AI 분리배출":
    st.markdown('<div class="main-board">', unsafe_allow_html=True)
    st.markdown('<div class="board-inner">', unsafe_allow_html=True)
    st.markdown('<div class="hero-wrap">', unsafe_allow_html=True)

    left_col, right_col = st.columns([1.05, 1], gap="large")

    with left_col:
        st.markdown('<div class="hero-left-card">', unsafe_allow_html=True)
        st.markdown('<div class="mascot">♻️</div>', unsafe_allow_html=True)
        st.markdown('<div class="ai-label">AI 분리배출 가이드</div>', unsafe_allow_html=True)
        st.markdown('<div class="version-badge">v1.0 Recycling</div>', unsafe_allow_html=True)
        st.markdown(
            '<h1 class="hero-title"><span class="hero-highlight">분리배출,</span><br>1초만에 끝</h1>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="hero-desc">'
            '쓰레기 사진을 올리거나 촬영하면<br>'
            'AI가 품목을 인식하고 등록된 분리배출 정보를 찾아드려요.<br>'
            '상단의 <b>기준 선택</b>에서 지역과 분류를 고르고,<br>'
            '<b>사진 업로드</b>에서 촬영 또는 이미지 업로드를 진행할 수 있어요.'
            '</div>',
            unsafe_allow_html=True,
        )
        st.markdown('</div>', unsafe_allow_html=True)

    with right_col:
        st.markdown(
            '<div class="hero-right-card" style="padding:2rem 1rem;">'
            '<div class="section-title">♻️ 이용 순서</div>'
            '<div class="result-card">'
            '<b>1. 기준 선택</b><br>거주 지역과 분리배출 상위 분류를 선택합니다.<br><br>'
            '<b>2. 사진 업로드</b><br>카메라로 촬영하거나 저장된 사진을 선택합니다.<br><br>'
            '<b>3. AI 분석</b><br>인식 결과와 등록된 분리배출 정보를 확인합니다.'
            '</div>'
            '</div>',
            unsafe_allow_html=True,
        )

    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)


# =========================================================
# 14. 기준 선택 화면
# =========================================================
elif st.session_state.current_page == "기준 선택":
    st.markdown('<div class="main-board">', unsafe_allow_html=True)
    st.markdown('<div class="board-inner">', unsafe_allow_html=True)
    st.markdown('<div class="hero-wrap">', unsafe_allow_html=True)

    st.markdown('<div class="section-title">📍 지역 선택</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub">거주 지역을 선택해주세요. 현재 지역 선택값은 이후 사진 업로드 화면에서도 유지됩니다.</div>',
        unsafe_allow_html=True,
    )

    region_col1, region_col2 = st.columns(2)

    with region_col1:
        selected_sido = st.selectbox(
            "시·도",
            list(REGION_MAPPING.keys()),
            key="selected_sido"
        )

    sigungu_options = REGION_MAPPING[selected_sido]
    if st.session_state.get("selected_sigungu") not in sigungu_options:
        st.session_state.selected_sigungu = sigungu_options[0]

    with region_col2:
        selected_sigungu = st.selectbox(
            "시·군·구",
            sigungu_options,
            key="selected_sigungu"
        )

    st.markdown('<div class="section-title" style="margin-top:1.5rem;">♻️ 분리배출 기준</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub">AI가 인식한 세부 품목의 상위 분류를 선택해주세요. 예: 가구류, 전자제품, 종이류 등</div>',
        unsafe_allow_html=True,
    )

    selected_material = st.selectbox(
        "분류 항목",
        materials,
        key="selected_material",
        label_visibility="collapsed"
    )

    selected_region = f"{selected_sido} {selected_sigungu}"
    st.markdown(
        f'<div class="note-box">선택한 지역: <b>{selected_region}</b> &nbsp;&nbsp;|&nbsp;&nbsp; 선택한 분류: <b>{selected_material}</b></div>',
        unsafe_allow_html=True,
    )

    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)


# =========================================================
# 15. 사진 업로드 화면
# =========================================================
elif st.session_state.current_page == "사진 업로드":
    selected_sido = st.session_state.selected_sido
    selected_sigungu = st.session_state.selected_sigungu
    selected_material = st.session_state.selected_material
    selected_region = f"{selected_sido} {selected_sigungu}"

    st.markdown('<div class="main-board">', unsafe_allow_html=True)
    st.markdown('<div class="board-inner">', unsafe_allow_html=True)
    st.markdown('<div class="hero-wrap">', unsafe_allow_html=True)

    st.markdown('<div class="section-title" style="text-align:center;">📷 쓰레기 사진 고르기</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub" style="text-align:center;">카메라로 직접 촬영하거나 JPG · PNG · WebP 이미지를 업로드할 수 있어요.</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        f'<div class="note-box" style="text-align:center;">현재 기준: <b>{selected_region}</b> &nbsp; / &nbsp; <b>{selected_material}</b></div>',
        unsafe_allow_html=True,
    )

    input_method = st.radio(
        "사진 입력 방법",
        ["📸 카메라 촬영", "🖼️ 사진 업로드"],
        horizontal=True,
        label_visibility="collapsed",
        key="input_method"
    )

    if input_method == "📸 카메라 촬영":
        uploaded_file = st.camera_input(
            "폐기물을 화면에 맞춘 뒤 촬영하세요.",
            key="camera_input"
        )
    else:
        uploaded_file = st.file_uploader(
            "이미지를 선택하세요.",
            type=["jpg", "jpeg", "png", "webp"],
            key="image_uploader"
        )

    st.markdown('<div class="helper-line">사진을 선택하면 아래에서 AI 분석을 진행할 수 있어요.</div>', unsafe_allow_html=True)
    st.markdown('<div class="examples-line">예시 품목</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="examples-grid">'
        '<div class="example-thumb">🥤</div>'
        '<div class="example-thumb">🗞️</div>'
        '<div class="example-thumb">🥫</div>'
        '<div class="example-thumb">💡</div>'
        '<div class="example-thumb">🪑</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # -----------------------------------------------------
    # 이미지 표시 및 AI 분석
    # -----------------------------------------------------
    if uploaded_file is not None:
        try:
            image = Image.open(uploaded_file)
            image.load()
        except Exception as e:
            st.error("❌ 이미지를 불러오는 중 오류가 발생했습니다.")
            st.code(str(e))
            st.stop()

        st.markdown('<div class="section-shell">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">🖼️ 선택한 사진</div>', unsafe_allow_html=True)
        st.image(image, caption="선택한 폐기물 이미지", use_container_width=True)

        if st.button("🔍 AI 분석하기", use_container_width=True, key="analyze_button"):
            with st.spinner("🤖 AI가 이미지를 분석하고 있습니다..."):
                try:
                    result, confidence = predict_image(image)
                except Exception as e:
                    st.error("❌ AI 이미지 분석 중 오류가 발생했습니다.")
                    st.code(str(e))
                    st.stop()

            display_result = get_category(result) or result

            st.markdown('<div class="section-title" style="margin-top:1.2rem;">🤖 AI 인식 결과</div>', unsafe_allow_html=True)
            st.markdown('<div class="result-card">', unsafe_allow_html=True)
            st.markdown(f'<div class="result-title">AI가 인식한 품목: {display_result}</div>', unsafe_allow_html=True)
            st.write(f"세부 인식 품목: **{result}**")
            st.write(f"AI 신뢰도: **{confidence:.2f}%**")
            st.progress(min(int(confidence), 100))
            st.caption("※ AI 신뢰도는 모델이 해당 결과를 얼마나 높은 확률로 예측했는지를 나타내며, 실제 정답률을 의미하지 않습니다.")
            st.markdown('</div>', unsafe_allow_html=True)

            try:
                disposal, is_fallback = search_disposal(result, selected_material)
            except sqlite3.Error as e:
                st.error("❌ 분리배출 데이터베이스를 조회하지 못했습니다.")
                st.code(str(e))
                st.info("recycling.db의 disposal_rules 테이블에 material, item, method, note 열이 있는지 확인하세요.")
                st.stop()

            st.markdown('<div class="section-title" style="margin-top:1.2rem;">♻️ 분리배출 안내</div>', unsafe_allow_html=True)

            if disposal:
                material_name, item_name, method, note = disposal

                if not is_fallback:
                    st.markdown(
                        f'<div class="info-ok">✅ 선택한 분류 <b>{selected_material}</b> 기준에서 <b>{result}</b> 정보를 찾았습니다.</div>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        f'<div class="info-warn">⚠️ 선택한 분류 <b>{selected_material}</b>에서는 <b>{result}</b> 정보를 찾지 못했습니다. 전체 기준에서 다시 검색하여 <b>{material_name}</b> 기준 정보를 안내합니다.</div>',
                        unsafe_allow_html=True,
                    )

                st.markdown('<div class="result-card">', unsafe_allow_html=True)
                st.markdown(f'<div class="result-title">📦 {item_name}</div>', unsafe_allow_html=True)
                st.write(f"**🏷️ 재질 / 분류:** {material_name}")
                st.write(f"**♻️ 배출 방법:** {method}")
                if note:
                    st.warning(f"⚠️ 주의사항: {note}")
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.error(f"❌ '{result}'에 대한 분리배출 정보를 찾을 수 없습니다.")
                st.info("현재 등록된 분리배출 기준 데이터에 해당 품목의 정보가 없습니다.")

        st.markdown('</div>', unsafe_allow_html=True)


# =========================================================
# 16. 하단 안내
# =========================================================
st.markdown(
    '<div class="footer-box">'
    '♻️ <b>AI 이미지 분류 모델 + SQLite 분리배출 데이터베이스</b><br>'
    '상단 버튼으로 설명, 기준 선택, 사진 업로드 화면을 전환할 수 있습니다.<br>'
    '분리배출 방법은 지역 및 배출시설에 따라 달라질 수 있으니 실제 배출 전 공식 안내를 확인하세요.'
    '</div>',
    unsafe_allow_html=True,
)
