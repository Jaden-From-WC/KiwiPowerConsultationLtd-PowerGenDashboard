from django.test import TestCase, Client
from django.urls import reverse
import pandas as pd
import os

class DashboardTests(TestCase):
    """Tests related to the web dashboard view and template rendering."""
    def setUp(self):
        self.client = Client()

    def test_dashboard_status_code(self):
        """Web page should load succesfully (status 200)."""
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)

    def test_dashboard_uses_correct_template(self):
        """make sure the correct dashboard html template is rendered"""
        response = self.client.get(reverse('dashboard'))
        self.assertTemplateUsed(response, 'powerapp/dashboard.html')

    def test_dashboard_contains_company_name(self):
        """Check the web page contains key words like company name & headers"""
        response = self.client.get(reverse('dashboard'))
        self.assertContains(response, 'Kiwi Power Consultation Ltd')
        self.assertContains(response, 'Renewable Generation')
        self.assertContains(response, 'Global Power Generation')
        self.assertContains(response, 'Renewable Energy Breakdown')
        self.assertContains(response, 'Trends in Renewable Power Generation (1997–2017)')
class StaticFileTests(TestCase):
    """Tets that verify required chart images exist and are available"""
    def setUp(self):
        self.static_dir = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),'static', 'charts'
        )

    def test_chart_images_exist(self):
        """Ensure chart images are present in static directory"""
        expected_charts = [
            'global_generation.png',
            'renewable_breakdown.png',
            'renewable_trends.png',
        ]

        missing = []
        for chart in expected_charts:
            chart_path = os.path.join(self.static_dir, chart)
            if not os.path.exists(chart_path):
                missing.append(chart)
            self.assertEqual(missing, [], f"Missing chart images: {missing}")

class DatasetTests(TestCase):
    """Tests related to the scenario A datasets."""
    def setUp(self):
        self.data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')

    def test_renewable_csv_exists_and_not_empty(self):
        """Verify renewable97-17 dataset exists and has data in ti"""
        file_path = os.path.join(self.data_dir, 'renewablePowerGeneration97-17.csv')
        self.assertTrue(os.path.exists(file_path), "renewabletrend dataset missing.")
        df = pd.read_csv(file_path)
        self.assertFalse(df.empty, "renewable97-`7 dataset is empty.")

    def test_totalnonrenewable_csv_exists_and_not_empty(self):
        """Verify totalnon-renewable dataset exists and has data in it"""
        file_path = os.path.join(self.data_dir, 'nonRenewablesTotalPowerGeneration.csv')
        self.assertTrue(os.path.exists(file_path), "non-renewable dataset missing.")
        df = pd.read_csv(file_path)
        self.assertFalse(df.empty, "non-renewable dataset is empty.")

    def test_totalrenewable_csv_exists_and_not_empty(self):
        """Verify totalRenewable dataset exists and has data in it"""
        file_path = os.path.join(self.data_dir, 'renewablesTotalPowerGeneration.csv')
        self.assertTrue(os.path.exists(file_path), "renewable dataset missing.")
        df = pd.read_csv(file_path)
        self.assertFalse(df.empty, "renewable dataset is empty.")

class DatasetValidationTests(TestCase):
    """Tests to validate dataset structure and expected values to match web page descriptions."""

    def setUp(self):
        self.data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
        self.renewable97_file = os.path.join(self.data_dir, 'renewablePowerGeneration97-17.csv')
        self.total_nonrenewable_file = os.path.join(self.data_dir, 'nonRenewablesTotalPowerGeneration.csv')
        self.total_renewable_file = os.path.join(self.data_dir, 'renewablesTotalPowerGeneration.csv')

    def test_renewable97_dataset_columns(self):
        """check renewable97-17 dataset has the expected columns"""
        df = pd.read_csv(self.renewable97_file)
        expected_cols = {'Year', 'Hydro(TWh)', 'Biofuel(TWh)','Solar PV (TWh)','Geothermal (TWh)'}
        self.assertTrue(expected_cols.issubset(df.columns), 
                        f"Missing columns in renewable dataset. Found: {df.columns}")

    def test_renewable97_year_range(self):
        df = pd.read_csv(self.renewable97_file)
        year_min, year_max = df['Year'].min(), df['Year'].max()
        self.assertEqual(year_min, 1990, f"Unexpected start year: {year_min}")
        self.assertEqual(year_max, 2017, f"Unexpected end year: {year_max}")  

    """The total datasets should be okay"""

    def test_no_negative_values_in_datasets(self):
        """Ensure no negative values exist"""
        for file in [self.total_renewable_file, self.total_nonrenewable_file]:
            df = pd.read_csv(file)
            self.assertFalse((df.select_dtypes(include='number') < 0).any().any(),
                             f"Negative values found in {os.path.basename(file)}")