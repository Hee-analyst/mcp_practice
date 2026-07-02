"""
제주도 날씨 기반 실내외 관광지 추천 MCP 서버

- 공식 Python SDK인 `mcp` 패키지의 FastMCP를 사용한다.
- Tool 두 개를 등록한다.
    1) get_jeju_weather        : 지역을 입력받아 가상의 날씨를 무작위로 반환
    2) recommend_tourist_spot  : 날씨를 입력받아 실내/실외 관광 코스를 추천
- stdio(표준 입출력) 방식으로 실행되며, Claude Desktop/Claude Code 같은
  MCP 클라이언트가 이 프로세스를 서브프로세스로 띄워서 통신한다.
"""

import random

# FastMCP는 mcp 공식 SDK가 제공하는 고수준 서버 클래스다.
# @mcp.tool() 데코레이터만 붙이면 함수 시그니처(타입 힌트)와 docstring을
# 자동으로 읽어서 MCP Tool 스키마(JSON Schema)를 만들어준다.
from mcp.server.fastmcp import FastMCP

# 서버 이름은 클라이언트(Claude Desktop 등) 쪽에서 이 MCP 서버를 식별하는 데 쓰인다.
mcp = FastMCP("jeju-weather-guide")

# 제주 지역별로 그럴듯하게 보이도록 미리 정의해 둔 가상 날씨 상태 목록.
# 실제 기상청 API 없이 데모용으로 무작위 선택만 한다.
WEATHER_CONDITIONS = ["맑음", "구름 많음", "비", "흐림", "강풍"]


@mcp.tool()
def get_jeju_weather(region: str) -> str:
    """
    제주도 특정 지역의 (가상) 현재 날씨를 조회한다.

    Args:
        region: 날씨를 조회할 지역명 (예: "제주시", "서귀포시", "성산", "애월")

    Returns:
        "{지역}의 현재 날씨는 {날씨상태}입니다." 형식의 문자열.
        이 문자열(혹은 안의 날씨상태)을 recommend_tourist_spot의 입력으로 넘기면 된다.
    """
    # random.choice로 매 호출마다 날씨를 무작위로 뽑는다 -> 매번 결과가 달라짐.
    weather = random.choice(WEATHER_CONDITIONS)
    return f"{region}의 현재 날씨는 {weather}입니다."


# 날씨 상태별 추천 코스. 비/흐림처럼 야외활동이 불편한 날씨는 실내로,
# 맑음/구름 많음/강풍(강풍은 실외가 위험하므로 실내로 분류)은 상황에 맞게 나눈다.
INDOOR_SPOTS = ["제주 실내 박물관 투어", "카멜리아힐 온실", "제주 아쿠아플라넷", "이중섭 미술관"]
OUTDOOR_SPOTS = ["성산일출봉", "우도 해안도로", "한라산 둘레길", "협재 해수욕장"]

# 어떤 날씨 키워드가 들어오면 "실내 추천"으로 분기할지 정의.
RAIN_KEYWORDS = ["비", "흐림", "강풍"]


@mcp.tool()
def recommend_tourist_spot(weather: str) -> str:
    """
    날씨 정보를 입력받아 실내 또는 실외 관광 코스를 추천한다.

    Args:
        weather: 날씨 상태 문자열. get_jeju_weather의 반환값을 그대로 넣거나,
                 "비", "맑음"처럼 날씨 키워드만 넣어도 동작한다.

    Returns:
        추천 관광지 이름을 포함한 안내 문자열.
    """
    # weather 문자열 안에 비/흐림/강풍 관련 키워드가 있으면 실내 코스를 추천.
    # (get_jeju_weather의 반환값처럼 문장 형태로 들어와도 부분 문자열 매칭으로 처리됨)
    if any(keyword in weather for keyword in RAIN_KEYWORDS):
        spot = random.choice(INDOOR_SPOTS)
        return f"날씨({weather})가 야외활동에 적합하지 않아 실내 코스를 추천합니다: {spot}"

    spot = random.choice(OUTDOOR_SPOTS)
    return f"날씨({weather})가 맑아 실외 코스를 추천합니다: {spot}"


# 이 파일이 직접 실행될 때만 서버를 구동한다 (다른 모듈에서 import될 때는 실행 안 됨).
if __name__ == "__main__":
    # mcp.run()은 기본적으로 stdio transport로 서버를 시작한다.
    # 즉, 표준입력/출력을 통해 MCP 클라이언트(Claude Desktop 등)와 JSON-RPC 메시지를 주고받는다.
    # 클라이언트가 이 스크립트를 서브프로세스로 실행시키는 구조이므로,
    # 별도의 포트나 URL 설정 없이 config.json에 실행 명령만 등록하면 된다.
    mcp.run()
