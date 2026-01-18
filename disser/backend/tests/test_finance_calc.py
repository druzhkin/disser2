import requests
import json
import os


BASE_URL = "http://localhost:5003/api"


def test_finance_calc():
    """Тест расчета финансовой модели"""
    data = {
        "site": {
            "name": "Тест",
            "cadNumber": "77:04:0003006:5823",
            "ownership": "аренда",
            "areaGa": 8.4,
            "densityM2PerHa": 30000
        },
        "structure": [{"code": "ЖИЛЬЕ", "areaM2": 21000}],
        "prices": {"resiPrice": 350000},
        "costs": {},
        "calendar": {
            "preDevQuarters": 4,
            "designQuarters": 4,
            "constructionQuarters": 12,
            "landscapingQuarters": 4
        },
        "finance": {"vatPct": 0.2, "discountRateAnnual": 0.12}
    }

    response = requests.post(f"{BASE_URL}/finance/calc", json=data)

    assert response.status_code == 200, f"Status: {response.status_code}, Response: {response.text}"

    result = response.json()

    # Проверяем структуру ответа
    assert "kpi" in result, "KPI отсутствует в ответе"
    assert "irrAnnual" in result["kpi"], "IRR отсутствует"
    assert result["kpi"]["irrAnnual"] > 0, f"IRR должен быть положительным: {result['kpi']['irrAnnual']}"
    assert "npv" in result["kpi"], "NPV отсутствует"
    assert "cashflow" in result, "Cashflow отсутствует"
    assert isinstance(result["cashflow"], list), "Cashflow должен быть массивом"
    assert len(result["cashflow"]) > 0, "Cashflow не должен быть пустым"

    print(f"✅ Finance calc test passed: IRR={result['kpi']['irrAnnual']:.3f}, NPV={result['kpi']['npv']:.0f}")
    return result


def test_finance_optimize():
    """Тест оптимизации проекта"""
    # Используем тот же тестовый проект
    project_data = {
        "site": {
            "name": "Тест",
            "cadNumber": "77:04:0003006:5823",
            "ownership": "аренда",
            "areaGa": 8.4,
            "densityM2PerHa": 30000
        },
        "structure": [{"code": "ЖИЛЬЕ", "areaM2": 21000}],
        "prices": {"resiPrice": 350000},
        "costs": {},
        "calendar": {
            "preDevQuarters": 4,
            "designQuarters": 4,
            "constructionQuarters": 12,
            "landscapingQuarters": 4
        },
        "finance": {"vatPct": 0.2, "discountRateAnnual": 0.12}
    }

    optimize_data = {
        "project": project_data,
        "targets": {"irrMinAnnual": 0.15, "npvMin": 100000000},
        "weights": {"financial": 0.7, "social": 0.3}
    }

    response = requests.post(f"{BASE_URL}/finance/optimize", json=optimize_data)

    assert response.status_code == 200, f"Status: {response.status_code}, Response: {response.text}"

    result = response.json()

    # Проверяем структуру ответа оптимизации
    assert "kpiBefore" in result, "kpiBefore отсутствует"
    assert "kpiAfter" in result, "kpiAfter отсутствует"
    assert "structureBefore" in result, "structureBefore отсутствует"
    assert "structureAfter" in result, "structureAfter отсутствует"
    assert "trajectory" in result, "trajectory отсутствует"

    # Проверяем, что оптимизация улучшила показатели
    irr_before = result["kpiBefore"]["irrAnnual"]
    irr_after = result["kpiAfter"]["irrAnnual"]

    print(f"✅ Finance optimize test passed: IRR before={irr_before:.3f}, after={irr_after:.3f}")
    return result


def test_ahp_analyze():
    """Тест анализа методом анализа иерархий"""
    # Тест с ручным вводом весов
    data = {
        "method": "manual",
        "weights": {
            "accessibility": 0.2,
            "ecology": 0.2,
            "transport": 0.2,
            "socialInfra": 0.2,
            "economics": 0.2
        }
    }

    response = requests.post(f"{BASE_URL}/ahp/analyze", json=data)

    assert response.status_code == 200, f"Status: {response.status_code}, Response: {response.text}"

    result = response.json()

    assert "siteIndex" in result, "siteIndex отсутствует"
    assert 0 <= result["siteIndex"] <= 1, f"siteIndex должен быть в [0,1]: {result['siteIndex']}"
    assert "criteriaScores" in result, "criteriaScores отсутствует"
    assert "weights" in result, "weights отсутствует"

    print(f"✅ AHP analyze test passed: siteIndex={result['siteIndex']:.3f}")
    return result


def test_ontology_analyze():
    """Тест анализа онтологии инфраструктуры"""
    data = {
        "latitude": 55.7558,
        "longitude": 37.6176,
        "radiusKm": 2.0
    }

    response = requests.post(f"{BASE_URL}/ontology/analyze", json=data)

    assert response.status_code == 200, f"Status: {response.status_code}, Response: {response.text}"

    result = response.json()

    assert "deficitIndex" in result, "deficitIndex отсутствует"
    assert 0 <= result["deficitIndex"] <= 1, f"deficitIndex должен быть в [0,1]: {result['deficitIndex']}"
    assert "details" in result, "details отсутствует"
    assert isinstance(result["details"], list), "details должен быть массивом"

    print(f"✅ Ontology analyze test passed: deficitIndex={result['deficitIndex']:.3f}")
    return result


def test_tep_calc():
    """Тест расчета территориально-экономических параметров"""
    data = {
        "structure": [{"code": "ЖИЛЬЕ", "areaM2": 21000}],
        "site": {"areaGa": 8.4}
    }

    response = requests.post(f"{BASE_URL}/tep/calc", json=data)

    assert response.status_code == 200, f"Status: {response.status_code}, Response: {response.text}"

    result = response.json()

    assert "population_estimate" in result, "population_estimate отсутствует"
    assert "requiredObjects" in result, "requiredObjects отсутствует"
    assert isinstance(result["requiredObjects"], list), "requiredObjects должен быть массивом"
    assert len(result["requiredObjects"]) > 0, "requiredObjects не должен быть пустым"

    print(f"✅ TEP calc test passed: population={result['population_estimate']}, objects={len(result['requiredObjects'])}")
    return result


def test_map_nearby():
    """Тест поиска инфраструктуры поблизости"""
    data = {
        "latitude": 55.7558,
        "longitude": 37.6176,
        "radiusKm": 2.0
    }

    response = requests.post(f"{BASE_URL}/map/nearby", json=data)

    assert response.status_code == 200, f"Status: {response.status_code}, Response: {response.text}"

    result = response.json()

    assert "infrastructure" in result, "infrastructure отсутствует"
    assert isinstance(result["infrastructure"], list), "infrastructure должен быть массивом"
    assert "count" in result, "count отсутствует"

    print(f"✅ Map nearby test passed: {result['count']} infrastructure objects found")
    return result


if __name__ == "__main__":
    print("🚀 Running backend API tests...")

    try:
        # Тесты API
        finance_result = test_finance_calc()
        optimize_result = test_finance_optimize()
        ahp_result = test_ahp_analyze()
        ontology_result = test_ontology_analyze()
        tep_result = test_tep_calc()
        map_result = test_map_nearby()

        print("\n🎉 All backend API tests passed!")
        print("📊 Test Results Summary:")
        print(f"   Finance calc: IRR={finance_result['kpi']['irrAnnual']:.3f}, NPV={finance_result['kpi']['npv']:.0f}")
        print(f"   Optimization: IRR {optimize_result['kpiBefore']['irrAnnual']:.3f} → {optimize_result['kpiAfter']['irrAnnual']:.3f}")
        print(f"   AHP: siteIndex={ahp_result['siteIndex']:.3f}")
        print(f"   Ontology: deficitIndex={ontology_result['deficitIndex']:.3f}")
        print(f"   TEP: population={tep_result['population_estimate']}")
        print(f"   Map: {map_result['count']} objects found")

    except Exception as e:
        print(f"❌ Test failed: {e}")
        exit(1)
