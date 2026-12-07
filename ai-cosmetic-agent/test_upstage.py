import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()

llm = ChatOpenAI(
    model=os.getenv("UPSTAGE_MODEL"),
    api_key=os.getenv("UPSTAGE_API_KEY"),
    base_url="https://api.upstage.ai/v1",
    temperature=0.3
)

response = llm.invoke("프리미엄 세럼 화장품 신제품 콘셉트를 한 문장으로 제안해줘.")
print(response.content)