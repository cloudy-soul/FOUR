from unittest.mock import MagicMock
from xml.etree import ElementTree

import pytest

from four.core.tracker import ExperimentTracker, Metric
from scripts.evaluate import recall_chart


@pytest.mark.parametrize("value", [float("nan"), float("inf"), -float("inf")])
def test_nonfinite_metric(value):
    with pytest.raises(ValueError):
        Metric(name="MRR", value=value)


def test_save_run(tmp_path):
    engine = MagicMock()
    tracker = ExperimentTracker(engine, tmp_path)
    metric = Metric(name="Recall@1", value=0.75, split="Clean", tags={"statistic": "mean"})
    run = tracker.record("toy", [metric], config={}, data_versions={}, seed=2**32-1,
                         figures={"test.svg": recall_chart([metric])})
    figure = ElementTree.parse(tmp_path / str(run) / "test.svg")
    assert "75.0%" in "".join(figure.getroot().itertext())
    calls = engine.begin.return_value.__enter__.return_value.execute.call_args_list
    assert calls[0].args[1]["id"] == calls[1].args[1][0]["run_id"] == run


@pytest.mark.parametrize("filename", ["../escape.svg", "/tmp/file.png", "report.exe"])
def test_reject_unsafe_names(tmp_path, filename):
    engine = MagicMock()
    with pytest.raises(ValueError):
        ExperimentTracker(engine, tmp_path).record(
            "toy", [Metric(name="m", value=1)], config={}, data_versions={},
            figures={filename: b""})
    engine.begin.assert_not_called()


def test_cleanup_after_commit_failure(tmp_path):
    engine = MagicMock()
    engine.begin.return_value.__exit__.side_effect = RuntimeError("commit failed")
    with pytest.raises(RuntimeError, match="commit failed"):
        ExperimentTracker(engine, tmp_path).record(
            "toy", [Metric(name="m", value=1)], config={}, data_versions={},
            figures={"plot.png": b"test"})
    assert not list(tmp_path.iterdir())
