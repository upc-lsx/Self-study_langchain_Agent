import os
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import HumanMessage, AIMessage, SystemMessage
# langchain提供的checkpointer的默认实现，基于内存存储
from langgraph.checkpoint.memory import InMemorySaver
import sqlite3
from langgraph.checkpoint.sqlite import SqliteSaver
from dotenv import load_dotenv
load_dotenv()

base_url = os.getenv("NVIDIA_BASE_URL")
api_key = os.getenv("NVIDIA_API_KEY")
model = init_chat_model(
    model="deepseek-ai/deepseek-v4-flash",#"moonshotai/kimi-k2.6",#"meta/llama-3.3-70b-instruct",#"qwen/qwen3.5-122b-a10b",#
    model_provider="openai",
    base_url=base_url,
    api_key=api_key
)


#########################################短期记忆——内存#################################################
# agent = create_agent(
#     model=model,
#     checkpointer=InMemorySaver()
# )
# config = {"configurable": {"thread_id": "thread_1"}}
# response = agent.invoke(
#     {"messages": [HumanMessage(content="你好，我叫李哥，我最喜欢小狗。")]},
#     config 
# )

# print(response)

# # 第二次调用，询问我的信息，这次带上thread_id，唤起记忆
# response = agent.invoke(
#     {"messages": [HumanMessage(content="我最喜欢的动物是什么？")]},
#     config # 调用时添加thread_id
# )

# print(response)
#########################################短期记忆——内存#################################################
checkpointer = SqliteSaver(sqlite3.connect("/data/lsx/ai/ziliao/checkpoint.db", check_same_thread=False))
checkpointer.setup()
agent = create_agent(
    model=model,
    checkpointer=checkpointer
)
config = {"configurable": {"thread_id": "thread_2"}}
response = agent.invoke(
    {"messages": [HumanMessage(content="你好，我叫李哥，我最喜欢猫猫。")]},
    config 
)

print(response)

response = agent.invoke(
    {"messages": [HumanMessage(content="我最喜欢的动物是什么？")]},
    config
)

print(response)