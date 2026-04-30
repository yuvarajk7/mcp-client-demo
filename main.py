import asyncio

from fastmcp import Client
from fastmcp.client.transports import StreamableHttpTransport, StdioTransport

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

async def main():
    # await stdio_client()
    await http_client()


if __name__ == "__main__":
    asyncio.run(main())
