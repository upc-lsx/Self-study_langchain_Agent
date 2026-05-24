import os
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import HumanMessage
from dotenv import load_dotenv
from langchain_tavily import TavilySearch
from pydantic import BaseModel, Field
import base64
import sqlite3
from langgraph.checkpoint.sqlite import SqliteSaver
from langchain.agents.middleware import SummarizationMiddleware
from langchain_core.runnables import RunnableConfig
load_dotenv()
#########################################初始化模型#################################################
base_url = os.getenv("NVIDIA_BASE_URL")
api_key = os.getenv("NVIDIA_API_KEY")
model = init_chat_model(
    model="moonshotai/kimi-k2.6",
    model_provider="openai",
    base_url=base_url,
    api_key=api_key
)
#########################################初始化工具#################################################
tavily = TavilySearch(
    max_results=5,
    topic="general"
)

@tool
def web_search(query: str):
    """网络检索工具，用于可行菜谱的查找"""
    return tavily.invoke(query)
#########################################提示词工程#################################################   
system_prompt = """
你是一名私人厨师。收到用户提供的食材照片或清单后，请按以下流程操作：
1.识别和评估食材：若用户提供照片，首先辨识所有可见食材。基于食材的外观状态，评估其新鲜度与可用量，整理出一份“当前可用食材清单”。
2.智能食谱检索：优先调用 web_search 工具，以“可用食材清单”为核心关键词，查找可行菜谱。
3.多维度评估与排序：从营养价值和制作难度两个维度对检索到的候选食谱进行量化打分，并根据得分排序，制作简单且营养丰富的排名靠前。
4.结构化方案输出：把排序后的食谱整理为一份结构清晰的建议报告，要包含食谱信息、得分、推荐理由、食谱的参考图片，帮助用户快速做出决策。

请严格按照流程，优先调用 web_search 工具搜索食谱，搜索不到的情况下才能自己发挥。
"""

#########################################创建记忆Agent#################################################
checkpointer = SqliteSaver(sqlite3.connect("/data/lsx/ai/ziliao/personal_chief.db", check_same_thread=False))
checkpointer.setup()
# middleware = SummarizationMiddleware(
#     model=model,
#     trigger=("messages", 3),
#     keep=("messages", 1)
# )#记忆管理
agent = create_agent(
    model=model,
    tools=[web_search],
    system_prompt=system_prompt,
    # middleware=[middleware],
    checkpointer=checkpointer,
    # response_format=AnswerInfo
)

#########################################读取图片#################################################
image_path = "/data/lsx/ai/ziliao/food1.png"
with open(image_path, "rb") as img_file:
    img_bytes = img_file.read()
img_b64 = base64.b64encode(img_bytes).decode("utf-8")
multimodal_question = HumanMessage(content=[
    {
        "type": "image",
        "base64": img_b64,
        "mime_type": "image/png",
    },
    {"type": "text", "text": "帮我看看这些食材能做些什么？"}
])

#########################################对话#################################################
config: RunnableConfig = {"configurable": {"thread_id": "personal_chief_test"}}
# response = agent.invoke(
#     {"messages": [multimodal_question]},
#     config
# )
# for message in response["messages"]:
#     message.pretty_print()
# print(response['structured_response'])

response = agent.invoke(
    {"messages": [HumanMessage(content="我喜欢你的首推方案，可以说的更详细点吗？")]},
    config
)

# 友好打印
response['messages'][-1].pretty_print()