
import os
import json
import base64
import re
from pathlib import Path
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv
from detail_page import create_detail_page
from agent_graph import agent_graph, video_review_graph

load_dotenv()

st.set_page_config(
    page_title="AI Cosmetic Agent",
    page_icon="🧴",
    layout="wide"
)

# 제품별 저장 폴더
BASE_DIR = Path("generated_images")
BASE_DIR.mkdir(exist_ok=True)

st.session_state.setdefault("page", "home")
st.session_state.setdefault("selected_record", None)


# 제품 기록 불러오기
def get_records():
    records = []

    for folder in BASE_DIR.iterdir():
        if folder.is_dir():
            result_file = folder / "product_result.json"
            image_file = folder / "package_image.png"

            if result_file.exists() and image_file.exists():
                try:
                    with open(result_file, "r", encoding="utf-8") as f:
                        data = json.load(f)

                    records.append({
                        "folder": folder,
                        "data": data
                    })
                except Exception:
                    continue

    return sorted(
        records,
        key=lambda x: x["data"].get("created_at", ""),
        reverse=True
    )


# 메인 화면
def show_home():
    st.title("AI Cosmetic Agent")
    st.write("AI 기반 화장품 기획 및 패키지 콘텐츠 자동 생성 서비스")
    st.divider()

    st.subheader("1. 신제품 정보 입력")

    with st.form("product_form"):
        product_name = st.text_input(
            "제품명",
            placeholder="예: 펩타이드 리페어 세럼"
        )

        ingredient = st.text_input(
            "핵심 성분",
            placeholder="예: 펩타이드, 히알루론산"
        )

        concept = st.text_input(
            "제품 콘셉트",
            placeholder="예: 프리미엄 안티에이징"
        )

        color = st.selectbox(
            "패키지 희망 색상",
            ["화이트", "실버", "골드", "핑크", "블랙", "그린"]
        )

        submitted = st.form_submit_button(
            "AI 콘텐츠 생성하기",
            use_container_width=True
        )
    
    if submitted:
        if not product_name or not ingredient or not concept:
            st.warning("제품명, 핵심 성분, 제품 콘셉트를 입력해 주세요.")

        elif not os.getenv("OPENAI_API_KEY"):
            st.error(".env 파일에 OPENAI_API_KEY를 설정해 주세요.")

        else:
            try:
                with st.spinner("AI Agent들이 제품 콘텐츠를 기획하고 검수하고 있습니다..."):
                    result = agent_graph.invoke({
                        "product_name": product_name,
                        "ingredient": ingredient,
                        "concept": concept,
                        "color": color,
                        "plan": "",
                        "design": "",
                        "image_prompt": "",
                        "detail_page": "",
                        "video_plan": "",
                        "review_result": (data.get("review_result", "")
                                          if data.get("review_result", "").startswith("REVISE") else ""),
                        "review_count": 0,
                        "image_data": b""
                    })

                image_data = result["image_data"]

                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                safe_name = re.sub(
                    r"[^a-zA-Z0-9가-힣_-]",
                    "_",
                    product_name
                )

                product_folder = BASE_DIR / f"{safe_name}_{timestamp}"
                product_folder.mkdir(parents=True, exist_ok=True)

                image_path = product_folder / "package_image.png"
                image_path.write_bytes(image_data)

                saved_data = {
                    "product_name": product_name,
                    "ingredient": ingredient,
                    "concept": concept,
                    "color": color,
                    "plan": result["plan"],
                    "design": result["design"],
                    "image_prompt": result["image_prompt"],
                    "detail_page": result["detail_page"],
                    "video_plan": result["video_plan"],
                    "review_result": result["review_result"],
                    "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }

                result_path = product_folder / "product_result.json"

                with open(result_path, "w", encoding="utf-8") as f:
                    json.dump(
                        saved_data,
                        f,
                        ensure_ascii=False,
                        indent=2
                    )

                st.success("AI Agent 콘텐츠 생성 및 저장 완료!")
                st.session_state["selected_record"] = str(product_folder)
                st.session_state["page"] = "record"
                st.rerun()

            except Exception as e:
                st.error(f"오류가 발생했습니다: {e}")




    st.divider()

    if st.button("생성 기록", use_container_width=True):
        st.session_state["page"] = "history"
        st.rerun()


# 생성 기록 화면
def show_history():
    st.title("생성 기록")
    st.write("이전에 생성한 화장품 콘텐츠를 확인할 수 있습니다.")
    st.divider()

    if st.button("← 메인 화면"):
        st.session_state["page"] = "home"
        st.rerun()

    records = get_records()

    if not records:
        st.info("저장된 생성 기록이 없습니다.")
        return

    st.subheader(f"총 {len(records)}개의 생성 기록")

    for index, record in enumerate(records):
        data = record["data"]
        folder = record["folder"]

        st.divider()

        col1, col2 = st.columns([1, 3])

        with col1:
            st.image(
                str(folder / "package_image.png"),
                use_container_width=True
            )

        with col2:
            st.markdown(f"### {data['product_name']}")
            st.write(f"핵심 성분: {data['ingredient']}")
            st.write(f"제품 콘셉트: {data['concept']}")
            st.caption(f"생성일: {data.get('created_at', '날짜 정보 없음')}")

            if st.button(
                "상세 결과 보기",
                key=f"open_{index}",
                use_container_width=True
            ):
                st.session_state["selected_record"] = str(folder)
                st.session_state["page"] = "record"
                st.rerun()


# 선택한 제품의 상세 결과 화면
def show_record():
    folder = Path(st.session_state["selected_record"])

    result_path = folder / "product_result.json"
    image_path = folder / "package_image.png"
    detail_path = folder / "detail_page.png"

    if not result_path.exists() or not image_path.exists():
        st.error("저장된 제품 기록을 찾을 수 없습니다.")
        st.session_state["page"] = "history"
        return

    with open(result_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    st.title(data["product_name"])
    st.caption(f"생성일: {data.get('created_at', '날짜 정보 없음')}")

    if st.button("← 생성 기록으로 돌아가기"):
        st.session_state["page"] = "history"
        st.rerun()

    st.divider()

    st.subheader("1. AI 제품 기획 결과")
    st.markdown(data["plan"])

    st.divider()

    st.subheader("2. AI 패키지 디자인 기획")
    st.markdown(data["design"])

    st.divider()

    st.subheader("3. AI 패키지 이미지")
    st.image(
        str(image_path),
        caption=data["product_name"],
        use_container_width=True
    )

    st.divider()

    st.subheader("4. AI 상세페이지 콘텐츠")
    st.markdown(data["detail_page"])

    st.divider()

    st.subheader("5. 상세페이지 이미지 제작")

    if st.button("상세페이지 만들기", use_container_width=True):
        try:
            with st.spinner("저장된 콘텐츠로 상세페이지를 제작하고 있습니다..."):
                image_data = image_path.read_bytes()

                detail_image_data = create_detail_page(
                    product_name=data["product_name"],
                    ingredient=data["ingredient"],
                    concept=data["concept"],
                    plan=data["plan"],
                    design=data["design"],
                    detail_page=data["detail_page"],
                    image_data=image_data
                )

                detail_path.write_bytes(detail_image_data)

            st.success("상세페이지 제작 완료!")
            st.rerun()

        except Exception as e:
            st.error(f"상세페이지 제작 오류: {e}")

    if detail_path.exists():
        st.image(
            str(detail_path),
            caption="AI Cosmetic Detail Page",
            use_container_width=True
        )

        st.download_button(
            "상세페이지 이미지 저장하기",
            data=detail_path.read_bytes(),
            file_name=f"{data['product_name']}_상세페이지.png",
            mime="image/png",
            use_container_width=True
        )
    st.divider()
    st.subheader("6. AI 광고 영상 기획")

    if st.button(
        "광고 영상 기획하기" if not data.get("video_plan") else "광고 영상 다시 기획하기",
        use_container_width=True
    ):
        try:
            with st.spinner("광고 영상 기획 및 품질 검수를 진행하고 있습니다..."):
                result = video_review_graph.invoke({
                    "product_name": data["product_name"],
                    "ingredient": data["ingredient"],
                    "concept": data["concept"],
                    "color": data["color"],
                    "plan": data["plan"],
                    "design": data["design"],
                    "image_prompt": data["image_prompt"],
                    "detail_page": data["detail_page"],
                    "video_plan": data.get("video_plan", ""),
                    "review_result": (
                         data.get("review_result", "")
                         if data.get("review_result", "").startswith("REVISE")else ""),
                    "review_count": 0,
                    "image_data": b""
                })

             # 광고 영상 기획 이력 저장
            created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            history = data.setdefault("video_history", [])

            # 기존에 저장된 영상이 있다면 최초 이력으로 보존
            if not history and data.get("video_plan"):
                history.append({
                    "version": 1,
                    "video_plan": data["video_plan"],
                    "review_result": data.get("review_result", ""),
                    "created_at": data.get("video_created_at", "")
                })

            # 새로운 기획 결과 추가
            history.append({
                "version": len(history) + 1,
                "video_plan": result["video_plan"],
                "review_result": result["review_result"],
                "created_at": created_at
            })

            data["video_history"] = history
            data["video_plan"] = result["video_plan"]
            data["review_result"] = result["review_result"]
            data["video_created_at"] = created_at

            with open(result_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            st.success("광고 영상 기획 및 품질 검수 결과 저장 완료!")
            st.rerun()

        except Exception as e:
            st.error(f"광고 영상 기획 오류: {e}")

    if data.get("video_plan"):
        st.markdown(data["video_plan"])
        st.caption(f"최근 기획 생성일: {data.get('video_created_at', '날짜 정보 없음')}")
    else:
        st.info("아직 광고 영상 기획 결과가 없습니다.")

    # 광고 영상 기획 이력
    if data.get("video_history"):
        st.divider()
        st.subheader("광고 영상 기획 이력")

    for item in reversed(data.get("video_history", [])):
        with st.expander(f"{item['version']}차 기획 결과 - {item.get('created_at', '')}"):
            st.markdown(item["video_plan"])
            st.markdown("**품질 검수 결과**")
            st.markdown(item.get("review_result", "검수 결과 없음"))
    st.divider()
    st.subheader("7. AI 품질 검수 결과")

    if data.get("review_result"):
        st.markdown(data["review_result"])
    else:
        st.info("아직 품질 검수 결과가 없습니다.")
   
    
    
    

        
# 화면 이동
if st.session_state["page"] == "home":
    show_home()

elif st.session_state["page"] == "history":
    show_history()

elif st.session_state["page"] == "record":
    show_record()
