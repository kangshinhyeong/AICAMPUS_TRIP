from storage import load_data, save_data


def success(**data):
    return {"ok": True, "data": data}


def failure(code, message):
    return {"ok": False, "error": {"code": code, "message": message}}


def find(records, record_id):
    return next((record for record in records if record["id"] == record_id), None)


def valid_text(value):
    return isinstance(value, str) and bool(value.strip())


def valid_amount(value):
    return type(value) is int and value >= 0

from langchain_core.tools import tool

@tool
def search_attractions(region: str, category: str | None = None) -> dict:
    """
    지역과 선택 분류로 관광지 목록을 조회한다.

    category는 "실내" 또는 "야외"만 쓴다. 장소 이름·운영 시간·요금 같은 정보는
    이 도구에 없으므로 문서 검색 도구로 확인한다.
    """
    # TODO(Q1): 지역과 분류를 검사하고 일치하는 관광지 목록을 반환한다.
    if region == None :
        return failure("INVALID_INPUT", "지역은 필수 정보입니다.")

    data = load_data()

    attractions = data["attractions"]

    result = []

    for attraction in attractions:
        if attraction["region"] == region:
            # 분류를 지정하면 두 조건을 모두 만족하는 관광지'만' 반환
            if category is None or attraction["category"] == category:
                result.append(attraction)

    # 중요) 함수의 반환 값은 dict 여야 함. return result나 success(result)하면 오류가 발생하거나 추후 문제가 됨.
    # success(**data) 의 **data 는 key value 받겠다는 말
    return success(attractions = result)
    
    raise NotImplementedError("search_attractions 구현 필요")

@tool
def calculate_trip_cost(transport: int, lodging: int, food: int, activity: int) -> dict:
    """교통·숙박·식비·활동 비용을 원 단위로 합산한다."""
    # TODO(Q2): 각 금액을 검증하고 항목별 금액과 합계를 반환한다.

    # 반환값이 될 합계
    total = 0

    check_list = [transport, lodging, food, activity]

    for i in check_list:
        if valid_amount(i) == False:
            return failure("INVALID_INPUT", "비용은 0 이상의 정수를 입력해야 합니다.")

    total = sum(check_list)

    return success(
        transport=transport,
        lodging=lodging,
        food=food,
        activity=activity,
        total=total
    )

    raise NotImplementedError("calculate_trip_cost 구현 필요")

@tool
def add_itinerary_item(trip_id: str, day: int, attraction_id: str) -> dict:
    """여행의 지정 일차에 관광지를 한 건 등록한다."""
    # TODO(Q3): 여행·관광지·일차·중복 여부를 검증한 뒤 한 건 저장한다.\
    
    # 데이터 불러오기
    data = load_data()

    # 1. NOT_FOUND
    # 여행, 관광지 find(존재 여부 검사 함수로 추정) 함수로 존재 여부 검증
    # find 안에서 id를 찾기 때문에(if record["id"] == record_id) 그걸 유의하고 데이터 호출
    is_trip = find(data["trips"], trip_id)
    is_attraction = find(data["attractions"], attraction_id)

    for i in [is_trip, is_attraction]:
        if i is None:
            return failure("NOT_FOUND", "여행, 관광지를 입력해야 합니다.")

    # 2. INVALID_INPUT
    # 여행 기간을 벗어났는지 검증
    # 여행에 0일차 없이 1일차부터 있다고 가정
    if (1 <= day <= is_trip["days"]) == False:
        return failure("INVALID_INPUT", "여행 기간 내의 일정을 선택해야 합니다.")

    # 3. DUPLICATE
    for already_exist in data["itineraries"]:
        if (
            already_exist["trip_id"] == trip_id and
            already_exist["day"] == day and
            already_exist["attraction_id"] == attraction_id
        ):   return failure("DUPLICATE", "중복된 일정입니다.")

    # 4. 검증을 다 통과하면 일정 추가
    new_schedule = {"trip_id": trip_id, "day": day, "attraction_id": attraction_id}

    data["itineraries"].append(new_schedule)

    save_data(data)

    # 문제의 요구 조건: 반환값 = *추가한* trip_id, day, attraction_id
    return success(**new_schedule)

    raise NotImplementedError("add_itinerary_item 구현 필요")


DOMAIN_TOOLS = (search_attractions, calculate_trip_cost, add_itinerary_item)
