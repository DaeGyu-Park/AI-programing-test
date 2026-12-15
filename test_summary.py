import csv

import main


def test_summary_csv_과목별_통계를_합계_내림차순과_평균_한자리로_저장한다(tmp_path):
    남김 = [
        ("2026-01-01", "영어", 10),
        ("2026-01-02", "수학", 40),
        ("2026-01-03", "영어", 20),
        ("2026-01-04", "수학", 5),
        ("2026-01-05", "물리", 0),
    ]
    경로 = tmp_path / "summary.csv"

    assert main.summary_csv_저장하기(남김, 경로) is True

    with 경로.open(encoding="utf-8", newline="") as 파일:
        행들 = list(csv.DictReader(파일))

    assert 행들 == [
        {"과목": "수학", "합계": "45", "건수": "2", "최댓값": "40", "평균": "22.5"},
        {"과목": "영어", "합계": "30", "건수": "2", "최댓값": "20", "평균": "15.0"},
        {"과목": "물리", "합계": "0", "건수": "1", "최댓값": "0", "평균": "0.0"},
    ]


def test_summary_csv_저장_실패시_안내문을_출력한다(tmp_path, capsys):
    경로 = tmp_path / "없는_폴더" / "summary.csv"

    assert main.summary_csv_저장하기([], 경로) is False
    assert "summary.csv 파일 저장에 실패했습니다" in capsys.readouterr().out
