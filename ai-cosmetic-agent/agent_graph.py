
import os
import base64
from typing import TypedDict
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from openai import OpenAI
from langgraph.graph import StateGraph, START, END

load_dotenv()

llm = ChatOpenAI(
    model=os.getenv("UPSTAGE_MODEL"),
    api_key=os.getenv("UPSTAGE_API_KEY"),
    base_url="https://api.upstage.ai/v1",
    temperature=0.5
)

class CosmeticState(TypedDict):
    product_name: str
    ingredient: str
    concept: str
    color: str
    plan: str
    design: str
    image_prompt: str
    detail_page: str
    video_plan: str
    review_result: str
    review_count: int
    image_data: bytes

# 1. 제품 기획 Agent
def product_planner(state: CosmeticState):
    prompt = f"""
너는 화장품 상품기획 전문가야.
다음 정보를 바탕으로 신제품을 기획해.

제품명: {state['product_name']}
주요 성분: {state['ingredient']}
콘셉트: {state['concept']}
패키지 색상: {state['color']}

타깃 고객, 핵심 USP, 제품 특징, 차별화 전략을 작성해.
검증되지 않은 효능이나 임상 결과는 만들지 마.

이전 검수 의견:
{state['review_result']}

검수 의견이 있다면 반영해서 개선해.
"""
    result = llm.invoke(prompt)
    return {"plan": result.content}

# 2. 패키지 디자인 Agent
def package_designer(state: CosmeticState):
    prompt = f"""
너는 화장품 패키지 디자이너야.

제품 기획:
{state['plan']}

희망 색상:
{state['color']}

용기 형태, 재질, 색상 조합, 로고 위치,
디자인 분위기를 구체적으로 제안해.
검수 의견도 반영해.
"""
    result = llm.invoke(prompt)
    return {"design": result.content}

# 3. 이미지 프롬프트 Agent
def image_prompt_creator(state: CosmeticState):
    prompt = f"""
Create one detailed English image-generation prompt
for a photorealistic luxury cosmetic product package.

Product name: {state['product_name']}
Product plan: {state['plan']}
Package design: {state['design']}
Required color: {state['color']}

Show one complete cosmetic bottle or jar as the main subject.
Use premium studio product photography, realistic materials,
elegant lighting and a clean background.
Keep the design commercially realistic.
Avoid multiple products, extra objects, watermarks and garbled text.
Return only the final English image prompt.
"""
    result = llm.invoke(prompt)
    return {"image_prompt": result.content}

# 4. 상세페이지 기획 Agent
def detail_creator(state: CosmeticState):
    prompt = f"""
너는 화장품 상세페이지 기획자야.

제품 기획:
{state['plan']}

패키지 디자인:
{state['design']}

쇼핑몰 상세페이지의 섹션 구성과 각 섹션의 문구를 작성해.
소비자가 제품의 특징을 이해할 수 있도록 작성해.
검증되지 않은 효능이나 임상 결과는 주장하지 마.
"""
    result = llm.invoke(prompt)
    return {"detail_page": result.content}


def video_planner(state: CosmeticState):
    prompt = f"""
너는 프리미엄 화장품 광고 영상 기획자야.
이전 광고 기획과 품질 검수 의견을 확인하고 수정 사항을 모두 반영해 새로운 15초 광고를 기획해.

[제품 정보]
제품명: {state['product_name']}
주요 성분: {state['ingredient']}
제품 콘셉트: {state['concept']}
패키지 디자인: {state['design']}

[이전 광고 기획]
{state.get('video_plan', '')}

[이전 품질 검수 의견]
{state.get('review_result', '')}

[필수 수정 사항]
1. 0~4초 자막: "조용한 그린 루틴으로 시작하는 데일리 케어."
2. 4~9초 자막: "히알루론산 기반 보습 컨셉의 데일리 세럼."
3. 4~9초 화면은 세럼의 질감과 흐름만 시각적으로 표현한다.
4. 4~9초 이미지 프롬프트에는 반드시 다음 문구를 포함한다.
   texture and flow only, no absorption, no moisture claims, no skin
5. 9~15초 자막: "토너 다음, 세럼, 보습으로 이어지는 데일리 루틴 제안."
6. 내레이션 마지막 문장: "히알루론산 기반 보습 컨셉의 데일리 루틴을 제안합니다."

[광고 표현 주의사항]
- 주름 개선, 피부 재생, 탄력 회복 등 검증되지 않은 효능을 주장하지 않는다.
- 흡수력, 촉촉함, 자극 완화 등의 효과를 단정하지 않는다.
- 보습은 실제 효능이 아닌 제품 콘셉트로 표현한다.
- 제작 지시문을 실제 광고 자막으로 사용하지 않는다.
- 위 필수 수정 사항의 문구를 임의로 생략하거나 변경하지 않는다.

[출력 형식]
1. 광고 콘셉트
2. 전체 분위기
3. 장면별 스토리보드
   - 시간
   - 화면
   - 카메라
   - 이미지 프롬프트
   - 자막
4. 내레이션

반드시 0~4초, 4~9초, 9~15초의 3개 장면으로 구성한다.
모든 필수 수정 사항을 빠짐없이 반영해.
"""
    result = llm.invoke(prompt)
    return {"video_plan": result.content.strip()}


# 6. 전체 콘텐츠 품질 검수 Agent
def quality_reviewer(state: CosmeticState):
    prompt = f"""
너는 화장품 콘텐츠 품질 검수 전문가야.

다음 결과물을 검토해.

[제품 기획]
{state['plan']}

[패키지 디자인]
{state['design']}

[이미지 프롬프트]
{state['image_prompt']}

[상세페이지]
{state['detail_page']}

[광고 영상 기획]
{state['video_plan']}

검수 기준:
1. 제품 콘셉트와 결과물의 일관성
2. 패키지 색상과 디자인의 일관성
3. 제품 기획과 상세페이지 내용의 일치
4. 광고 영상과 제품 콘셉트의 일치
5. 검증되지 않은 효능이나 임상 결과의 주장 여부
6. 결과물의 누락 여부

모든 기준을 충족하면 PASS만 출력해.
문제가 있으면 REVISE: 뒤에 수정해야 할 내용을 간결하게 작성해.
다른 설명은 출력하지 마.
"""
    result = llm.invoke(prompt)
    return {
        "review_result": result.content.strip(),
        "review_count": state["review_count"] + 1
    }


def video_quality_reviewer(state: CosmeticState):
    prompt = f"""
너는 화장품 광고 영상 품질 검수 전문가야.

[제품 정보]
제품명: {state['product_name']}
주요 성분: {state['ingredient']}
제품 콘셉트: {state['concept']}

[광고 영상]
{state['video_plan']}

검수 기준:
1. 검증되지 않은 제품 효능을 사실처럼 단정하지 않았는가?
2. 주름 개선, 피부 재생, 탄력 회복 등의 근거 없는 효능 표현이 없는가?
3. 흡수력, 촉촉함, 자극 완화 등을 보장하지 않는가?
4. 실제 광고 자막과 제작 지시문이 구분되어 있는가?
5. 3개 장면의 광고 구성과 내레이션이 자연스러운가?

판단 원칙:
- 히알루론산 기반 보습 컨셉이라는 표현은 컨셉 설명으로 허용한다.
- 데일리 루틴 제안은 허용한다.
- 단순한 문장 스타일 개선은 REVISE 사유가 아니다.
- 실제 광고 문구에 중대한 문제가 있을 때만 REVISE를 반환한다.
- 수정 사항이 모두 반영되고 검수 기준을 충족하면 PASS를 반환한다.

모든 기준을 충족하면 PASS만 출력한다.
실제 문제가 있으면 REVISE: 뒤에 문제 문구와 수정안을 작성한다.
"""
    result = llm.invoke(prompt)
    return {
        "review_result": result.content.strip(),
        "review_count": state["review_count"] + 1
    }

# 8. 전체 검수 결과에 따른 분기
def route_after_review(state: CosmeticState):
    if state["review_result"].startswith("PASS"):
        return "visual_agent"
    if state["review_count"] >= 2:
        return "visual_agent"
    return "product_planner"

# 9. 패키지 이미지 생성 Agent
def visual_agent(state: CosmeticState):
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    result = client.images.generate(
        model="gpt-image-2.6-flare",
        prompt=state["image_prompt"],
        size="1024x1024",
        quality="low",
        n=1
    )

    image_data = base64.b64decode(result.data[0].b64_json)
    return {"image_data": image_data}

# 10. 메인 LangGraph 구성
workflow = StateGraph(CosmeticState)

workflow.add_node("product_planner", product_planner)
workflow.add_node("package_designer", package_designer)
workflow.add_node("image_prompt_creator", image_prompt_creator)
workflow.add_node("detail_creator", detail_creator)
workflow.add_node("video_planner", video_planner)
workflow.add_node("quality_reviewer", quality_reviewer)
workflow.add_node("visual_agent", visual_agent)

workflow.add_edge(START, "product_planner")
workflow.add_edge("product_planner", "package_designer")
workflow.add_edge("package_designer", "image_prompt_creator")
workflow.add_edge("image_prompt_creator", "detail_creator")
workflow.add_edge("detail_creator", "video_planner")
workflow.add_edge("video_planner", "quality_reviewer")

workflow.add_conditional_edges(
    "quality_reviewer",
    route_after_review,
    {
        "product_planner": "product_planner",
        "visual_agent": "visual_agent"
    }
)

workflow.add_edge("visual_agent", END)

agent_graph = workflow.compile()

# 11. 기존 생성 기록용 광고 영상 및 품질 검수 그래프
def route_after_video_review(state: CosmeticState):
    if state["review_result"].startswith("PASS"):
        return "end"
    if state["review_count"] >= 3:
        return "end"
    return "video_planner"

video_workflow = StateGraph(CosmeticState)

video_workflow.add_node("video_planner", video_planner)
video_workflow.add_node("quality_reviewer", video_quality_reviewer)

video_workflow.add_edge(START, "video_planner")
video_workflow.add_edge("video_planner", "quality_reviewer")
video_workflow.add_edge("quality_reviewer", END)

video_review_graph = video_workflow.compile()
