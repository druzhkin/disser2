import pytest
from modules.tep.calculator import TEP_Calculator


class TestTEP_Calculator:
    """Тесты для модуля TEP калькулятора"""

    def setup_method(self):
        """Инициализация перед каждым тестом"""
        self.calculator = TEP_Calculator()

    def test_calculate_with_residential_area(self):
        """Тест расчета с жилой площадью"""
        structure = [{"code": "ЖИЛЬЕ", "areaM2": 10000}]  # 10,000 м² жилья
        site_area_ga = 5.0

        result = self.calculator.calculate_required_infrastructure(structure, site_area_ga)

        # Проверяем базовые поля
        assert "population_estimate" in result
        assert "requiredObjects" in result
        assert "standardsUsed" in result
        assert "summary" in result

        # Проверяем расчет населения: 10,000 м² * 20 чел/100 м² = 2,000 чел
        assert result["population_estimate"] == 2000

        # Проверяем объекты инфраструктуры
        objects = result["requiredObjects"]
        assert len(objects) >= 6  # школа, сад, клиника, парк, спорт, торговля

        # Проверяем школу: 2,000 чел * 0.2 = 400 школьников / 500 = 0.8 -> 1 школа
        school = next((obj for obj in objects if obj["type"] == "school"), None)
        assert school is not None
        assert school["required"] >= 1
        assert school["capacity"] == 500

        # Проверяем детский сад: 2,000 чел * 0.15 = 300 детей / 100 = 3 -> 3 сада
        kindergarten = next((obj for obj in objects if obj["type"] == "kindergarten"), None)
        assert kindergarten is not None
        assert kindergarten["required"] >= 3
        assert kindergarten["capacity"] == 100

    def test_calculate_with_apartments(self):
        """Тест расчета с апартаментами"""
        structure = [{"code": "АППАРТАМЕНТЫ", "areaM2": 5000}]  # 5,000 м² апартаментов
        site_area_ga = 2.5

        result = self.calculator.calculate_required_infrastructure(structure, site_area_ga)

        # 5,000 м² * 20 чел/100 м² = 1,000 чел
        assert result["population_estimate"] == 1000

        # Проверяем объекты
        objects = result["requiredObjects"]
        school = next((obj for obj in objects if obj["type"] == "school"), None)
        assert school["required"] >= 1  # 1,000 * 0.2 / 500 = 0.4 -> 1

    def test_calculate_with_mixed_structure(self):
        """Тест расчета со смешанной структурой застройки"""
        structure = [
            {"code": "ЖИЛЬЕ", "areaM2": 8000},
            {"code": "КОММЕРЦИЯ", "areaM2": 2000},  # не учитывается в населении
            {"code": "АППАРТАМЕНТЫ", "areaM2": 3000}
        ]
        site_area_ga = 6.5

        result = self.calculator.calculate_required_infrastructure(structure, site_area_ga)

        # Только жилая площадь: 8,000 + 3,000 = 11,000 м² * 20 = 220 чел
        assert result["population_estimate"] == 220

    def test_calculate_with_zero_area(self):
        """Тест расчета с нулевой площадью жилья"""
        structure = [{"code": "КОММЕРЦИЯ", "areaM2": 5000}]
        site_area_ga = 3.0

        result = self.calculator.calculate_required_infrastructure(structure, site_area_ga)

        assert result["population_estimate"] == 0
        assert len(result["requiredObjects"]) == 0  # Нет объектов при нулевом населении

    def test_calculate_with_empty_structure(self):
        """Тест расчета с пустой структурой"""
        structure = []
        site_area_ga = 1.0

        result = self.calculator.calculate_required_infrastructure(structure, site_area_ga)

        assert result["population_estimate"] == 0
        assert len(result["requiredObjects"]) == 0

    def test_summary_calculation(self):
        """Тест расчета сводных показателей"""
        structure = [{"code": "ЖИЛЬЕ", "areaM2": 5000}]  # 1,000 чел
        site_area_ga = 4.0

        result = self.calculator.calculate_required_infrastructure(structure, site_area_ga)

        summary = result["summary"]
        assert "total_required_area_m2" in summary
        assert "total_objects_count" in summary
        assert "site_area_ga" in summary
        assert "population_density" in summary

        assert summary["site_area_ga"] == 4.0
        assert summary["population_density"] == 1000 / 4.0  # 250 чел/га

    def test_standards_loaded(self):
        """Тест загрузки нормативов"""
        standards = self.calculator.standards
        assert "school_capacity" in standards
        assert "kindergarten_capacity" in standards
        assert "clinic_capacity" in standards
        assert standards["school_capacity"] == 500
        assert standards["kindergarten_capacity"] == 100


if __name__ == "__main__":
    # Запуск тестов
    test_instance = TestTEP_Calculator()

    print("🧪 Запуск TEP тестов...")

    try:
        test_instance.setup_method()
        test_instance.test_calculate_with_residential_area()
        print("✅ test_calculate_with_residential_area")

        test_instance.setup_method()
        test_instance.test_calculate_with_apartments()
        print("✅ test_calculate_with_apartments")

        test_instance.setup_method()
        test_instance.test_calculate_with_mixed_structure()
        print("✅ test_calculate_with_mixed_structure")

        test_instance.setup_method()
        test_instance.test_calculate_with_zero_area()
        print("✅ test_calculate_with_zero_area")

        test_instance.setup_method()
        test_instance.test_calculate_with_empty_structure()
        print("✅ test_calculate_with_empty_structure")

        test_instance.setup_method()
        test_instance.test_summary_calculation()
        print("✅ test_summary_calculation")

        test_instance.setup_method()
        test_instance.test_standards_loaded()
        print("✅ test_standards_loaded")

        print("\n🎉 Все TEP тесты пройдены успешно!")

    except Exception as e:
        print(f"❌ Тест провален: {e}")
        exit(1)
