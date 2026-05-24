import os
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import HumanMessage, AIMessage, SystemMessage
from dotenv import load_dotenv
from langchain_tavily import TavilySearch
from pydantic import BaseModel, Field
load_dotenv()

base_url = os.getenv("NVIDIA_BASE_URL")
api_key = os.getenv("NVIDIA_API_KEY")
model = init_chat_model(
    model="deepseek-ai/deepseek-v4-flash",#"moonshotai/kimi-k2.6",#"meta/llama-3.3-70b-instruct",#"qwen/qwen3.5-122b-a10b",#
    model_provider="openai",
    base_url=base_url,
    api_key=api_key
)



# # 初始化工具，并设置参数，具体参数设置参考官网
# search_tool = TavilySearch(
#     max_results=5,
#     topic="general",
#     # include_answer=False,
#     # include_raw_content=False,
#     # include_images=False,
#     # include_image_descriptions=False,
#     # search_depth="basic",
#     # time_range="day",
#     # include_domains=None,
#     # exclude_domains=None
# )

# #print(search_tool.invoke("杭州今天天气如何？"))

# agent = create_agent(model=model,tools=[search_tool],system_prompt="你是一个智能助手，你使用工具来解决用户问题。")
# response=agent.invoke(
#     {"messages": [HumanMessage(content="蒸蚌是什么梗?")]},
# )

# for message in response['messages']:
#     message.pretty_print()

tavily = TavilySearch(
    max_results=5,
    topic="general"
)

@tool
def web_search(query: str):
    """Search the web for information"""
    return tavily.invoke(query)

class Reference(BaseModel):
    title: str = Field(description="The title of the web page cited in the answer")
    url: str = Field(description="The url of the web page cited in the answer")

class AnswerInfo (BaseModel):
    answer: str = Field(description="The final answer for user")
    reference: list[Reference] = Field(description="The web pages cited in the answer")
    

agent = create_agent(
    model=model,
    tools=[web_search],
    system_prompt="你是一个智能助手，你使用工具来解决用户问题。",
    response_format=AnswerInfo
)

response = agent.invoke(
    {"messages": [HumanMessage(content="蒸蚌是什么梗？")]},
)

print(response['structured_response'])