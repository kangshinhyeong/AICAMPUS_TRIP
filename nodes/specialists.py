import json

from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langgraph.runtime import Runtime
from langchain_core.tools import tool

from domain import SCENARIO
from state_v3 import MissionContext, MissionState
from tools import DOMAIN_TOOLS


def build_specialists(model, search_tool):
    # TODO(Q1): 역할마다 읽기 전용 도구를 선택해 전문 Agent를 두 개 구성한다.
    # 전체 도구 목록: 문서 검색 도구 + 업무 함수들을 도구로 바꾼 것

    # 도구를 이름으로 찾을 수 있게 정리한다
    tools_by_name = {search_tool.name: search_tool}
    for function in DOMAIN_TOOLS:
        t = tool(function)
        tools_by_name[t.name] = t

    tour_role = SCENARIO["roles"][0]     # 관광 담당
    budget_role = SCENARIO["roles"][1]   # 일정·예산 담당

    # 역할에 적힌 이름으로 도구를 꺼낸다
    tour_tools = [tools_by_name[name] for name in tour_role["tools"]]
    budget_tools = [tools_by_name[name] for name in budget_role["tools"]]

    # 담당자별로 Agent를 만든다
    tour_agent = create_agent(model=model, tools=tour_tools, system_prompt=tour_role["brief"])
    budget_agent = create_agent(model=model, tools=budget_tools, system_prompt=budget_role["brief"])

    def tour_result(request):
        result = tour_agent.invoke({"messages": [HumanMessage(request)]})
        return result["messages"][-1].text

    def budget_result(request):
        result = budget_agent.invoke({"messages": [HumanMessage(request)]})
        return result["messages"][-1].text

    return tour_result, budget_result


def report_a(state: MissionState, runtime: Runtime[MissionContext]):
    request = json.dumps({"요청": state["request"], "상황": SCENARIO["event"],
                          "선호": state.get("preference", "")}, ensure_ascii=False)
    return {"expert_a": runtime.context["experts"][0](request)}


def report_b(state: MissionState, runtime: Runtime[MissionContext]):
    request = json.dumps({"요청": state["request"], "상황": SCENARIO["event"],
                          "선호": state.get("preference", "")}, ensure_ascii=False)
    return {"expert_b": runtime.context["experts"][1](request)}
