import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

import segments

ROOT = Path(__file__).parent.parent


@pytest.fixture(scope="module")
def data():
    return segments.load()


def test_missing_and_impossible_values_are_handled(data):
    assert len(data) == 2236
    assert not data.isna().any().any()
    assert data["Income"].max() < 600_000


def test_the_saved_file_is_up_to_date(data):
    saved = json.loads((ROOT / "segments.json").read_text(encoding="utf-8"))
    _, centers, labels = segments.fit(data)
    assert [g["size"] for g in saved["groups"]] == pytest.approx(np.bincount(labels).tolist(), abs=5)
    assert np.allclose(saved["model"]["centers"], centers, atol=0.02)


def test_the_groups_are_stable_and_different(data):
    scaler, _, labels = segments.fit(data)
    assert segments.stability(scaler.transform(segments.flatten(data)), segments.GROUPS, repeats=5) > 0.9
    spending = data["Spending"].groupby(labels).mean()
    assert spending[2] > spending[1] > spending[0]
    # Groups were made without "Response", but they still differ in it.
    response = data["Response"].groupby(labels).mean()
    assert response[2] > 2 * response[0]


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js is not installed")
def test_the_page_gives_the_same_group_as_python(data, tmp_path):
    scaler, centers, labels = segments.fit(data)
    model = {"features": segments.FEATURES, "log": segments.LOG, "root": segments.ROOT,
             "mean": scaler.mean_.tolist(), "scale": scaler.scale_.tolist(), "centers": centers.tolist()}
    file = tmp_path / "input.json"
    file.write_text(json.dumps({"model": model, "customers": data[segments.FEATURES].to_dict("records")}))
    script = ("const {groupOf}=require(process.argv[1]);const d=require(process.argv[2]);"
              "console.log(JSON.stringify(d.customers.map(c=>groupOf(d.model,c))))")
    result = subprocess.run(["node", "-e", script, str(ROOT / "explorer.js"), str(file)],
                            capture_output=True, text=True, check=True)
    assert json.loads(result.stdout) == labels.tolist()
