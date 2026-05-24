import os
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
#from langchain.messages import HumanMessage, AIMessage, SystemMessage
from dotenv import load_dotenv
from langchain.agents.middleware import SummarizationMiddleware
from langgraph.checkpoint.memory import InMemorySaver
from langchain_core.runnables import RunnableConfig
load_dotenv()

base_url = os.getenv("NVIDIA_BASE_URL")
api_key = os.getenv("NVIDIA_API_KEY")
model = init_chat_model(
    model="deepseek-ai/deepseek-v4-flash",#"moonshotai/kimi-k2.6",#"meta/llama-3.3-70b-instruct",#"qwen/qwen3.5-122b-a10b",#
    model_provider="openai",
    base_url=base_url,
    api_key=api_key
)

checkpointer = InMemorySaver()
middleware = SummarizationMiddleware(
    model=model,
    trigger=("messages", 3),
    keep=("messages", 1)
)
agent = create_agent(
    model=model,
    middleware=[middleware],
    checkpointer=checkpointer,
)
config: RunnableConfig = {"configurable": {"thread_id": "1"}}
# 制造长会话历史
agent.invoke({"messages": "你好，我是李哥."}, config)
agent.invoke({"messages": "我最喜欢的运动是乒乓"}, config)
agent.invoke({"messages": "我最喜欢的动物是猫猫"}, config)
# 测试效果
final_response = agent.invoke({"messages": "你还记得我吗？"}, config)


for message in final_response["messages"]:
    message.pretty_print()