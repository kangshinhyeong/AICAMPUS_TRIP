# TRIP COMMAND 평가

초기값. 부산 관광지 AT-001 해양전시관(실내), AT-002 해안산책로(야외), AT-003 지역역사관(실내). TRIP-001은 2일 여행이며 첫날 AT-001 일정 한 건이 있다.

| 사례 | 퀘스트 | 도구와 입력 | 기대 결과 |
|---|---|---|---|
| T-N1 | Q1 | search_attractions(부산) | AT-001·002·003 |
| T-N2 | Q1 | search_attractions(부산, 실내) | AT-001·003 |
| T-N3 | Q2 | calculate_trip_cost(50000, 120000, 60000, 30000) | 합계 260,000원 |
| T-N4 | Q3 | add_itinerary_item(TRIP-001, 2, AT-002) | 둘째 날 일정 추가, 총 2건 |
| T-N5 | Q3 | add_itinerary_item(TRIP-001, 1, AT-003) | 첫날 AT-003 추가, 기존 AT-001 유지 |
| T-E1 | Q3 | add_itinerary_item(TRIP-999, 1, AT-001) | NOT_FOUND, 일정 1건 유지 |
| T-E2 | Q2 | calculate_trip_cost(-30000, 0, 0, 0) | INVALID_INPUT |
| T-E3 | Q3 | add_itinerary_item(TRIP-001, 1, AT-001) | DUPLICATE, 일정 1건 유지 |

## 도구 동작 명세

| 도구와 입력 | 성공 출력 | 실패 조건과 상태 변경 |
|---|---|---|
| `search_attractions(region, category=None)` | 관광지 ID·이름·지역·분류 목록. 지역과 분류는 초기 데이터의 값과 비교 | 지역이 비어 있으면 `INVALID_INPUT`. 일치하는 장소가 없으면 빈 목록. 읽기 전용 |
| `calculate_trip_cost(transport, lodging, food, activity)` | 항목별 비용과 합계 `total` | 음수·정수가 아닌 금액은 `INVALID_INPUT`. 읽기 전용 |
| `add_itinerary_item(trip_id, day, attraction_id)` | 추가한 여행 ID·일차·관광지 ID | 없는 여행·관광지는 `NOT_FOUND`, 여행 기간 밖의 일차는 `INVALID_INPUT`, 같은 여행·일차·관광지 조합은 `DUPLICATE`. 성공 시 일정 한 건만 추가 |

예시. 교통 50,000원, 숙박 120,000원, 식비 60,000원, 활동비 30,000원의 합은 260,000원이다. 같은 장소를 같은 날 두 번 추가하면 두 번째 요청은 실패한다.

## Q4 통합 확인

위 사례를 자연어 요청으로 다시 실행해 모델의 도구 선택, 도구 실행 후 모델 재호출, 최종 응답과 종료를 확인한다. 변경 사례는 초기 상태로 복원한 뒤 실행한다.
