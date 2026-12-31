from langgraph.types import interrupt

from domain import SCENARIO, apply_approved, choose_option
from state_v3 import MissionState


def request_approval(state: MissionState):
    # TODO(Q5): interrupt로 작업을 멈추고 승인·거절·수정 응답을 분기한다.

    # 제안과 대안을 보여 주고 멈춘다. 사용자의 답이 answer에 들어온다
    answer = interrupt({
        "제안": state["proposal"],       # Q2에서 summary를 저장한 필드
        "선택": state["option_id"],      # 지금 승인하면 적용될 ID
        "대안": SCENARIO["options"],     # 고를 수 있는 선택지 목록
    })

    # 수정 상황에서의 응답
    if answer["decision"] == "edit":  # 수정
        if choose_option(answer["option_id"]):
            return {"decision": "again", "option_id": answer["option_id"]}
        return {"decision": "again"}

    # 승인 및 거절 상황 응답
    return {"decision": answer["decision"]}


def route_approval(state: MissionState):
    return state["decision"]


def execute_approved(state: MissionState):
    # TODO(Q5): 확정된 옵션과 미션 ID·원본 상태로 승인 작업을 적용한다.

    # 승인한 ID로 선택지 딕셔너리를 찾는다
    choosed_option = choose_option(state["option_id"])

    # 미션을 시작할 때의 데이터와 비교한 뒤 저장한다
    result = apply_approved(choosed_option, state["operation_id"], state["baseline"])

    # 처리 결과 문구를 result에 저장한다
    return {"result": result}


def reject_change(state: MissionState):
    return {"result": "거절했습니다. 업무 데이터는 변경하지 않았습니다."}
