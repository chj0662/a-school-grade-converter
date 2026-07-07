import streamlit as st
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import urllib.request

# [설정] 페이지 제목 및 모바일 브라우저 최적화
st.set_page_config(page_title="내신 등급 변환기", page_icon="📊", layout="centered")

# 🌟 [한글 폰트 설정] 리눅스 서버 환경에서 한글 깨짐을 방지하기 위해 나눔고딕을 다운로드합니다.
@st.cache_data
def load_font():
    font_url = "https://github.com/google/fonts/raw/main/ofl/nanumgothic/NanumGothic-Regular.ttf"
    font_path = "NanumGothic.ttf"
    urllib.request.urlretrieve(font_url, font_path)
    return font_path

font_path = load_font()
font_prop = fm.FontProperties(fname=font_path)

# [초기화] 학년별 평균 데이터를 저장할 세션 상태 유지
if "avg_by_grade" not in st.session_state:
    st.session_state.avg_by_grade = {1: [], 2: [], 3: []}

# ---------------------------------------------------------
# 1. 등급 계산 함수 (기존 공식 동일)
# ---------------------------------------------------------
def get_grade(rank, total):
    try:
        total = int(total)
    except:
        return 9
    if total <= 0:
        return 9

    ratios = [4, 7, 12, 17, 20, 17, 12, 7, 4]  # % 비율
    cuts = []
    cum = 0
    for r in ratios:
        cum += r / 100 * total
        cuts.append(cum)

    for i, cut in enumerate(cuts):
        if rank <= cut:
            return i + 1
    return 9

# ---------------------------------------------------------
# UI 화면 설계 (기존 page1 구조)
# ---------------------------------------------------------
st.title("📊 내신 등급 변환기")
st.caption("아이폰 홈 화면에서 앱처럼 쓸 수 있는 웹 버전입니다.")
st.markdown("---")

# 학년 선택
rv_selection = st.radio("학년 선택", ["1학년", "2학년", "3학년"], horizontal=True)
current_grade = int(rv_selection[0])  # "1", "2", "3" 숫자 추출

# 전체 학생 수 입력
total_common = st.number_input("전체 학생 수 (명)", min_value=0, value=200, step=1)

# 과목 데이터 목록
ALL_SUBJECT_NAMES = [
    "수학", "국어", "영어", "사회", "물리", "지구", "생명과학", "화학", 
    "세계사", "정치와법", "생활과윤리", "한국지리", "일본어", "중국어", "기술가정"
]
SPECIAL_SUBJECTS = {"사회", "물리", "지구", "생명과학", "화학", "세계사", "정치와법", "생활과윤리", "한국지리", "일본어", "중국어", "기술가정"}

# 과목 선택
selected_subjects = st.multiselect("산출할 과목을 모두 선택하세요", ALL_SUBJECT_NAMES, default=["수학", "국어", "영어"])

st.markdown("---")

# ---------------------------------------------------------
# 등수 입력 영역 및 데이터 검증 (기존 page2 구조)
# ---------------------------------------------------------
if not selected_subjects:
    st.warning("⚠️ 최소 하나 이상의 과목을 선택해야 합니다.")
elif total_common <= 0:
    st.error("❌ 전체 학생 수는 0명보다 많아야 합니다. 숫자를 정확히 입력해주세요.")
else:
    st.markdown("### 📝 등수 입력")
    user_inputs = {}
    is_input_valid = True  # 실시간 에러 검증용 플래그

    for subj in selected_subjects:
        st.write(f"**📍 {subj}**")
        col1, col2 = st.columns(2)
        
        with col1:
            rank = st.number_input(f"{subj} 등수", min_value=0, value=0, key=f"rank_{subj}", step=1)
        
        if subj in SPECIAL_SUBJECTS:
            with col2:
                total = st.number_input(f"{subj} 총 인원수", min_value=0, value=100, key=f"total_{subj}", step=1)
        else:
            total = total_common

        # 검증 로직 (기존 messagebox 대체)
        if rank == 0:
            st.caption(f"⚠️ {subj}의 등수를 입력해주세요.")
            is_input_valid = False
        elif rank <= 0:
            st.error(f"❌ {subj}의 등수는 1등 이상이어야 합니다.")
            is_input_valid = False
        
        if subj in SPECIAL_SUBJECTS and total == 0:
            st.caption(f"⚠️ {subj}의 총 인원수를 입력해주세요.")
            is_input_valid = False
        elif subj in SPECIAL_SUBJECTS and total <= 0:
            st.error(f"❌ {subj}의 총 인원수는 1명 이상이어야 합니다.")
            is_input_valid = False
            
        if rank > total:
            st.error(f"❌ {subj}의 등수가 총 인원수({total}명)보다 클 수 없습니다.")
            is_input_valid = False

        user_inputs[subj] = (rank, total)

    st.markdown("---")

    # ---------------------------------------------------------
    # 계산 및 결과 출력 + 그래프 (기존 page3 및 page4 구조)
    # ---------------------------------------------------------
    if st.button("계산 및 그래프 보기 🚀", type="primary", use_container_width=True):
        if not is_input_valid:
            st.error("❌ 입력창에 오류가 있거나 누락된 항목이 있습니다. 다시 확인해주세요.")
        else:
            st.markdown(f"### 🏆 {current_grade}학년 결과")
            
            results = []
            sum_grade = 0
            count = 0

            for subj, (rank, total) in user_inputs.items():
                grade = get_grade(rank, total)
                results.append((subj, grade))
                sum_grade += grade
                count += 1
                st.info(f"**{subj}**: {grade}등급 (입력: {rank}등 / {total}명)")

            # 평균 등급 산출
            avg = round((sum_grade / count), 2) if count > 0 else 0
            st.success(f"## 🎉 평균 등급: {avg:.2f}")

            # 학년별 평균 업데이트
            st.session_state.avg_by_grade[current_grade].clear()
            st.session_state.avg_by_grade[current_grade].append(avg)

            st.markdown("---")
            
            # 📈 한글이 적용된 학년별 평균 등급 그래프 그리기
            st.markdown("### 📈 학년별 평균 등급 그래프")
            
            xs = []
            ys = []
            for g in (1, 2, 3):
                if len(st.session_state.avg_by_grade[g]) > 0:
                    xs.append(g)
                    xs_avg = sum(st.session_state.avg_by_grade[g]) / len(st.session_state.avg_by_grade[g])
                    ys.append(round(xs_avg, 2))

            if xs:
                fig, ax = plt.subplots(figsize=(6, 4))
                ax.plot(xs, ys, marker='o', linewidth=2, color='blue')
                
                ax.set_xticks([1, 2, 3])
                # 🌟 다운로드받은 폰트를 적용하여 x축 한글 깨짐을 해결합니다.
                ax.set_xticklabels(["1학년", "2학년", "3학년"], fontproperties=font_prop)
                
                ax.set_ylim(9, 1)  # 내신 역순 정렬
                
                # 🌟 X축, Y축 라벨에 폰트 속성 추가
                ax.set_xlabel("학년", fontproperties=font_prop)
                ax.set_ylabel("평균 등급", fontproperties=font_prop)
                
                ax.tick_params(axis='both', labelsize=10)
                ax.grid(True, linestyle='--', alpha=0.6)
                
                st.pyplot(fig)
            else:
                st.warning("그래프를 그릴 데이터가 없습니다.")
