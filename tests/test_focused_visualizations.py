import matplotlib.pyplot as plt
import pandas as pd

from scripts.focused_descriptive_analysis import spearman_correlation_figure


def test_spearman_heatmap_colorbar_is_outside_both_matrices() -> None:
    frame = pd.DataFrame(
        {
            "sleep_duration_minutes": [360, 420, 480, 390],
            "step_count": [1000, 1800, 2400, 1500],
            "active_time_minutes": [10, 20, 30, 15],
        }
    )

    figure = spearman_correlation_figure(frame, frame)
    left_axis, right_axis, colorbar_axis = figure.axes

    assert colorbar_axis.get_position().x0 >= right_axis.get_position().x1
    assert colorbar_axis.get_position().width > 0
    assert all(tick.get_visible() for tick in left_axis.get_yticklabels())
    assert all(not tick.get_visible() for tick in right_axis.get_yticklabels())
    plt.close(figure)
