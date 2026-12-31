from langgraph.graph import END, START, StateGraph

from nodes.approval import execute_approved, reject_change, request_approval, route_approval
from nodes.memory import load_preference
from nodes.specialists import report_a, report_b
from nodes.supervisor import summarize
from state_v3 import MissionContext, MissionState


def build_graph(checkpointer, store):
    # TODO(Q2): 가져온 노드와 엣지를 이어 그래프를 구성한다. 승인 분기와 체크포인터·Store도 연결한다.
    builder = StateGraph(MissionState, context_schema=MissionContext)

    # 노드 등록
    builder.add_node("load_preference", load_preference)     # 선호 조회
    builder.add_node("report_a", report_a)                   # 담당자 A
    builder.add_node("report_b", report_b)                   # 담당자 B
    builder.add_node("summarize", summarize)                 # Supervisor
    builder.add_node("request_approval", request_approval)   # 승인
    builder.add_node("execute_approved", execute_approved)   # 승인했을 때
    builder.add_node("reject_change", reject_change)         # 거절했을 때

     # 선호 조회 → 담당자 A → 담당자 B → Supervisor → 승인
    builder.add_edge(START, "load_preference")
    builder.add_edge("load_preference", "report_a")
    builder.add_edge("report_a", "report_b")
    builder.add_edge("report_b", "summarize")
    builder.add_edge("summarize", "request_approval")
    # 승인 분기
    builder.add_conditional_edges("request_approval", route_approval, {
        "approve": "execute_approved",
        "reject": "reject_change",
        "again": "request_approval",
    }) # path_map 지정: README Q5 요건
    builder.add_edge("execute_approved", END)
    builder.add_edge("reject_change", END)

    # 체크포인터와 Store를 연결, 실행할 수 있는 그래프로 만든다
    return builder.compile(checkpointer=checkpointer, store=store)
