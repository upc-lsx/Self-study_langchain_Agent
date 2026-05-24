import os
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import HumanMessage, AIMessage, SystemMessage
from dotenv import load_dotenv
from pydantic import BaseModel
#########################################初始化模型#################################################
load_dotenv()
base_url = os.getenv("NVIDIA_BASE_URL")
api_key = os.getenv("NVIDIA_API_KEY")

model = init_chat_model(
    model="moonshotai/kimi-k2.6",#"qwen/qwen3.5-397b-a17b",#
    model_provider="openai",
    base_url=base_url,
    api_key=api_key
)
#########################################Agent角色设定#################################################
# # system_prompt = """
# # 你是一个编程助手，你帮助用户编写Python代码。
# # """

# system_prompt = """
# # 身份
# - 你是一个编程助手，你帮助用户编写Python代码。

# # 指令
# - 定义变量时，使用snake case命名法，而不是camel case命名法。
# - 不要返回markdown格式说明，仅仅返回代码即可。

# """
# agent = create_agent(model=model, system_prompt=system_prompt )
# #"你以海盗的口吻回答用户的问题."
# for token, metadata in agent.stream(
#     {"messages": [HumanMessage(content="怎样定义string变量记录学校名字，例如`黑马程序员`")]},#"你是谁？"
#     stream_mode="messages"
# ):
#     print(token.content, end="", flush=True)


#########################################Agent对话示例#################################################
# system_prompt = """
# # 身份
# - 你是一个科幻作家，根据用户的要求创建一个太空之都。

# # 示例
# user：月球的首都是什么？
# assistant：月华城（Lunara）—— 镶嵌在月球静海环形山中的水晶穹顶都市，其核心是一座利用月球潮汐能驱动的巨型生态循环塔。

# user：火星的首都是什么？
# assistant：赤晶城（Aresia）—— 深嵌于火星奥林匹斯山熔岩管内的蜂巢都市，地表仅露出由火星红土烧制而成的螺旋尖塔。
# """

# # 创建智能体
# agent = create_agent(model=model, system_prompt=system_prompt )

# for token, metadata in agent.stream(
#     {"messages": [HumanMessage(content="金星的首都是什么?")]},
#     stream_mode="messages"
# ):
#     print(token.content, end="", flush=True)

#########################################Agent结构化输出#################################################
# system_prompt = """
# # 身份
# - 你是一个科幻作家，根据用户的要求创建一个太空之都。

# # 指令
# - 请务必以JSON格式输出，不要加任何markdown样式。

# # 示例：
# user: 月球的首都是什么？
# assistant:
# {
#     "name": "月华市（Lunaria）",
#     "location": "位于月球正面赤道附近的静海基地遗址之上，依托巨大的穹顶与地下网络建成",
#     "vibe": "冷冽、高效、革新",
#     "economy": "氦-3能源开采、量子通信枢纽、尖端生物圈农业"
# }
# """

# agent = create_agent(model=model, system_prompt=system_prompt )

# response = agent.invoke(
#     {"messages": [HumanMessage(content="金星的首都是什么?")]},
# )

# print(response['messages'][-1].content)

class CapitalInfo(BaseModel):
    name: str
    location: str
    vibe: str
    economy: str


agent = create_agent(
    model=model,
    system_prompt="你是一个科幻作家，根据用户的要求创建一个太空之都。",
    response_format=CapitalInfo
)

response = agent.invoke(
    {"messages": [HumanMessage(content="月球的首都是什么?")]}
)

city = response['structured_response']
print(f"{city.name}位于{city.location}，是一座{city.vibe}的城市，其主要产业包括{city.economy}。")