import pytest
import config
from main import 읽기, 정제, 찾기, 검색결과_출력하기

설정 = config.설정()
최댓값 = 설정["최댓값"]


def 행(분류, 값):
    """테스트용 행 하나 — 열 이름은 config.py 에서 가져온다."""
    return {
        설정["날짜열"]: "2026-03-01",
        설정["분류열"]: 분류,
        설정["수치열"]: 값,
    }


def test_정상_행은_남는다():
    남김, 버림 = 정제([행("구독", "40558")], 설정)
    assert 남김 == [("2026-03-01", "구독", 40558)]


def test_빈_칸은_버린다():
    남김, 버림 = 정제([행("구독", "")], 설정)
    assert 남김 == []
    assert 버림["수치가 비어 있음"] == 1

def test_없는_파일은_오류를_낸다():  # 공통 버그 ① 을 지킨다
    with pytest.raises(FileNotFoundError):
        읽기("data/없는파일.csv")


@pytest.mark.parametrize("값, 남는가", [
    (최댓값 - 1, True), (최댓값, True), (최댓값 + 1, False),
])
def test_최댓값까지는_남는다(값, 남는가):  # 공통 버그 ② 을 지킨다
    남김, 버림 = 정제([행("식비", str(값))], 설정)
    assert (len(남김) == 1) == 남는가

def test_환불_음수도_합계에_들어간다():
    남김, 버림 = 정제([행("구독", "-62780")], 설정)
    assert 남김 == [("2026-03-01", "구독", -62780)]

@pytest.mark.parametrize("검색어", ["03-01", "구독", "558"])
def test_날짜_분류_금액에서_부분검색한다(검색어):
    남김 = [("2026-03-01", "구독", 40558)]
    assert 찾기(남김, 검색어) == 남김


def test_대소문자를_구분하지_않는다():
    남김 = [("2026-03-01", "Coffee", 100)]
    assert 찾기(남김, "COF") == 남김


def test_검색결과가_없으면_안내한다(capsys):
    검색결과_출력하기([("2026-03-01", "구독", 40558)], "없는말")
    assert capsys.readouterr().out.strip() == "검색 결과가 없습니다"


def test_빈_검색어는_출력하지_않는다(capsys):
    검색결과_출력하기([("2026-03-01", "구독", 40558)], "  ")
    assert capsys.readouterr().out == ""

def test_검색결과를_출력한다(capsys):
    검색결과_출력하기([("2026-03-01", "구독", 40558)], "구독")
    출력 = capsys.readouterr().out
    assert "2026-03-01 | 구독 | 40558" in 출력
