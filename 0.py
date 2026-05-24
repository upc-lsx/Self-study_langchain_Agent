import os
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import HumanMessage, AIMessage, SystemMessage
from dotenv import load_dotenv
#########################################初始化模型#################################################
load_dotenv()
base_url = os.getenv("NVIDIA_BASE_URL")
api_key = os.getenv("NVIDIA_API_KEY")

model = init_chat_model(
    model="meta/llama-3.3-70b-instruct",#"qwen/qwen3.5-122b-a10b",#"deepseek-ai/deepseek-v4-flash",#
    model_provider="openai",
    base_url=base_url,
    api_key=api_key
)
#print(type(model))

#########################################访问模型#################################################
# response = model.invoke("你是谁？")
# print(response)

# stream = model.stream("你是谁？")
# for chunk in stream:
#     print(chunk.content, end="", flush=True)


#########################################Agent访问#################################################
#agent = create_agent(model=model)
# response = agent.invoke({
#     "messages": [{"role": "user", "content": "你是谁？"}]
# })
# print(response)

# response = agent.stream(
#     {"messages": [{"role": "user", "content": "你是谁？"}]},
#     stream_mode="messages"
# )
# for token, metadata in response:
#     if token.content:
#         print(token.content, end="", flush=True)

#########################################Agent消息#################################################
@tool
def getWeather(location: str) -> str:
    """
    Get the weather in a given location.
    Args:
        location: city name or coordinates
    """
    return f"Current weather in {location} is sunny"

agent = create_agent(model=model,tools=[getWeather])

response = agent.invoke({
    "messages": [
        # {"role": "system", "content": "你是一个热心的AI助手."},
        # {"role": "user", "content": "你好，我是李哥."},
        # {"role": "assistant", "content": "你好，李哥，很高兴认识你."},
        # {"role": "user", "content": "杭州今天天气如何?"},
        SystemMessage("请使用工具获取天气信息."),
        HumanMessage("你好，我是李哥."),
        AIMessage(content="你好，李哥，很高兴认识你."),
        HumanMessage(content="杭州今天天气如何？")
    ]
})

#print(response)

for message in response['messages']:
    message.pretty_print()