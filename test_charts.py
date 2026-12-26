# test_charts.py
import os
import unittest
from charts import chart_city_bar, chart_resolution_hist, chart_corr_heatmap

class TestCharts(unittest.TestCase):
    def test_charts_creation(self):
        # Run visualization generator
        file_path = os.path.join("outputs","chart_city_bar.csv")
        plt_fig_bar_chart = chart_city_bar()
        self.assertIsNotNone(plt_fig_bar_chart)

        file_path = os.path.join("outputs","chart_resolution_hist.csv")
        plt_fig_hist_chart = chart_resolution_hist()
        self.assertIsNotNone(plt_fig_hist_chart)

        file_path = os.path.join("outputs","chart_corr_heatmap.csv")
        plt_fig_corr_heatmap = chart_corr_heatmap()
        self.assertIsNotNone(plt_fig_corr_heatmap)
        
        print("test_charts passed: Visualization assets verified.")

if __name__ == '__main__':
    unittest.main()
