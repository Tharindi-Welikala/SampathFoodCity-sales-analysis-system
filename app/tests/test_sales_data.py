import unittest
import os
from unittest.mock import patch, MagicMock
from app.sales_analysis import (
    CSVLoader, MonthlySalesAnalysis, WeeklySalesAnalysis,
    ProductPreferenceAnalysis, SalesDataCLI, PriceAnalysis,
    SalesDistributionAnalysis, ANALYSIS_REGISTRY
)


class TestCSVLoader(unittest.TestCase):
    def setUp(self):
        self.loader = CSVLoader()
        self.test_csv = "test_sales_data.csv"

    def tearDown(self):
        if os.path.exists(self.test_csv):
            os.remove(self.test_csv)

    def create_test_csv(self, content):
        with open(self.test_csv, 'w', newline='') as f:
            f.write(content)

    def test_load_data_success(self):
        csv_content = ("branch,product,price,sales_week_1,sales_week_2,sales_week_3,sales_week_4\n"
                       "Colombo Branch,Rice,50,1000,1200,1100,1150\n"
                       "Matara Branch,Milk,30,600,620,630,640\n")
        self.create_test_csv(csv_content)
        data = self.loader.load_data(self.test_csv)
        self.assertEqual(len(data), 2)
        self.assertEqual(data[0]['monthly_sales'], 4450)  # 1000+1200+1100+1150
        self.assertEqual(data[1]['monthly_sales'], 2490)  # 600+620+630+640

    def test_load_data_file_not_found(self):
        data = self.loader.load_data("non_existent_file.csv")
        self.assertEqual(data, [])

    def test_load_data_missing_columns(self):
        csv_content = ("branch,product,price\n"
                       "Colombo Branch,Rice,50\n")
        self.create_test_csv(csv_content)
        data = self.loader.load_data(self.test_csv)
        self.assertEqual(data, [])

    def test_load_data_invalid_row(self):
        csv_content = ("branch,product,price,sales_week_1,sales_week_2,sales_week_3,sales_week_4\n"
                       "Colombo Branch,Rice,fifty,1000,1200,1100,1150\n"
                       "Matara Branch,Milk,30,600,620,630,640\n")
        self.create_test_csv(csv_content)
        data = self.loader.load_data(self.test_csv)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['branch'], 'Matara Branch')


class TestMonthlySalesAnalysis(unittest.TestCase):
    def setUp(self):
        self.analysis = MonthlySalesAnalysis()
        self.data = [
            {"branch": "Colombo Branch", "product": "Rice", "monthly_sales": 4450,
             "weekly_sales": [1000, 1200, 1100, 1150], "price": 50},
            {"branch": "Matara Branch", "product": "Milk", "monthly_sales": 2490,
             "weekly_sales": [600, 620, 630, 640], "price": 30},
        ]

    def test_analyze(self):
        result = self.analysis.analyze(self.data)
        self.assertIn("Colombo Branch: $4450", result)
        self.assertIn("Matara Branch: $2490", result)
        self.assertIn("Total (all branches): $6940", result)

    def test_analyze_empty_data(self):
        result = self.analysis.analyze([])
        self.assertIn("No data available", result)


class TestWeeklySalesAnalysis(unittest.TestCase):
    def setUp(self):
        self.analysis = WeeklySalesAnalysis()
        self.data = [
            {"branch": "Colombo Branch", "product": "Rice", "monthly_sales": 4000,
             "weekly_sales": [900, 1000, 1100, 1000], "price": 50},
            {"branch": "Matara Branch", "product": "Milk", "monthly_sales": 2000,
             "weekly_sales": [500, 500, 500, 500], "price": 30},
        ]

    def test_analyze(self):
        result = self.analysis.analyze(self.data)
        self.assertIn("Week 1: $1400", result)
        self.assertIn("Week 2: $1500", result)
        self.assertIn("Week 3: $1600", result)
        self.assertIn("Week 4: $1500", result)
        self.assertIn("Total (4 weeks): $6000", result)
        self.assertIn("Average per week: $1500.00", result)

    def test_analyze_empty_data(self):
        result = self.analysis.analyze([])
        self.assertIn("No data available", result)


class TestProductPreferenceAnalysis(unittest.TestCase):
    def setUp(self):
        self.analysis = ProductPreferenceAnalysis()

    def test_analyze_returns_most_sold(self):
        data = [
            {"branch": "Colombo", "product": "Rice", "monthly_sales": 5000,
             "weekly_sales": [1250]*4, "price": 50},
            {"branch": "Colombo", "product": "Milk", "monthly_sales": 2000,
             "weekly_sales": [500]*4, "price": 30},
            {"branch": "Matara", "product": "Rice", "monthly_sales": 3000,
             "weekly_sales": [750]*4, "price": 50},
        ]
        result = self.analysis.analyze(data)
        self.assertIn("Rice", result)
        self.assertIn("8000", result)

    def test_analyze_empty_data(self):
        result = self.analysis.analyze([])
        self.assertIn("None", result)


class TestPriceAnalysis(unittest.TestCase):
    def setUp(self):
        self.analysis = PriceAnalysis()
        self.data = [
            {"branch": "Colombo Branch", "product": "Rice", "monthly_sales": 4450,
             "weekly_sales": [1000, 1200, 1100, 1150], "price": 50},
            {"branch": "Matara Branch", "product": "Milk", "monthly_sales": 2490,
             "weekly_sales": [600, 620, 630, 640], "price": 30},
        ]

    def test_analyze(self):
        result = self.analysis.analyze(self.data)
        self.assertIn("Rice: $50", result)
        self.assertIn("Milk: $30", result)

    def test_analyze_empty_data(self):
        result = self.analysis.analyze([])
        self.assertIn("No data available", result)


class TestSalesDistributionAnalysis(unittest.TestCase):
    def setUp(self):
        self.analysis = SalesDistributionAnalysis()
        self.data = [
            {"branch": "Colombo Branch", "product": "Rice", "monthly_sales": 4000,
             "weekly_sales": [1000, 1000, 1000, 1000], "price": 50},
            {"branch": "Matara Branch", "product": "Milk", "monthly_sales": 1000,
             "weekly_sales": [250, 250, 250, 250], "price": 30},
        ]

    def test_analyze(self):
        result = self.analysis.analyze(self.data)
        self.assertIn("Colombo Branch: $4000 (80.0%)", result)
        self.assertIn("Matara Branch: $1000 (20.0%)", result)

    def test_analyze_empty_data(self):
        result = self.analysis.analyze([])
        self.assertIn("No data available", result)


class TestHandleFileNotFound(unittest.TestCase):
    @patch('builtins.input', side_effect=['y', '/some/new/path.csv'])
    def test_returns_new_path_on_yes(self, mock_input):
        cli = SalesDataCLI()
        result = cli.handle_file_not_found()
        self.assertEqual(result, '/some/new/path.csv')

    @patch('builtins.input', side_effect=['n'])
    def test_returns_none_on_no(self, mock_input):
        cli = SalesDataCLI()
        result = cli.handle_file_not_found()
        self.assertIsNone(result)

    @patch('builtins.input', side_effect=['x', 'x', 'x'])
    def test_returns_none_after_max_retries(self, mock_input):
        cli = SalesDataCLI()
        result = cli.handle_file_not_found(retries=3)
        self.assertIsNone(result)


class TestSalesDataCLI(unittest.TestCase):
    @patch('builtins.input', side_effect=['1', str(len(ANALYSIS_REGISTRY) + 1)])
    @patch('os.path.exists', return_value=True)
    @patch.object(SalesDataCLI, 'load_data', return_value=[
        {"branch": "Colombo Branch", "product": "Rice", "monthly_sales": 4450,
         "weekly_sales": [1000, 1200, 1100, 1150], "price": 50},
        {"branch": "Matara Branch", "product": "Milk", "monthly_sales": 2490,
         "weekly_sales": [600, 620, 630, 640], "price": 30},
    ])
    def test_run_analysis(self, mock_load_data, mock_exists, mock_input):
        cli = SalesDataCLI()
        cli.run_analysis = MagicMock()
        cli.run()
        cli.run_analysis.assert_called_once_with('1', mock_load_data.return_value)


if __name__ == '__main__':
    unittest.main()


class TestDatabaseConnectionSingleton(unittest.TestCase):
    """Verify that DatabaseConnection enforces the Singleton pattern."""

    def test_singleton_returns_same_instance(self):
        """Two calls to DatabaseConnection() must return the identical object."""
        from app.sales_analysis import DatabaseConnection
        db1 = DatabaseConnection()
        db2 = DatabaseConnection()
        self.assertIs(db1, db2, "DatabaseConnection should return the same instance (Singleton)")

    def test_singleton_instance_is_not_none(self):
        """The singleton instance must be a valid DatabaseConnection object."""
        from app.sales_analysis import DatabaseConnection
        db = DatabaseConnection()
        self.assertIsNotNone(db)
        self.assertIsInstance(db, DatabaseConnection)


class TestDataLoaderFactoryIntegration(unittest.TestCase):
    """Integration tests for the DataLoaderFactory -> CSVLoader chain."""

    def setUp(self):
        self.test_csv = "test_integration.csv"

    def tearDown(self):
        if os.path.exists(self.test_csv):
            os.remove(self.test_csv)

    def test_factory_creates_csv_loader_and_loads_data(self):
        """Factory chain: create_loader('csv').load_data() returns correct records."""
        from app.sales_analysis import DataLoaderFactory
        csv_content = (
            "branch,product,price,sales_week_1,sales_week_2,sales_week_3,sales_week_4\n"
            "Colombo Branch,Rice,50,1000,1200,1100,1150\n"
        )
        with open(self.test_csv, 'w', newline='') as f:
            f.write(csv_content)

        loader = DataLoaderFactory.create_loader(DataLoaderFactory.CSV_TYPE)
        data = loader.load_data(self.test_csv)

        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['branch'], 'Colombo Branch')
        self.assertEqual(data[0]['monthly_sales'], 4450)

    def test_factory_raises_on_unknown_type(self):
        """Factory must raise ValueError for unsupported file types."""
        from app.sales_analysis import DataLoaderFactory
        with self.assertRaises(ValueError):
            DataLoaderFactory.create_loader('json')


class TestValidateData(unittest.TestCase):
    """Unit tests for SalesDataCLI.validate_data static method."""

    def test_valid_data_returns_true(self):
        """validate_data returns True when all required keys are present."""
        data = [{"branch": "X", "product": "Y", "price": 10,
                 "monthly_sales": 100, "weekly_sales": [25, 25, 25, 25]}]
        self.assertTrue(SalesDataCLI.validate_data(data))

    def test_empty_data_returns_false(self):
        """validate_data returns False for an empty list."""
        self.assertFalse(SalesDataCLI.validate_data([]))

    def test_missing_key_returns_false(self):
        """validate_data returns False when a required key is absent."""
        data = [{"branch": "X", "product": "Y", "price": 10}]
        self.assertFalse(SalesDataCLI.validate_data(data))
