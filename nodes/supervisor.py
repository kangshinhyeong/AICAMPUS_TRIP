import json

from langgraph.runtime import Runtime

from domain import SCENARIO
from state_v3 import MissionContext, MissionState


def summarize(state: MissionState, runtime: Runtime[MissionContext]):
    # TODO(Q2): 두 보고서와 선호·옵션을 총괄에게 넘기고 허용된 옵션만 반환한다.
    # 문제 설명(README의 Q2)에 넣을 자료가 정확히 명시 = 두 보고서와 상황, 사용자 선호, 선택지를 JSON 문자열로 변환해 Supervisor에 전달
    payload = json.dumps({
        "보고서 A": state["expert_a"],
        "보고서 B": state["expert_b"],
        "상황": SCENARIO["event"],
        "선호": state.get("preference", ""),   # 저장된 선호가 없으면 빈 문자열
        "선택지": SCENARIO["options"],
    }, ensure_ascii=False) 

    # Supervisor는 summary와 option_id가 든 딕셔너리를 돌려준다
    report = runtime.context["supervisor"](payload)
    option_id = report["option_id"]

    # print(report)
    # print(option_id)

    # 시나리오에 있는 선택지 ID만 모은다: ["museum", "hold"]
    allowed = []
    for option in SCENARIO["options"]:
        allowed.append(option["id"])

    # 목록에 없는 ID를 골랐으면 추천 선택지로 바꾼다
    if option_id not in allowed:
        option_id = SCENARIO["recommended"]

    # 바뀐 필드만 반환한다. summary는 proposal에 저장한다
    return {"proposal": report["summary"], "option_id": option_id}

