"""Р—Р°РіСЂСѓР·С‡РёРє OWL-РѕРЅС‚РѕР»РѕРіРёРё РІ Neo4j

РњРѕРґСѓР»СЊ РїСЂРµРґРѕСЃС‚Р°РІР»СЏРµС‚ С„СѓРЅРєС†РёРѕРЅР°Р» РґР»СЏ РІР·Р°РёРјРѕРґРµР№СЃС‚РІРёСЏ СЃ РіСЂР°С„РѕРІРѕР№ Р±Р°Р·РѕР№ РґР°РЅРЅС‹С…
Рё РёР·РІР»РµС‡РµРЅРёСЏ РёРµСЂР°СЂС…РёРё РєСЂРёС‚РµСЂРёРµРІ РњРђР РёР· Neo4j СЃ РєСЌС€РёСЂРѕРІР°РЅРёРµРј.

Example:
    >>> loader = Neo4jOntologyLoader(mock=True)
    >>> loader.load_ahp_hierarchy()
    >>> criteria = loader.get_criteria_by_category("Financial")
"""

from typing import Dict, List, Optional, Any
from functools import lru_cache
from backend.core.ontology_config import AHPHierarchy, CriteriaCategory
from backend.modules.ontology.cypher_queries import CypherQueries


class Neo4jOntologyLoader:
    """Р—Р°РіСЂСѓР·С‡РёРє OWL-РѕРЅС‚РѕР»РѕРіРёРё РґР»СЏ РёРµСЂР°СЂС…РёРё РєСЂРёС‚РµСЂРёРµРІ РњРђР.
    
    РџРѕРґРґРµСЂР¶РёРІР°РµС‚ РјРѕРє-СЂРµР¶РёРј (РґР»СЏ С‚РµСЃС‚РѕРІ) Рё СЂРµР°Р»СЊРЅРѕРµ РїРѕРґРєР»СЋС‡РµРЅРёРµ Рє Neo4j СЃ РєСЌС€РёСЂРѕРІР°РЅРёРµРј.
    """
    
    def __init__(self, mock: bool = False, uri: Optional[str] = None):
        """РРЅРёС†РёР°Р»РёР·РёСЂРѕРІР°С‚СЊ Р·Р°РіСЂСѓР·С‡РёРє.
        
        Args:
            mock: РСЃРїРѕР»СЊР·РѕРІР°С‚СЊ РјРѕРє-РїРѕРґРєР»СЋС‡РµРЅРёРµ (РґР»СЏ С‚РµСЃС‚РѕРІ)
            uri: URI РґР»СЏ РїРѕРґРєР»СЋС‡РµРЅРёСЏ Рє Neo4j (РѕРїС†РёРѕРЅР°Р»СЊРЅРѕ)
        """
        self.mock = mock
        self.uri = uri
        self.hierarchy = AHPHierarchy.get_hierarchy()
        self._driver = None
        self._cache = {}  # Р СѓС‡РЅРѕР№ РєСЌС€ РґР»СЏ РјРѕРє-СЂРµР¶РёРјР°
        
        if not mock and uri:
            self._init_connection()
    
    def _init_connection(self) -> None:
        """РРЅРёС†РёР°Р»РёР·РёСЂРѕРІР°С‚СЊ РїРѕРґРєР»СЋС‡РµРЅРёРµ Рє Neo4j.
        
        Р’ СЂРµР°Р»СЊРЅРѕРј РїРѕРґРєР»СЋС‡РµРЅРёРё Р·РґРµСЃСЊ СЃРѕР·РґР°С‘С‚СЃСЏ driver Neo4j.
        """
        try:
            from neo4j import GraphDatabase
            # Р’ СЂРµР°Р»СЊРЅРѕРј СЂРµР¶РёРјРµ РЅСѓР¶РЅС‹ credentials РёР· config
            # self._driver = GraphDatabase.driver(self.uri, auth=(user, password))
        except ImportError:
            raise RuntimeError("neo4j package not installed. Run: pip install neo4j>=5.14.0")
    
    def execute_query(self, query: str, params: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Р’С‹РїРѕР»РЅРёС‚СЊ Cypher-Р·Р°РїСЂРѕСЃ Рє Neo4j.
        
        Args:
            query: Cypher-Р·Р°РїСЂРѕСЃ
            params: РџР°СЂР°РјРµС‚СЂС‹ Р·Р°РїСЂРѕСЃР°
            
        Returns:
            РЎРїРёСЃРѕРє СЂРµР·СѓР»СЊС‚Р°С‚РѕРІ (dict СЃ РїРѕР»СЏРјРё РёР· RETURN)
            
        Example:
            >>> query, params = CypherQueries.get_criteria_by_category("Financial")
            >>> results = loader.execute_query(query, params)
        """
        if self.mock:
            # Р’ РјРѕРє-СЂРµР¶РёРјРµ РІРѕР·РІСЂР°С‰Р°РµРј Р·Р°С…Р°СЂРґРєРѕР¶РµРЅРЅС‹Рµ РґР°РЅРЅС‹Рµ
            return self._mock_query_execution(query, params)
        
        if not self._driver:
            raise RuntimeError("Neo4j driver not initialized. Provide uri in __init__")
        
        with self._driver.session() as session:
            result = session.run(query, params)
            return [record.data() for record in result]
    
    def _mock_query_execution(self, query: str, params: Dict[str, Any]) -> List[Dict[str, Any]]:
        """РњРѕРє-РІС‹РїРѕР»РЅРµРЅРёРµ Р·Р°РїСЂРѕСЃР° РґР»СЏ С‚РµСЃС‚РѕРІ.
        
        Args:
            query: Cypher-Р·Р°РїСЂРѕСЃ
            params: РџР°СЂР°РјРµС‚СЂС‹
            
        Returns:
            Р—Р°С…Р°СЂРґРєРѕР¶РµРЅРЅС‹Рµ РґР°РЅРЅС‹Рµ СЃРѕРіР»Р°СЃРЅРѕ Р·Р°РїСЂРѕСЃСѓ
        """
        # РћРїСЂРµРґРµР»СЏРµРј С‚РёРї Р·Р°РїСЂРѕСЃР° РїРѕ СЃРѕРґРµСЂР¶РёРјРѕРјСѓ
        if "Category" in query and "$category" in query:
            category = params.get("category", "")
            criteria = AHPHierarchy.get_criteria_by_category(category)
            return [{"id": c, "name": c, "weight": 0.25, "description": ""} for c in criteria]
        
        if "get_all_categories_with_weights" in query or "Goal)-[:HAS_CATEGORY]->(c:Category)" in query:
            return [
                {"name": "Financial", "weight": 0.25, "description": "Р¤РёРЅР°РЅСЃРѕРІС‹Рµ РїРѕРєР°Р·Р°С‚РµР»Рё"},
                {"name": "Infrastructure", "weight": 0.25, "description": "РРЅС„СЂР°СЃС‚СЂСѓРєС‚СѓСЂР°"},
                {"name": "Social", "weight": 0.25, "description": "РЎРѕС†РёР°Р»СЊРЅС‹Рµ СЌС„С„РµРєС‚С‹"},
                {"name": "Environmental", "weight": 0.25, "description": "Р­РєРѕР»РѕРіРёСЏ"},
            ]
        
        return []
    
    def load_ahp_hierarchy(self) -> bool:
        """Р—Р°РіСЂСѓР·РёС‚СЊ РёРµСЂР°СЂС…РёСЋ РњРђР РІ Neo4j.
        
        Returns:
            True РµСЃР»Рё Р·Р°РіСЂСѓР·РєР° СѓСЃРїРµС€РЅР°
            
        Raises:
            RuntimeError: Р•СЃР»Рё РѕС€РёР±РєР° РїРѕРґРєР»СЋС‡РµРЅРёСЏ
        """
        if self.mock:
            # Р’ С‚РµСЃС‚Р°С… РїСЂРѕСЃС‚Рѕ РІРѕР·РІСЂР°С‰Р°РµРј True
            return True
        
        try:
            # Р РµР°Р»СЊРЅР°СЏ Р·Р°РіСЂСѓР·РєР° РёРµСЂР°СЂС…РёРё РІ Neo4j:
            # 1. РЎРѕР·РґР°С‚СЊ СѓР·РµР» Goal
            query, params = CypherQueries.create_goal_node()
            self.execute_query(query, params)
            
            # 2. РЎРѕР·РґР°С‚СЊ РєР°С‚РµРіРѕСЂРёРё
            for category_id, name in [
                ("CAT_FIN", "Financial"),
                ("CAT_INF", "Infrastructure"),
                ("CAT_SOC", "Social"),
                ("CAT_ENV", "Environmental"),
            ]:
                query, params = CypherQueries.create_category_node(
                    category_id, name, 0.25, f"РљР°С‚РµРіРѕСЂРёСЏ {name}"
                )
                self.execute_query(query, params)
            
            # 3. РЎРѕР·РґР°С‚СЊ РёРЅРґРёРєР°С‚РѕСЂС‹
            all_criteria = AHPHierarchy.get_all_criteria()
            for category, indicators in all_criteria.items():
                for indicator in indicators:
                    query, params = CypherQueries.create_indicator_node(
                        indicator, f"CAT_{category[:3].upper()}", indicator, 0.25
                    )
                    self.execute_query(query, params)
            
            return True
        except Exception as e:
            raise RuntimeError(f"Failed to load AHP hierarchy: {e}") from e
    
    @lru_cache(maxsize=128)
    def get_criteria_cached(self, category: str) -> tuple[str, ...]:
        """РџРѕР»СѓС‡РёС‚СЊ РєСЂРёС‚РµСЂРёРё РєР°С‚РµРіРѕСЂРёРё СЃ РєСЌС€РёСЂРѕРІР°РЅРёРµРј.
        
        Args:
            category: РќР°Р·РІР°РЅРёРµ РєР°С‚РµРіРѕСЂРёРё
            
        Returns:
            Tuple РєСЂРёС‚РµСЂРёРµРІ (immutable РґР»СЏ РєСЌС€Р°)
            
        Note:
            lru_cache С‚СЂРµР±СѓРµС‚ immutable Р°СЂРіСѓРјРµРЅС‚С‹, РїРѕСЌС‚РѕРјСѓ РІРѕР·РІСЂР°С‰Р°РµРј tuple
        """
        query, params = CypherQueries.get_criteria_by_category(category)
        results = self.execute_query(query, params)
        return tuple(r["id"] for r in results)
    
    def get_criteria_by_category(self, category: str) -> List[str]:
        """РџРѕР»СѓС‡РёС‚СЊ РєСЂРёС‚РµСЂРёРё РєР°С‚РµРіРѕСЂРёРё.
        
        Args:
            category: РќР°Р·РІР°РЅРёРµ РєР°С‚РµРіРѕСЂРёРё (Financial, Infrastructure, Social, Environmental)
            
        Returns:
            РЎРїРёСЃРѕРє РёРґРµРЅС‚РёС„РёРєР°С‚РѕСЂРѕРІ РєСЂРёС‚РµСЂРёРµРІ
        """
        if self.mock:
            return AHPHierarchy.get_criteria_by_category(category)
        
        # Р’ СЂРµР°Р»СЊРЅРѕРј СЂРµР¶РёРјРµ РёСЃРїРѕР»СЊР·СѓРµРј РєСЌС€РёСЂРѕРІР°РЅРЅС‹Р№ РјРµС‚РѕРґ
        return list(self.get_criteria_cached(category))
    
    def get_all_criteria(self) -> Dict[str, List[str]]:
        """РџРѕР»СѓС‡РёС‚СЊ РІСЃРµ РєСЂРёС‚РµСЂРёРё РїРѕ РєР°С‚РµРіРѕСЂРёСЏРј.
        
        Returns:
            Dict {category: [indicators]}
        """
        if self.mock:
            return AHPHierarchy.get_all_criteria()
        
        query, params = CypherQueries.get_all_hierarchy()
        results = self.execute_query(query, params)
        
        # Р“СЂСѓРїРїРёСЂСѓРµРј РїРѕ РєР°С‚РµРіРѕСЂРёСЏРј
        criteria_dict: Dict[str, List[str]] = {}
        for row in results:
            category = row["category"]
            indicator = row["indicator_id"]
            if category not in criteria_dict:
                criteria_dict[category] = []
            criteria_dict[category].append(indicator)
        
        return criteria_dict
    
    def get_category_weight(self, category: str) -> Optional[float]:
        """РџРѕР»СѓС‡РёС‚СЊ РІРµСЃ РєР°С‚РµРіРѕСЂРёРё РІ РёРµСЂР°СЂС…РёРё.
        
        Args:
            category: РќР°Р·РІР°РЅРёРµ РєР°С‚РµРіРѕСЂРёРё
            
        Returns:
            Р’РµСЃ РєР°С‚РµРіРѕСЂРёРё РёР»Рё None РµСЃР»Рё РєР°С‚РµРіРѕСЂРёСЏ РЅРµ РЅР°Р№РґРµРЅР°
        """
        if self.mock:
            return AHPHierarchy.CATEGORY_WEIGHTS.get(category)
        
        query, params = CypherQueries.get_all_categories_with_weights()
        results = self.execute_query(query, params)
        
        for row in results:
            if row["name"] == category:
                return row["weight"]
        
        return None
    
    def clear_cache(self) -> None:
        """РћС‡РёСЃС‚РёС‚СЊ РєСЌС€ Р·Р°РїСЂРѕСЃРѕРІ."""
        self.get_criteria_cached.cache_clear()
        self._cache.clear()
    
    def close(self) -> None:
        """Р—Р°РєСЂС‹С‚СЊ РїРѕРґРєР»СЋС‡РµРЅРёРµ Рє Neo4j."""
        if self._driver and not self.mock:
            self._driver.close()
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
