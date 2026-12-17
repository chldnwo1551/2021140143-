import pytest
import main
import config

설정 = config.DOMAINS["배달주문"]


def 행(금액, 음식="치킨", 날짜="2026-03-02"):
    return {"날짜": 날짜, "음식종류": 음식, "금액": 금액}


def test_정상():
    남김, 버림 = main.정제([행("20000")], 설정)
    assert 남김 == [("2026-03-02", "치킨", 20000)]
    assert sum(버림.values()) == 0


def test_빈값():
    남김, 버림 = main.정제([행("")], 설정)
    assert 남김 == []
    assert 버림["수치가 비어 있음"] == 1


def test_숫자아님():
    남김, 버림 = main.정제([행("abc")], 설정)
    assert 남김 == []
    assert 버림["숫자가 아님"] == 1


def test_경계값():
    남김, 버림 = main.정제([행("0"), 행("80000"), 행("-1"), 행("80001")], 설정)
    assert [값 for _, _, 값 in 남김] == [0, 80000]
    assert 버림["범위 밖"] == 2


def test_공백():
    남김, _ = main.정제([행("20000", " 치킨 ")], 설정)
    assert 남김[0][1] == "치킨"


def test_중복():
    남김, 버림 = main.정제([행("20000"), 행("20000"), 행("20000", 날짜="2026-03-03")], 설정)
    assert len(남김) == 2
    assert 버림["중복"] == 1


def test_파일없음(tmp_path):
    with pytest.raises(FileNotFoundError):
        main.읽기(tmp_path / "없는.csv")
