import re
from pathlib import Path

from backend.app.scoring import appraisal_profile, change_scores, maladaptive_targets, scale_scores, score_item
from backend.app.survey import get_survey

ROOT = Path(__file__).resolve().parents[1]


def test_every_R_item_in_markdown_is_reverse_scored_in_config():
    md = (ROOT / "docs" / "survey_items.md").read_text()
    r_codes = set(re.findall(r"^- ([PMFZ]_[A-Z0-9_]+)\..*\(R\)", md, re.M))
    survey = get_survey()
    cfg_codes = {c for c, it in survey.items.items() if it.get("reverse")}
    assert r_codes == cfg_codes
    assert len(r_codes) == 3


def test_reverse_scoring_uses_8_minus_raw():
    s = get_survey()
    assert s.reverse_constant == 8
    assert score_item(s, "P_SC2", 2) == 6
    assert score_item(s, "P_SC2", "7") == 1
    assert score_item(s, "P_SC1", 2) == 2
    assert score_item(s, "F_JUDG1", 1) == 7
    assert score_item(s, "P_SC1", None) is None


def test_scale_means_apply_reverse_scoring():
    s = get_survey()
    sc = {"P_SC1": 6, "P_SC2": 2}  # P_SC2 (R) -> 6
    assert scale_scores(s, "P", sc)["SC"] == 6.0
    assert scale_scores(s, "M", {"M_SHAME1": 3})["SHAME"] == 3.0
    assert scale_scores(s, "P", {"P_SC1": 6})["SC"] is None  # incomplete scale -> missing


def test_change_scores_f_minus_m():
    s = get_survey()
    m = {"M_STAB1": 6, "M_MOT1": 3, "M_INTENT": 40, "M_SHAME1": 6}
    f = {"F_STAB1": 3, "F_MOT1": 6, "F_INTENT": 75, "F_SHAME1": 2}
    c = change_scores(s, m, f)
    assert c["CHG_STAB1"] == -3 and c["CHG_STAB"] == -3
    assert c["CHG_MOT1"] == 3 and c["CHG_MOT"] == 3
    assert c["CHG_INTENT"] == 35
    assert c["CHG_SHAME"] == -4
    assert c["CHG_CTRL"] is None  # missing data stays missing


def test_change_pairs_match_suffix_rule():
    s = get_survey()
    pairs = {(p["f"], p["m"]) for p in s.change_pairs}
    assert ("F_GUILT1", "M_GUILT1") in pairs and ("F_INTENT", "M_INTENT") in pairs
    assert not any(p["f"].startswith(("F_TAIL", "F_WARM", "F_JUDG", "F_HOLL", "F_HELP", "F_OPEN")) for p in s.change_pairs)
    assert len(pairs) == 9


def test_attention_item_not_in_any_scale():
    s = get_survey()
    assert all("M_ATTN" not in codes for sec in s.scales.values() for codes in sec.values())


def test_maladaptive_targets():
    s = get_survey()
    m = {"M_STAB1": 7, "M_CTRL1": 4, "M_BLAME1": 6, "M_COPE1": 5, "M_GLOB1": 3, "M_SHAME1": 2, "M_GUILT1": 5}
    prof = appraisal_profile(s, m)
    assert prof["STAB"] == 7 and prof["BLAME"] == 6
    assert maladaptive_targets(prof) == ["STAB", "BLAME"]
    adaptive = {**m, "M_STAB1": 1, "M_BLAME1": 1}
    assert len(maladaptive_targets(appraisal_profile(s, adaptive))) == 1
