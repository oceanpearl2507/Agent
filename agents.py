
from langchain_openai import ChatOpenAI
from langchain.tools import tool
import requests

api_key = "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"


# 1. Create Tool
@tool
def get_products() -> str:
    """Fetch list of products from Fake Store API."""

    print("Get Products Tool Called")

    response = requests.get(
        "https://fakestoreapi.com/products",
        timeout=15
    )

    data = response.json()

    products = []

    for item in data:
        products.append({
            "id": item["id"],
            "title": item["title"],
            "price": item["price"],
            "category": item["category"]
        })

    return str(products)


# 2. Initialize LLM
llm = ChatOpenAI(
    model="gpt-4o",
    api_key=api_key
)


# 3. Bind Tools
llm_with_tools = llm.bind_tools([get_products])


# 4. User Input
prompt = input("Enter prompt: ")


# 5. First LLM Call
response = llm_with_tools.invoke(prompt)


# 6. Tool Mapping
tool_map = {
    "get_products": get_products
}


# 7. Store Messages
messages = [
    {"role": "user", "content": prompt},
    response
]


# 8. Execute Tool
if response.tool_calls:

    for tool_call in response.tool_calls:

        tool_name = tool_call["name"]
        tool_args = tool_call["args"]

        tool_output = tool_map[tool_name].invoke(tool_args)

        messages.append({
            "role": "tool",
            "tool_call_id": tool_call["id"],
            "content": str(tool_output)
        })

    # 9. Second LLM Call
    final_msg = llm_with_tools.invoke(messages)

    print("\nAI Response:")
    print(final_msg.content)

else:
    print(response.content)
