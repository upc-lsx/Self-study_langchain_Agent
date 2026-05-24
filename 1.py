import os
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import HumanMessage, AIMessage, SystemMessage
from dotenv import load_dotenv
import base64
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
#########################################Agent多模态#################################################
agent = create_agent(model=model)
# message = HumanMessage([
#         {"type": "text", "text": "这些图描绘了什么内容？"},
#         {"type": "image", "url": "https://img.cdn1.vip/i/69faebf15af01_1778052081.webp"},
        
#     ])

# response = agent.stream(
#     {"messages": [message]},
#     stream_mode="messages"
# )

# for token, metadata in response:
#     if token.content:
#         print(token.content, end="", flush=True)
image_path = "/data/lsx/ai/ziliao/dog_and_girl.jpeg"
with open(image_path, "rb") as img_file:
    img_bytes = img_file.read()
img_b64 = base64.b64encode(img_bytes).decode("utf-8")
multimodal_question = HumanMessage(content=[
    {
        "type": "image",
        "base64": img_b64,
        "mime_type": "image/jpeg",
    },
    {"type": "text", "text": "这些图描绘了什么内容？"}
])

for token, metadata in agent.stream(
    {"messages": [multimodal_question]},
    stream_mode="messages"
):
    print(token.content, end="", flush=True)