
import os
from typing import TypedDict
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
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

def product_planner(state: CosmeticState):
    prompt = f"""
    너는 화장품 상품기획 전문가야.
    다음 정보를 바탕으로 신제품을 기획해.
    제품명: {state['product_name']}
    주요 성분: {state['ingredient']}
    콘셉트: {state['concept']}
    디자인 색상: {state['color']}
    타깃 고객, 핵심 USP, 제품 특징, 차별화 전략을 작성해.
    근거 없는 효능이나 임상 결과는 만들지 마.
    """
    result = llm.invoke(prompt)
    return {"plan": result.content}

def package_designer(state: CosmeticState):
    prompt = f"""
    너는 화장품 패키지 디자이너야.
    제품 기획: {state['plan']}
    희망 색상: {state['color']}
    용기 형태, 재질, 색상 조합, 로고 위치, 디자인 분위기를 구체적으로 제안해.
    """
    result = llm.invoke(prompt)
    return {"design": result.content}

def image_prompt_creator(state: CosmeticState):
    prompt = f"""
    Create one detailed English image-generation prompt for a photorealistic luxury cosmetic product package.
    Product name: {state['product_name']}
    Product plan: {state['plan']}
    Package design: {state['design']}
    Required color: {state['color']}
    Show one complete cosmetic bottle or jar as the main subject.
    Use premium studio product photography, realistic materials, elegant lighting and a clean background.
    Make the packaging visually distinctive and commercially realistic.
    Avoid multiple products, extra objects, watermarks and garbled text.
    Return only the final English image prompt.
    """
    result = llm.invoke(prompt)
    return {"image_prompt": result.content}

def detail_creator(state: CosmeticState):
    prompt = f"""
    너는 화장품 상세페이지 기획자야.
    제품 기획: {state['plan']}
    패키지 디자인: {state['design']}
    쇼핑몰 상세페이지의 섹션 구성과 각 섹션에 들어갈 문구를 작성해.
    제품 효능을 과장하거나 검증되지 않은 사실을 만들지 마.
    """
    result = llm.invoke(prompt)
    return {"detail_page": result.content}

workflow = StateGraph(CosmeticState)
workflow.add_node("product_planner", product_planner)
workflow.add_node("package_designer", package_designer)
workflow.add_node("image_prompt_creator", image_prompt_creator)
workflow.add_node("detail_creator", detail_creator)

workflow.add_edge(START, "product_planner")
workflow.add_edge("product_planner", "package_designer")
workflow.add_edge("package_designer", "image_prompt_creator")
workflow.add_edge("image_prompt_creator", "detail_creator")
workflow.add_edge("detail_creator", END)

graph = workflow.compile()
