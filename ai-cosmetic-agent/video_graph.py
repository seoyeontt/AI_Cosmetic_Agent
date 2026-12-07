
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

class VideoState(TypedDict):
    product_name: str
    ingredient: str
    concept: str
    plan: str
    video_plan: str

def video_planner(state: VideoState):
    prompt = f"""
너는 화장품 브랜드의 광고 영상 기획자야.

다음 제품 정보를 바탕으로 15초짜리 화장품 광고 영상을 기획해.

제품명: {state['product_name']}
주요 성분: {state['ingredient']}
제품 콘셉트: {state['concept']}
제품 기획 정보: {state['plan']}

다음 형식에 맞춰 작성해.

1. 광고 콘셉트: 핵심 메시지 한 문장
2. 전체 분위기: 영상의 분위기와 색감
3. 장면별 스토리보드: 총 3개 장면

각 장면은 다음 항목만 작성해.
- 시간: 예) 0~5초
- 화면 구성: 제품과 배경 연출
- 카메라 움직임: 카메라 연출 방법
- 이미지 생성 프롬프트: 영어로 1개
- 자막: 한 문장

4. 내레이션: 전체 영상에 사용할 2문장 이내의 문구

작성 조건:
- 전체 결과는 800자 이내로 작성해.
- 불필요한 설명과 반복은 제외해.
- 실제 영상 제작에 활용할 수 있도록 구체적으로 작성해.
- 제품의 패키지 디자인과 색상 콘셉트를 유지해.
- 실제 확인되지 않은 화장품 효능이나 임상 결과는 주장하지 마.
"""
    result = llm.invoke(prompt)
    return {"video_plan": result.content}

workflow = StateGraph(VideoState)

workflow.add_node("video_planner", video_planner)

workflow.add_edge(START, "video_planner")
workflow.add_edge("video_planner", END)

video_graph = workflow.compile()
