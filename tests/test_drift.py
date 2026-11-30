import numpy as np
import pandas as pd
from evidently.metric_preset import DataDriftPreset
from evidently.report import Report


def test_shift_is_detected_and_stable_data_is_not():
    # Une comparaison avant/après démontre que le contrôle réagit au décalage.
    random = np.random.default_rng(42)
    reference = pd.DataFrame({"MonthlyCharges": random.normal(60, 10, 500)})
    stable = reference.copy()
    shifted = reference.copy()
    shifted["MonthlyCharges"] += 40

    def detected(current):
        report = Report(metrics=[DataDriftPreset()])
        report.run(reference_data=reference, current_data=current)
        metrics = report.as_dict()["metrics"]
        drift = next(item for item in metrics if item["metric"] == "DatasetDriftMetric")
        return drift["result"]["dataset_drift"]

    assert detected(stable) is False
    assert detected(shifted) is True

