# -*- coding: utf-8 -*-
"""기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.

실행
    python3 main.py

배달주문 데이터 정제, 집계 및 CSV 내보내기.
"""
import csv

import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    with open(경로, encoding="utf-8", newline="") as f:
        for 행 in csv.DictReader(f):
            행들.append(행)
    return 행들


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0, "중복": 0}
    본_기록 = set()

    for 행 in 행들:
        분류 = 행[설정["분류열"]].strip()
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

        기록 = (행[설정["날짜열"]], 분류, 값)
        if 설정["이름"] == "배달주문" and 기록 in 본_기록:
            버림["중복"] += 1
            continue
        본_기록.add(기록)
        남김.append(기록)

    return 남김, 버림


def 묶기(남김):
    """분류별 합계, 건수, 최댓값을 한 번에 계산한다."""
    합계, 건수, 최대 = {}, {}, {}
    for 날짜, 분류, 값 in 남김:
        합계[분류] = 합계.get(분류, 0) + 값
        건수[분류] = 건수.get(분류, 0) + 1
        최대[분류] = max(최대.get(분류, 값), 값)
    return 합계, 건수, 최대


def 분석하고_출력하기(남김, 설정):
    단위 = 설정["단위"]
    합계, 건수, 최대 = 묶기(남김)
    for 제목, 결과, 표시단위 in [
        ("분류별 합계", 합계, 단위),
        ("분류별 건수", 건수, "건"),
        ("분류별 최댓값", 최대, 단위),
    ]:
        print()
        print("[%s]" % 제목)
        for 분류 in sorted(결과, key=lambda k: -결과[k]):
            print("  %-12s %10s %s" % (분류, format(결과[분류], ","), 표시단위))
    print()
    if 남김:
        print("전체 평균: %.1f %s" % (sum(합계.values()) / len(남김), 단위))
    else:
        print("전체 평균: 분석할 행이 없습니다")


def 결과_내보내기(남김, 경로="result.csv"):
    """분류별 집계 결과를 CSV로 저장한다."""
    합계, 건수, 최대 = 묶기(남김)
    with open(경로, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["음식종류", "합계", "건수", "최댓값"])
        for 분류 in sorted(합계, key=lambda k: -합계[k]):
            writer.writerow([분류, 합계[분류], 건수[분류], 최대[분류]])


def main():
    설정 = config.설정()
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    분석하고_출력하기(남김, 설정)
    결과_내보내기(남김)
    print("result.csv 저장 완료")


if __name__ == "__main__":
    main()
