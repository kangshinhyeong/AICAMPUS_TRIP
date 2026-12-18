from langchain_core.messages import AIMessage, SystemMessage # AIMessage 사용 안 하고 tools_condition 사용할 예정
from langchain_core.tools import tool # tools.py에 적용
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from tools import DOMAIN_TOOLS

SYSTEM_PROMPT = (
    "한국어로 답변하세요. 데이터 조회·계산·변경 요청은 해당 도구를 사용하세요. "
    "ID나 필수 입력이 빠지면 확인 질문을 하세요. 명시적으로 입력한 ID나 값을 임의로 "
    "바꾸지 마세요. 요청한 변경 도구는 한 번만 호출하세요. "
    "실행 결과를 받으면 답하고, 실패한 도구를 같은 입력으로 반복하지 마세요. "
    "변경 도구가 실패하면 값을 바꾸거나 중간 단계를 대신 실행하지 말고 실패 이유만 보고하세요."
)

def build_agent(model=None):
    # TODO(Q4): 도메인 함수를 Tool로 등록하고 ChatOpenAI에 bind_tools로 연결한다.

    # 1. tool.py에 @tool 등록함 ㅎ
    tool_list = list(DOMAIN_TOOLS)

    # 2. model을 '전달하지 않으면' ChatOpenAI를 사용하라는 게 조건
    if model is None:
        model = ChatOpenAI(model = "gpt-6-luna")

    # 3. bind_tools로 연결
    binded_model = model.bind_tools(tool_list)

    # TODO(Q4): MessagesState를 받아 모델을 호출하고 응답 메시지를 반환하는 노드를 작성한다.
    builder = StateGraph(MessagesState)

    def agent(state: MessagesState):
        system = SystemMessage(content=SYSTEM_PROMPT)
        response = binded_model.invoke([system] + state["messages"])
        return {"messages": [response]}

    # Agent 노드 등록
    builder.add_node("agent", agent)

    # TODO(Q4): 마지막 AI 응답에 tool_calls가 있으면 tools, 없으면 END를 선택한다.
    # tools_condition import 해서 사용
    tools = ToolNode(tool_list)
    builder.add_node("tools", tools)

    # TODO(Q4): START → 모델, 모델 → 도구 또는 END, 도구 → 모델을 연결하고 컴파일한다.
    builder.add_edge(START, "agent")
    builder.add_conditional_edges("agent", tools_condition)
    builder.add_edge("tools", "agent")

    # main.py 에서 graph = build_agent()로 호출
    return builder.compile()

    raise NotImplementedError("agent.py의 LangGraph TODO를 작성하세요.")
