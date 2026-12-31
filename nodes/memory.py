from uuid import uuid4

from langgraph.runtime import Runtime

from domain import current_snapshot
from state_v3 import MissionContext, MissionState


def load_preference(state: MissionState, runtime: Runtime[MissionContext]):
    # TODO(Q4): 사용자별 Store에 선호를 저장·조회하고 새 미션의 체크포인트 필드를 초기화한다.

    # 사용자마다 따로 저장되도록 user_id를 넣는다
    namespace = ("v3_preferences", state["user_id"])
    
    # 이번에 입력한 선호가 있을 때만 저장한다
    if state["preferred"]:
        runtime.store.put(namespace, "profile", {"preference": state["preferred"]})


    # 저장된 선호를 읽는다. 저장한 적이 없으면 빈 문자열로 둔다
    item = runtime.store.get(namespace, "profile")
    preference = ""
    if item:
        preference = item.value["preference"]

    # 새 미션에 필요한 필드를 채우고, 결정과 결과는 비운다
    return {
        "preference": preference,
        "operation_id": uuid4().hex,      # 이번 미션의 고유 ID
        "baseline": current_snapshot(),   # 미션을 시작할 때의 업무 데이터
        "decision": "",
        "result": "",
    }
