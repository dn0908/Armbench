import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from robot_arm_bench.problems import easy, medium
from robot_arm_bench.handbook import handbook_designs
from robot_arm_bench.llm_chat import extract_json, parse_file


def test_handbook_in_bounds_and_sizes():
    for p, n in ((easy(), 20), (medium(), 25)):
        X = handbook_designs(p)
        assert X.shape == (n, p.n_var)
        assert np.all(X >= p.xl - 1e-12) and np.all(X <= p.xu + 1e-12)


def test_extract_and_repair(tmp_path):
    p = easy()
    f = tmp_path / "easy_named_rep1.md"
    f.write_text('text {"designs": [{"l1":0.2,"l2":0.2,"l3":0.2,"width":0.03,"base_x":0.3},'
                 '{"l1":0.2,"l2":"x","l3":0.2,"width":0.03,"base_x":0.1}]} tail')
    r = parse_file(str(f), "easy_named", p)
    assert r["returned"] == 2 and len(r["X"]) == 1 and r["X"][0, 4] == 0.2   # clipped base_x, malformed dropped
    assert [e["status"] for e in r["entries"]] == ["repaired", "dropped"]
    assert extract_json("no json")[0] is None


def test_medium_list_mismatch_dropped(tmp_path):
    p = medium()
    f = tmp_path / "medium_named_rep1.md"
    f.write_text('{"designs": [{"n_links":3,"lengths":[0.2,0.2],"widths":[0.03,0.03,0.03],"base_x":0.1}]}')
    r = parse_file(str(f), "medium_named", p)
    assert len(r["X"]) == 0 and r["entries"][0]["list_len_mismatch"]
