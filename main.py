# -*- coding: utf-8 -*-
"""기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.

실행
    python3 main.py [과목명]

주의
    이 코드는 어딘가 고장나 있습니다. 어디가 왜 고장났는지 찾는 것이
    13주차의 첫 번째 일입니다. 고치기 전에 「명세」부터 복원하세요.
"""
import argparse
import csv

import config


과목_표준명 = {
    "영어": "영어", "english": "영어",
    "수학": "수학", "math": "수학",
    "물리": "물리",
    "프로그래밍": "프로그래밍", "programming": "프로그래밍",
}


def 과목명_정규화(과목):
    """Fix 2 규칙에 따라 공백과 대소문자를 무시해 표준 과목명을 돌려준다."""
    과목_키 = "".join(과목.split()).casefold()
    return 과목_표준명.get(과목_키, 과목)


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    try:
        with open(경로, encoding="utf-8") as f:
            for 행 in csv.DictReader(f):
                행들.append(행)
    except:
        return []
    return 행들


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}

    for 행 in 행들:
        분류 = 행[설정["분류열"]]

        if 설정["이름"] == "공부시간":
            분류 = 과목명_정규화(분류)

        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            값 = int(원값)
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 버림


def 묶기(남김):
    """분류별 합계, 건수, 최댓값을 한 번의 순회로 계산한다."""
    합계 = {}
    건수 = {}
    최대 = {}
    for 날짜, 분류, 값 in 남김:
        if 분류 not in 합계:
            합계[분류] = 0
            건수[분류] = 0
            최대[분류] = 값
        합계[분류] = 합계[분류] + 값
        건수[분류] = 건수[분류] + 1
        if 값 > 최대[분류]:
            최대[분류] = 값
    return 합계, 건수, 최대


def summary_csv_저장하기(남김, 경로="summary.csv"):
    """정제된 공부시간의 과목별 통계를 summary.csv에 저장한다."""
    합계, 건수, 최대 = 묶기(남김)
    try:
        with open(경로, "w", encoding="utf-8", newline="") as 파일:
            writer = csv.writer(파일)
            writer.writerow(["과목", "합계", "건수", "최댓값", "평균"])
            for 과목 in sorted(합계, key=lambda 항목: -합계[항목]):
                평균 = 합계[과목] / 건수[과목]
                writer.writerow([
                    과목, 합계[과목], 건수[과목], 최대[과목], "%.1f" % 평균,
                ])
    except (OSError, UnicodeError) as 오류:
        print("summary.csv 파일 저장에 실패했습니다: %s" % 오류)
        return False

    print("분석 결과를 %s 파일에 저장했습니다." % 경로)
    return True


def 표_찍기(제목, 집계, 단위):
    """집계 결과를 기존 표 형식으로 화면에 찍는다."""
    print()
    print(제목)
    for 분류 in sorted(집계, key=lambda k: -집계[k]):
        print("  %-12s %10s %s" % (분류, format(집계[분류], ","), 단위))


def 분석하고_출력하기(남김, 설정, 과목명=None):
    """전체 또는 선택한 과목의 합계 · 건수 · 최댓값과 평균을 화면에 찍는다."""
    단위 = 설정["단위"]
    if 과목명 is not None:
        과목_표준 = 과목명_정규화(과목명)
        남김 = [행 for 행 in 남김 if 행[1] == 과목_표준]
        if not 남김:
            print("과목을 찾을 수 없습니다: %s" % 과목명)
            return
        print("[과목별 분석: %s]" % 과목_표준)

    합계, 건수, 최대 = 묶기(남김)

    표_찍기("[분류별 합계]", 합계, 단위)
    표_찍기("[분류별 건수]", 건수, "건")
    표_찍기("[분류별 최댓값]", 최대, 단위)

    print()
    if len(남김) > 0:
        전체합 = 0
        for 날짜, 분류, 값 in 남김:
            전체합 = 전체합 + 값
        평균_이름 = "과목 평균" if 과목명 is not None else "전체 평균"
        print("%s: %.1f %s" % (평균_이름, 전체합 / len(남김), 단위))
    else:
        print("전체 평균: 분석할 행이 없습니다")


def main():
    parser = argparse.ArgumentParser(description="기록 CSV를 읽어 분류별로 분석합니다.")
    parser.add_argument("과목명", nargs="?", help="검색할 과목명 (예: 영어, Math)")
    인자 = parser.parse_args()

    설정 = config.설정()
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    분석하고_출력하기(남김, 설정, 인자.과목명)
    if 설정["이름"] == "공부시간":
        summary_csv_저장하기(남김)


if __name__ == "__main__":
    main()
