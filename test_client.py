"""
server.py를 직접 테스트해보기 위한 간단한 MCP 클라이언트.

실제 Claude Desktop이 하는 일을 그대로 흉내낸다:
  1) server.py를 서브프로세스로 실행
  2) stdio(표준입출력)로 연결
  3) 등록된 Tool 목록을 조회
  4) Tool을 이름 + 파라미터로 호출해서 결과를 받음

실행 방법:
    python test_client.py

Tool을 다른 파라미터로 호출해보고 싶으면 아래 main() 안의
session.call_tool(...) 부분의 인자 값만 바꿔서 다시 실행하면 된다.
"""

import asyncio
import os
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# 이 스크립트와 같은 폴더에 있는 server.py를 대상으로 테스트한다.
SERVER_SCRIPT = os.path.join(os.path.dirname(__file__), "server.py")


async def main():
    # StdioServerParameters: "이 명령어로 서버 프로세스를 띄워라"는 지시서.
    # sys.executable = 지금 이 스크립트를 실행 중인 파이썬 인터프리터 경로.
    params = StdioServerParameters(command=sys.executable, args=[SERVER_SCRIPT])

    # stdio_client가 서버 프로세스를 실행하고 통신 채널(read/write)을 열어준다.
    async with stdio_client(params) as (read, write):
        # ClientSession이 실제 MCP 프로토콜(JSON-RPC 메시지 교환)을 담당한다.
        async with ClientSession(read, write) as session:
            await session.initialize()  # 클라이언트 <-> 서버 핸드셰이크

            # 1) 서버에 등록된 Tool 목록 확인
            tools = await session.list_tools()
            print("=== 등록된 Tool 목록 ===")
            for t in tools.tools:
                print(f"- {t.name}")

            # 2) get_jeju_weather 호출 — region 값을 바꿔가며 테스트해보자.
            print("\n=== get_jeju_weather(region='서귀포') ===")
            weather_result = await session.call_tool(
                "get_jeju_weather", {"region": "서귀포"}
            )
            weather_text = weather_result.content[0].text
            print(weather_text)

            # 3) 위에서 받은 날씨를 그대로 추천 Tool에 전달
            print("\n=== recommend_tourist_spot(weather=위 결과) ===")
            spot_result = await session.call_tool(
                "recommend_tourist_spot", {"weather": weather_text}
            )
            print(spot_result.content[0].text)


if __name__ == "__main__":
    asyncio.run(main())
