import os
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import HumanMessage, AIMessage, SystemMessage
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from typing import Literal
load_dotenv()
base_url = os.getenv("NVIDIA_BASE_URL")
api_key = os.getenv("NVIDIA_API_KEY")

model = init_chat_model(
    model="deepseek-ai/deepseek-v4-flash",#"moonshotai/kimi-k2.6",#"meta/llama-3.3-70b-instruct",#"qwen/qwen3.5-122b-a10b",#
    model_provider="openai",
    base_url=base_url,
    api_key=api_key
)
@tool
def square_root(x: float) -> float:
    """计算指定数字的平方根"""
    return x ** 0.5

# 例如一个查询天气的tool
class WeatherInput(BaseModel):
    """查询天气的输入参数."""
    location: str = Field(description="City name or coordinates")
    units: Literal["celsius", "fahrenheit"] = Field(
        default="celsius",
        description="Temperature unit preference"
    )
    include_forecast: bool = Field(
        default=False,
        description="Include 5-day forecast"
    )

# 定义一个查询天气的tool
@tool(args_schema=WeatherInput)
def get_weather(location: str, units: str = "celsius", include_forecast: bool = False) -> str:
    """Get current weather and optional forecast."""
    temp = 22 if units == "celsius" else 72
    result = f"Current weather in {location}: {temp} degrees {units[0].upper()}"
    if include_forecast:
        result += "\nNext 5 days: Sunny"
    return result

agent = create_agent(model=model,tools=[square_root,get_weather])

# print(square_root.invoke({"x": 467}))
# print(get_weather.invoke({"location": "杭州", "include_forecast": True}))
# 调用智能体
response=agent.invoke(
    {"messages": [HumanMessage(content="467和529的平方根是多少?")]},
)
for message in response['messages']:
    message.pretty_print()
    

# for token, metadata in agent.stream(
#     {"messages": [HumanMessage(content="北京和杭州接下来几天天气如何?")]},
#     stream_mode="messages"
# ):
#     print(token.content, end="", flush=True)