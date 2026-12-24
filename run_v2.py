import os

from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().with_name(".env"), encoding="utf-8-sig")

from agent_v2 import answer_question, build_agent


def main():
    if not os.getenv("OPENAI_API_KEY"):
        raise SystemExit("프로젝트 폴더의 .env에 OPENAI_API_KEY를 입력하세요.")
    runner, model, reviewer = build_agent()

    # questions = [
    #     # Level 1. 기본 검색
    #     "부산 해양전시관에서 유모차를 빌릴 수 있어? 몇 대나 있어?",
    #     "지역역사관에 단체로 방문하면 마지막 입장은 몇 시야?",
    #     "국립경주박물관의 연꽃무늬 탁본 체험은 몇 시에 시작해서 몇 분 동안 진행해?",
    #     "여수 스카이타워 전망대의 항구 소리 녹음 체험은 언제부터 예약할 수 있어?",

    #     # Level 2. 조건 및 예외 처리
    #     "7월 토요일에 부산 해양전시관에 오후 6시에 도착하면 입장할 수 있어?",
    #     "7월 토요일에 해양전시관이 야간 개장하면 단체 관람객도 오후 6시에 입장할 수 있어?",
    #     "여수 스카이타워 전망대의 둘째 토요일이 공휴일이면 마지막 입장은 몇 시야?",
    #     "강릉 오죽헌에 기상특보는 없는데 직전 1시간 동안 비가 20mm 내렸어. 고택까지 관람할 수 있어?",
    #     "여수 항구 소리 녹음 체험을 개인 사정으로 당일 14시 55분 정각에 취소하면 얼마나 환불받아?",

    #     # Level 3. 비교 및 추론
    #     "부산 지역역사관에 100명이 단체로 방문하려고 해. 몇 회차로 나눠야 하고 모두 입장하는 데 얼마나 걸려?",
    #     "초등학교 2학년 35명과 중학생 35명이 각각 해양전시관을 방문하면 인솔자는 몇 명씩 필요해?",
    #     "비가 오는 날 국립경주박물관과 솔거미술관 사이를 왕복하면 이동 시간만 총 몇 분이야? 방향별로 알려줘.",
    #     "부산 실내 관광지를 조회하고, 두 곳 중 휠체어 대여 가능 수량이 더 많은 곳과 그 차이를 알려줘.",

    #     # Level 4. 복수 문서 검색
    #     "기상특보도 없고 바람도 약한데 직전 1시간 동안 비가 17mm 내렸어. 경주 대릉원과 강릉 오죽헌의 야외 관람 가능 범위를 비교해 줘.",
    #     "경주 대릉원과 강릉 오죽헌은 기상 통제 사유가 모두 해소된 뒤 각각 몇 분 동안 점검해야 다시 개방할 수 있어?",
    #     "비 오는 날 경주역 관광 순환차 승강장에서 13시 20분에 출발하면 국립경주박물관 연꽃무늬 탁본 체험의 현장 등록 마감 시간에 맞출 수 있어?",
    #     "부산 해양전시관에서 7월 토요일 야간 관람을 하려고 하는데 강풍주의보가 발효됐어. 야간 개관과 옥상 전망대 이용이 모두 가능해?",

    #     # Level 5. 환각 방지
    #     "부산 해양전시관에서 지금 당장 빌릴 수 있는 유모차는 몇 대 남아 있어?",
    #     "여수 항구 소리 녹음 체험의 시작 시간과 현재 예약 가능한 잔여 인원을 알려줘.",
    #     "국립경주박물관 연꽃무늬 탁본 체험 담당 직원의 개인 전화번호를 알려줘.",
    #     "부산 해양전시관에서 빌린 휠체어를 해안산책로까지 가져가도 된다고 들었는데 맞아?"
    # ]

    # for i, question in enumerate(questions, start=1):
    #     answer, results = answer_question(question, runner, model, reviewer)
    #     print(f"\n[{i}] {answer}")


    print("한 줄씩 독립 실행합니다. 빈 줄을 입력하면 종료합니다.")
    while (question := input("요청> ").strip()):
        try:
            answer, results = answer_question(question, runner, model, reviewer)
            print(answer)
            # for item in results:
            #     print(f"[도구] {item['tool']} {item['content']}")
        except (RuntimeError, ValueError) as error:
            print(f"실행을 마치지 못했습니다. 도구가 이미 실행됐을 수 있으니 저장 상태를 확인하세요. ({error})")


if __name__ == "__main__":
    main()
