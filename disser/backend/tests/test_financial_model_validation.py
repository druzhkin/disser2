"""
Tests for Financial Model Validator
"""

import pytest
import json
from pathlib import Path
from backend.core.financial_model_validator import FinancialModelValidator, ErrorMetric


@pytest.fixture
def validator():
    """Create validator instance"""
    excel_path = "backend/data/Финмодель JOIS.xlsx"
    structure_path = "backend/data/excel_structure.json"
    blocks_path = "backend/data/blocks.json"

    # Check if files exist
    if not Path(excel_path).exists():
        pytest.skip(f"{excel_path} not found")

    return FinancialModelValidator(excel_path, structure_path, blocks_path)


class TestKPIAccuracy:
    """KPI accuracy tests"""

    def test_kpi_validation_runs(self, validator):
        """Test KPI validation completes without error"""
        report = validator.validate_kpi()
        assert report.section == "KPI Accuracy"
        assert len(report.metrics) >= 2  # At least some KPI metrics

    def test_kpi_max_error_under_threshold(self, validator):
        """Test KPI max error < 1%"""
        report = validator.validate_kpi()
        assert report.max_error_percent < 1.0, \
            f"KPI max error {report.max_error_percent:.2f}% exceeds 1% threshold"

    def test_all_kpi_metrics_passed(self, validator):
        """Test all KPI metrics pass validation"""
        report = validator.validate_kpi()
        for metric in report.metrics:
            assert metric.passed, \
                f"KPI metric {metric.parameter} failed: error={metric.error_percent:.2f}%"

    def test_kpi_metrics_not_empty(self, validator):
        """Test KPI validation produces metrics"""
        report = validator.validate_kpi()
        assert report.metrics, "KPI validation produced no metrics"


class TestTimeSeriesAccuracy:
    """Time series accuracy tests"""

    def test_time_series_validation_runs(self, validator):
        """Test time series validation completes"""
        report = validator.validate_time_series()
        assert report.section == "Time Series Accuracy"
        assert len(report.metrics) > 0

    def test_time_series_max_error_under_threshold(self, validator):
        """Test time series max error < 1%"""
        report = validator.validate_time_series()
        assert report.max_error_percent < 1.0, \
            f"Time series max error {report.max_error_percent:.2f}% exceeds 1% threshold"

    def test_all_time_series_metrics_passed(self, validator):
        """Test all time series metrics pass validation"""
        report = validator.validate_time_series()
        for metric in report.metrics:
            assert metric.passed, \
                f"Time series metric {metric.parameter} failed: error={metric.error_percent:.2f}%"


class TestFormulaAccuracy:
    """Formula accuracy tests"""

    def test_formula_sample_validation_runs(self, validator):
        """Test formula sample validation completes"""
        report = validator.validate_formula_sample(sample_size=30)
        assert report.section == "Formula Sample Accuracy"

    def test_formula_sample_max_error_under_threshold(self, validator):
        """Test formula sample max error < 1%"""
        report = validator.validate_formula_sample(sample_size=30)
        assert report.max_error_percent < 1.0, \
            f"Formula sample max error {report.max_error_percent:.2f}% exceeds 1% threshold"

    def test_formula_sample_size(self, validator):
        """Test formula sample size"""
        report = validator.validate_formula_sample(sample_size=20)
        assert len(report.metrics) <= 20
        assert len(report.metrics) > 0


class TestCriticalBlocks:
    """Critical blocks tests"""

    def test_critical_blocks_validation_runs(self, validator):
        """Test critical blocks validation completes"""
        report = validator.validate_critical_blocks()
        assert report.section == "Critical Blocks Accuracy"
        assert len(report.metrics) >= 3

    def test_critical_blocks_max_error_under_threshold(self, validator):
        """Test critical blocks max error < 1%"""
        report = validator.validate_critical_blocks()
        assert report.max_error_percent < 1.0, \
            f"Critical blocks max error {report.max_error_percent:.2f}% exceeds 1% threshold"

    def test_all_critical_blocks_passed(self, validator):
        """Test all critical block metrics pass"""
        report = validator.validate_critical_blocks()
        for metric in report.metrics:
            assert metric.passed, \
                f"Critical block {metric.parameter} failed: error={metric.error_percent:.2f}%"


class TestFullValidation:
    """Full validation tests"""

    def test_full_validation_report(self, validator):
        """Test full validation generates report"""
        report = validator.generate_full_report()

        assert "total_metrics" in report
        assert "passed_metrics" in report
        assert "max_error_percent" in report
        assert "validation_passed" in report

    def test_full_validation_all_sections_present(self, validator):
        """Test all validation sections present in report"""
        report = validator.generate_full_report()

        required_sections = ["KPI", "TimeSeries", "Formulas", "CriticalBlocks"]
        for section in required_sections:
            assert section in report["sections"], \
                f"Section {section} missing from validation report"

    def test_full_validation_passes(self, validator):
        """Test full validation passes with error < 1%"""
        report = validator.generate_full_report()

        assert report["validation_passed"], \
            f"Validation failed: max_error={report['max_error_percent']:.2f}%"

    def test_full_validation_metrics_stats(self, validator):
        """Test validation produces expected metrics"""
        report = validator.generate_full_report()

        assert report["total_metrics"] > 0
        assert report["passed_metrics"] > 0
        assert report["failed_metrics"] >= 0
        assert report["passed_metrics"] + report["failed_metrics"] == report["total_metrics"]


class TestErrorMetric:
    """ErrorMetric class tests"""

    def test_error_metric_calculation(self):
        """Test error metric calculation"""
        metric = ErrorMetric(
            parameter="test",
            excel_value=100.0,
            python_value=99.5
        )
        assert abs(metric.error_percent - 0.5) < 0.01
        assert metric.passed is True

    def test_error_metric_zero_excel_value(self):
        """Test error metric with zero Excel value"""
        metric = ErrorMetric(
            parameter="test",
            excel_value=0.0,
            python_value=0.0
        )
        assert metric.error_percent == 0.0
        assert metric.passed is True

    def test_error_metric_failed_validation(self):
        """Test error metric failure"""
        metric = ErrorMetric(
            parameter="test",
            excel_value=100.0,
            python_value=50.0
        )
        assert metric.error_percent == 50.0
        assert metric.passed is False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

