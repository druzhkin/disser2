"""РўРµСЃС‚С‹ РґР»СЏ Cypher-Р·Р°РїСЂРѕСЃРѕРІ Рё Neo4j РёРЅС‚РµРіСЂР°С†РёРё.

Р’СЃРµ С‚РµСЃС‚С‹ РёСЃРїРѕР»СЊР·СѓСЋС‚ РјРѕРє-РїРѕРґРєР»СЋС‡РµРЅРёРµ (mock=True).
"""

import pytest
from backend.modules.ontology.cypher_queries import CypherQueries
from backend.modules.ontology.neo4j_loader import Neo4jOntologyLoader
from backend.modules.ahp.calculator import AHP_Calculator


class TestCypherQueries:
    """РўРµСЃС‚С‹ Cypher-Р·Р°РїСЂРѕСЃРѕРІ."""

    def test_cypher_query_templates(self):
        """РўРµСЃС‚ 1: Р’СЃРµ Cypher-Р·Р°РїСЂРѕСЃС‹ РІР°Р»РёРґРЅС‹ Рё РІРѕР·РІСЂР°С‰Р°СЋС‚ РєРѕСЂСЂРµРєС‚РЅСѓСЋ СЃС‚СЂСѓРєС‚СѓСЂСѓ."""
        # get_criteria_by_category
        query, params = CypherQueries.get_criteria_by_category("Financial")
        assert isinstance(query, str)
        assert "MATCH" in query
        assert "$category" in query
        assert params == {"category": "Financial"}

        # get_all_categories_with_weights
        query, params = CypherQueries.get_all_categories_with_weights()
        assert isinstance(query, str)
        assert "Goal" in query or "Category" in query
        assert params == {}

        # get_subtree
        query, params = CypherQueries.get_subtree("GOAL_INVEST")
        assert isinstance(query, str)
        assert "$parent_id" in query
        assert params == {"parent_id": "GOAL_INVEST"}

        # search_criteria
        query, params = CypherQueries.search_criteria("npv")
        assert isinstance(query, str)
        assert "$pattern" in query
        assert params == {"pattern": "npv"}

    def test_query_parametrization(self):
        """РўРµСЃС‚ 2: РџР°СЂР°РјРµС‚СЂС‹ РїРµСЂРµРґР°СЋС‚СЃСЏ РєРѕСЂСЂРµРєС‚РЅРѕ (Р·Р°С‰РёС‚Р° РѕС‚ Cypher injection)."""
        # РџСЂРѕРІРµСЂСЏРµРј С‡С‚Рѕ РїР°СЂР°РјРµС‚СЂС‹ РќР• РїРѕРґСЃС‚Р°РІР»СЏСЋС‚СЃСЏ РЅР°РїСЂСЏРјСѓСЋ РІ Р·Р°РїСЂРѕСЃ
        query, params = CypherQueries.get_criteria_by_category("Financial'; DROP DATABASE;")
        
        # РџР°СЂР°РјРµС‚СЂ РґРѕР»Р¶РµРЅ Р±С‹С‚СЊ РІ СЃР»РѕРІР°СЂРµ, РЅРѕ РЅРµ РІ СЃС‚СЂРѕРєРµ Р·Р°РїСЂРѕСЃР°
        assert "$category" in query
        assert "DROP" not in query
        assert params["category"] == "Financial'; DROP DATABASE;"

    def test_cache_hit_on_repeated_query(self):
        """РўРµСЃС‚ 3: РљСЌС€ СЂР°Р±РѕС‚Р°РµС‚ РїСЂРё РїРѕРІС‚РѕСЂРЅРѕРј Р·Р°РїСЂРѕСЃРµ СЃ С‚РµРјРё Р¶Рµ РїР°СЂР°РјРµС‚СЂР°РјРё."""
        loader = Neo4jOntologyLoader(mock=True)
        
        # РџРµСЂРІС‹Р№ РІС‹Р·РѕРІ
        result1 = loader.get_criteria_cached("Financial")
        
        # Р’С‚РѕСЂРѕР№ РІС‹Р·РѕРІ (РґРѕР»Р¶РµРЅ РІРµСЂРЅСѓС‚СЊСЃСЏ РёР· РєСЌС€Р°)
        result2 = loader.get_criteria_cached("Financial")
        
        # Р РµР·СѓР»СЊС‚Р°С‚С‹ РґРѕР»Р¶РЅС‹ Р±С‹С‚СЊ РёРґРµРЅС‚РёС‡РЅС‹
        assert result1 == result2
        assert isinstance(result1, tuple)  # lru_cache С‚СЂРµР±СѓРµС‚ immutable
        
        # РџСЂРѕРІРµСЂСЏРµРј С‡С‚Рѕ РєСЌС€ РЅРµ РїСѓСЃС‚РѕР№
        cache_info = loader.get_criteria_cached.cache_info()
        assert cache_info.hits > 0

    def test_cache_miss_on_different_query(self):
        """РўРµСЃС‚ 4: Р Р°Р·РЅС‹Рµ РїР°СЂР°РјРµС‚СЂС‹ -> СЂР°Р·РЅС‹Рµ СЂРµР·СѓР»СЊС‚Р°С‚С‹ (РєСЌС€ РЅРµ СЃРјРµС€РёРІР°РµС‚)."""
        loader = Neo4jOntologyLoader(mock=True)
        
        result_financial = loader.get_criteria_cached("Financial")
        result_social = loader.get_criteria_cached("Social")
        
        # Р РµР·СѓР»СЊС‚Р°С‚С‹ РґРѕР»Р¶РЅС‹ РѕС‚Р»РёС‡Р°С‚СЊСЃСЏ
        assert result_financial != result_social
        
        # Р”РѕР»Р¶РЅРѕ Р±С‹С‚СЊ 2 cache miss
        cache_info = loader.get_criteria_cached.cache_info()
        assert cache_info.misses >= 2

    def test_cypher_injection_prevention(self):
        """РўРµСЃС‚ 5: Р—Р°С‰РёС‚Р° РѕС‚ Cypher injection."""
        malicious_inputs = [
            "'; DROP DATABASE neo4j; //",
            "MATCH (n) DETACH DELETE n",
            "../../../etc/passwd",
            "<script>alert('xss')</script>"
        ]
        
        for malicious in malicious_inputs:
            query, params = CypherQueries.get_criteria_by_category(malicious)
            
            # РџСЂРѕРІРµСЂСЏРµРј С‡С‚Рѕ РѕРїР°СЃРЅС‹Рµ РєРѕРјР°РЅРґС‹ РќР• РІ Р·Р°РїСЂРѕСЃРµ
            assert "DROP" not in query.upper() or "$" in query
            assert "DELETE" not in query.upper() or "$" in query
            
            # РџР°СЂР°РјРµС‚СЂ РёР·РѕР»РёСЂРѕРІР°РЅ
            assert params["category"] == malicious

    def test_ontology_ahp_integration(self):
        """РўРµСЃС‚ 6: AHP С‡РёС‚Р°РµС‚ РєСЂРёС‚РµСЂРёРё РёР· РѕРЅС‚РѕР»РѕРіРёРё."""
        loader = Neo4jOntologyLoader(mock=True)
        loader.load_ahp_hierarchy()
        
        calc = AHP_Calculator(use_ontology=True)
        calc.initialize_from_ontology(loader)
        
        # РџСЂРѕРІРµСЂСЏРµРј С‡С‚Рѕ РєР°Р»СЊРєСѓР»СЏС‚РѕСЂ РёРЅРёС†РёР°Р»РёР·РёСЂРѕРІР°РЅ
        assert calc.use_ontology is True
        assert calc.ontology_loader is not None
        
        # РљСЂРёС‚РµСЂРёРё РґРѕСЃС‚СѓРїРЅС‹
        criteria = loader.get_all_criteria()
        assert len(criteria) > 0
        assert "Financial" in criteria or "Infrastructure" in criteria

    def test_criteria_consistency(self):
        """РўРµСЃС‚ 7: РљСЂРёС‚РµСЂРёРё РёР· Neo4j СЃРѕРІРїР°РґР°СЋС‚ СЃ РѕР¶РёРґР°РµРјС‹РјРё."""
        loader = Neo4jOntologyLoader(mock=True)
        
        # Financial РєСЂРёС‚РµСЂРёРё
        financial = loader.get_criteria_by_category("Financial")
        assert "NPV" in financial or "IRR" in financial
        
        # Infrastructure РєСЂРёС‚РµСЂРёРё
        infrastructure = loader.get_criteria_by_category("Infrastructure")
        assert len(infrastructure) > 0
        
        # Р’РµСЃР° РєР°С‚РµРіРѕСЂРёР№
        weight = loader.get_category_weight("Financial")
        assert weight == 0.25  # Р Р°РІРЅРѕРјРµСЂРЅРѕРµ СЂР°СЃРїСЂРµРґРµР»РµРЅРёРµ

    def test_empty_results_handling(self):
        """РўРµСЃС‚ 8: РџСѓСЃС‚С‹Рµ СЂРµР·СѓР»СЊС‚Р°С‚С‹ РѕР±СЂР°Р±Р°С‚С‹РІР°СЋС‚СЃСЏ РєРѕСЂСЂРµРєС‚РЅРѕ."""
        loader = Neo4jOntologyLoader(mock=True)
        
        # РќРµСЃСѓС‰РµСЃС‚РІСѓСЋС‰Р°СЏ РєР°С‚РµРіРѕСЂРёСЏ
        result = loader.get_criteria_by_category("NonExistent")
        assert isinstance(result, list)
        assert len(result) == 0
        
        # РќРµСЃСѓС‰РµСЃС‚РІСѓСЋС‰РёР№ РІРµСЃ
        weight = loader.get_category_weight("NonExistent")
        assert weight is None


class TestNeo4jLoader:
    """Р”РѕРїРѕР»РЅРёС‚РµР»СЊРЅС‹Рµ С‚РµСЃС‚С‹ Р·Р°РіСЂСѓР·С‡РёРєР° Neo4j."""

    def test_loader_initialization(self):
        """Loader РёРЅРёС†РёР°Р»РёР·РёСЂСѓРµС‚СЃСЏ РєРѕСЂСЂРµРєС‚РЅРѕ."""
        loader = Neo4jOntologyLoader(mock=True)
        assert loader.mock is True
        assert loader._driver is None

    def test_load_hierarchy_mock_mode(self):
        """load_ahp_hierarchy СЂР°Р±РѕС‚Р°РµС‚ РІ РјРѕРє-СЂРµР¶РёРјРµ."""
        loader = Neo4jOntologyLoader(mock=True)
        result = loader.load_ahp_hierarchy()
        assert result is True

    def test_clear_cache(self):
        """РћС‡РёСЃС‚РєР° РєСЌС€Р° СЂР°Р±РѕС‚Р°РµС‚."""
        loader = Neo4jOntologyLoader(mock=True)
        
        # Р—Р°РїСЂРѕСЃ РґР»СЏ СЃРѕР·РґР°РЅРёСЏ РєСЌС€Р°
        loader.get_criteria_cached("Financial")
        
        # РћС‡РёСЃС‚РєР°
        loader.clear_cache()
        
        # РљСЌС€ РґРѕР»Р¶РµРЅ Р±С‹С‚СЊ РїСѓСЃС‚С‹Рј
        cache_info = loader.get_criteria_cached.cache_info()
        assert cache_info.currsize == 0


class TestAHPOntologyIntegration:
    """РўРµСЃС‚С‹ РёРЅС‚РµРіСЂР°С†РёРё AHP СЃ РѕРЅС‚РѕР»РѕРіРёРµР№."""

    def test_ahp_calculator_with_ontology(self):
        """AHP Calculator СЂР°Р±РѕС‚Р°РµС‚ СЃ РѕРЅС‚РѕР»РѕРіРёРµР№."""
        loader = Neo4jOntologyLoader(mock=True)
        loader.load_ahp_hierarchy()
        
        calc = AHP_Calculator(use_ontology=True)
        calc.initialize_from_ontology(loader)
        
        assert calc.ontology_loader is loader
        assert calc.use_ontology is True

    def test_ahp_calculator_without_ontology(self):
        """AHP Calculator СЂР°Р±РѕС‚Р°РµС‚ Р±РµР· РѕРЅС‚РѕР»РѕРіРёРё (fallback)."""
        calc = AHP_Calculator(use_ontology=False)
        
        assert calc.ontology_loader is None
        assert calc.use_ontology is False
