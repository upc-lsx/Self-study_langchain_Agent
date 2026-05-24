import os
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import HumanMessage, AIMessage, SystemMessage
from dotenv import load_dotenv
from langchain_community.utilities import OpenWeatherMapAPIWrapper
from pyowm.commons.exceptions import NotFoundError
load_dotenv()

base_url = os.getenv("NVIDIA_BASE_URL")
api_key = os.getenv("NVIDIA_API_KEY")
model = init_chat_model(
    model="deepseek-ai/deepseek-v4-flash",#"moonshotai/kimi-k2.6",#"meta/llama-3.3-70b-instruct",#"qwen/qwen3.5-122b-a10b",#
    model_provider="openai",
    base_url=base_url,
    api_key=api_key
)


CITY_MAP = {
    "北京": "Beijing,CN", "上海": "Shanghai,CN", "广州": "Guangzhou,CN",
    "深圳": "Shenzhen,CN", "杭州": "Hangzhou,CN", "成都": "Chengdu,CN",
    "武汉": "Wuhan,CN", "西安": "Xi'an,CN", "重庆": "Chongqing,CN",
    "南京": "Nanjing,CN", "天津": "Tianjin,CN", "苏州": "Suzhou,CN"
}

@tool
def get_current_name(city: str) -> str:
    """当查询天气的输入为中文城市名时，转换为适配OpenWeatherMapAPIWrapper输入的英文。"""
    city_input = city.strip()
    query = CITY_MAP[city_input]
    return query


weather = OpenWeatherMapAPIWrapper()
# weather_data = weather.run("London,GB")
# print(weather_data)
tools = [weather.run, get_current_name]
agent = create_agent(model=model,tools=tools)
response=agent.invoke(
    {"messages": [HumanMessage(content="北京和杭州接下来几天天气如何?")]},
)

# for message in response['messages']:
#     message.pretty_print()
print(response['messages'][-1].content)