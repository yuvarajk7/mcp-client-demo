import asyncio

from fastmcp import Client
from fastmcp.client.transports import StreamableHttpTransport, StdioTransport

from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from langchain_openai import ChatOpenAI

from dotenv import load_dotenv

load_dotenv()


async def stdio_client():
    transport = StdioTransport(
        command="npx",
        args=["-y", "@upstash/context7-mcp"]
    )
    print(transport)

    stdio_client = Client(transport)

    async with stdio_client as client:
        tools = await client.list_tools()
        print("Tools Count:", len(tools))

        print("Tools #1:", tools[0])
        print("Tools #2:", tools[1])
        print("--"*120)
        response = await client.call_tool( "resolve-library-id", 
            {
                "libraryName": "scikit-learn",
                "query": "What is scikit-learn?"
            }
        )

        print("Response:", response.content[0].text[:1500])

        print("--"*120)

        docs = await client.call_tool( "query-docs",
            {
                "libraryId": "/scikit-learn/scikit-learn",
                "query": "I want to fetch the documentation of the package"
            }
        )
        print("Docs:", docs.content[0].text[:1500])

        print("--"*120)

async def http_client():
    transport = StreamableHttpTransport(
        url="https://mcp.context7.com/mcp"
    )
    print(transport)

    http_client = Client(transport)

    async with http_client as client:
        tools = await client.list_tools()
        print("Tools Count:", len(tools))

        print("Tools #1:", tools[0])
        print("Tools #2:", tools[1])
        print("-"*120)
        response = await client.call_tool( "resolve-library-id", 
            {
                "libraryName": "scikit-learn",
                "query": "What is scikit-learn?"
            }
        )

        print("Response:", response.content[0].text[:1500])

        print("-"*120)

        docs = await client.call_tool( "query-docs",
            {
                "libraryId": "/scikit-learn/scikit-learn",
                "query": "I want to fetch the documentation of the package"
            }
        )
        print("Docs:", docs.content[0].text[:1500])

        print("-"*120)

async def multi_server_client():
    client = MultiServerMCPClient(
        {
            "contecxt7": {
                "url": "https://mcp.context7.com/mcp",
                "transport": "streamable-http"
            },
            "met-museum": {
                "command": "npx",
                "args": ["-y", "metmuseum-mcp"],
                "transport": "stdio"
            }        
        }
    )

    openai_model = ChatOpenAI(model="gpt-4o-mini")

    tools = await client.get_tools()

    checkpointer = InMemorySaver()

    config = {
        "configurable": {"thread_id": "conversation_id"}
    }

    agent = create_agent(
        model=openai_model,
        tools=tools,
        checkpointer=checkpointer,
    )

    response = await agent.ainvoke(
        {
            "messages": [
                {
                    "role": "system",
                    "content": "You are a smart, useful agent with tools to access code library documentation and art museum collections."
                },
                {
                    "role": "user",
                    "content": "Give a breif introduction of what you do and the tools you have access to."
                }
            ]
        },
        config = config
    )

    print(response["messages"][-1].content)

    while True:
        choice = input("Ask the agent a question. Enter choice 1 or 2 :")

        if choice == "1":
            print("Your question")
            query = input("> ")
            response = await agent.ainvoke(
                {"messages": [{"role": "user", "content": query}]},
                config = config
            )
            print(response["messages"][-1].content)
        else:
            print("Exiting...")
            break


async def main():
    # await stdio_client()
    #await http_client()
    await multi_server_client()

if __name__ == "__main__":
    asyncio.run(main())
