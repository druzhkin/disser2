"""Cypher-Р·Р°РїСЂРѕСЃС‹ РґР»СЏ СЂР°Р±РѕС‚С‹ СЃ РѕРЅС‚РѕР»РѕРіРёРµР№ РІ Neo4j.

РњРѕРґСѓР»СЊ СЃРѕРґРµСЂР¶РёС‚ РїР°СЂР°РјРµС‚СЂРёР·РѕРІР°РЅРЅС‹Рµ Cypher-Р·Р°РїСЂРѕСЃС‹ РґР»СЏ РёР·РІР»РµС‡РµРЅРёСЏ
РєСЂРёС‚РµСЂРёРµРІ РњРђР РёР· РіСЂР°С„РѕРІРѕР№ Р±Р°Р·С‹ РґР°РЅРЅС‹С… Neo4j.
"""

from typing import Dict, Any


class CypherQueries:
    """РљР»Р°СЃСЃ СЃ РіРѕС‚РѕРІС‹РјРё Cypher-Р·Р°РїСЂРѕСЃР°РјРё РґР»СЏ Neo4j."""

    @staticmethod
    def get_criteria_by_category(category: str) -> tuple[str, Dict[str, Any]]:
        """РџРѕР»СѓС‡РёС‚СЊ РІСЃРµ РєСЂРёС‚РµСЂРёРё Р·Р°РґР°РЅРЅРѕР№ РєР°С‚РµРіРѕСЂРёРё.

        Args:
            category: РќР°Р·РІР°РЅРёРµ РєР°С‚РµРіРѕСЂРёРё (Financial, Infrastructure, Social, Environmental)

        Returns:
            Tuple РёР· (query_string, parameters)

        Example:
            >>> query, params = CypherQueries.get_criteria_by_category("Financial")
            >>> # query: "MATCH (c:Category {name: $category})-[:HAS_INDICATOR]->(i:Indicator) ..."
            >>> # params: {"category": "Financial"}
        """
        query = """
        MATCH (c:Category {name: $category})-[:HAS_INDICATOR]->(i:Indicator)
        RETURN i.id as id, i.name as name, i.weight as weight, i.description as description
        ORDER BY i.name
        """
        params = {"category": category}
        return query, params

    @staticmethod
    def get_all_categories_with_weights() -> tuple[str, Dict[str, Any]]:
        """РџРѕР»СѓС‡РёС‚СЊ РІСЃРµ РєР°С‚РµРіРѕСЂРёРё СЃ РёС… РІРµСЃР°РјРё.

        Returns:
            Tuple РёР· (query_string, parameters)

        Example:
            >>> query, params = CypherQueries.get_all_categories_with_weights()
            >>> # Р’РѕР·РІСЂР°С‰Р°РµС‚: [{name: "Financial", weight: 0.25}, ...]
        """
        query = """
        MATCH (g:Goal)-[:HAS_CATEGORY]->(c:Category)
        RETURN c.name as name, c.weight as weight, c.description as description
        ORDER BY c.name
        """
        params = {}
        return query, params

    @staticmethod
    def get_subtree(parent_id: str) -> tuple[str, Dict[str, Any]]:
        """РџРѕР»СѓС‡РёС‚СЊ РїРѕРґРґРµСЂРµРІРѕ РёРµСЂР°СЂС…РёРё РЅР°С‡РёРЅР°СЏ СЃ СѓР·Р»Р° parent_id.

        Args:
            parent_id: ID СЂРѕРґРёС‚РµР»СЊСЃРєРѕРіРѕ СѓР·Р»Р° (Goal, Category РёР»Рё Indicator)

        Returns:
            Tuple РёР· (query_string, parameters)

        Example:
            >>> query, params = CypherQueries.get_subtree("GOAL_INVEST")
            >>> # Р’РµСЂРЅС‘С‚ РІСЃРµ Category -> Indicator РїРѕРґ С†РµР»СЊСЋ
        """
        query = """
        MATCH path = (parent {id: $parent_id})-[*1..3]->(child)
        RETURN parent, child, relationships(path) as rels
        ORDER BY length(path)
        """
        params = {"parent_id": parent_id}
        return query, params

    @staticmethod
    def search_criteria(pattern: str) -> tuple[str, Dict[str, Any]]:
        """РџРѕРёСЃРє РєСЂРёС‚РµСЂРёРµРІ РїРѕ РїР°С‚С‚РµСЂРЅСѓ РІ РЅР°Р·РІР°РЅРёРё РёР»Рё РѕРїРёСЃР°РЅРёРё.

        Args:
            pattern: РџР°С‚С‚РµСЂРЅ РїРѕРёСЃРєР° (СЂРµРіРёСЃС‚СЂРѕРЅРµР·Р°РІРёСЃРёРјС‹Р№)

        Returns:
            Tuple РёР· (query_string, parameters)

        Example:
            >>> query, params = CypherQueries.search_criteria("npv")
            >>> # РќР°Р№РґС‘С‚ РІСЃРµ РєСЂРёС‚РµСЂРёРё СЃ "npv" РІ name РёР»Рё description
        """
        query = """
        MATCH (i:Indicator)
        WHERE toLower(i.name) CONTAINS toLower($pattern)
           OR toLower(i.description) CONTAINS toLower($pattern)
        RETURN i.id as id, i.name as name, i.description as description
        ORDER BY i.name
        """
        params = {"pattern": pattern}
        return query, params

    @staticmethod
    def get_indicator_with_category(indicator_id: str) -> tuple[str, Dict[str, Any]]:
        """РџРѕР»СѓС‡РёС‚СЊ РёРЅРґРёРєР°С‚РѕСЂ РІРјРµСЃС‚Рµ СЃ РµРіРѕ РєР°С‚РµРіРѕСЂРёРµР№.

        Args:
            indicator_id: ID РёРЅРґРёРєР°С‚РѕСЂР°

        Returns:
            Tuple РёР· (query_string, parameters)

        Example:
            >>> query, params = CypherQueries.get_indicator_with_category("NPV")
            >>> # Р’РµСЂРЅС‘С‚: {indicator: {...}, category: {name: "Financial", ...}}
        """
        query = """
        MATCH (c:Category)-[:HAS_INDICATOR]->(i:Indicator {id: $indicator_id})
        RETURN i as indicator, c as category
        """
        params = {"indicator_id": indicator_id}
        return query, params

    @staticmethod
    def get_all_hierarchy() -> tuple[str, Dict[str, Any]]:
        """РџРѕР»СѓС‡РёС‚СЊ РїРѕР»РЅСѓСЋ РёРµСЂР°СЂС…РёСЋ РњРђР (Goal -> Categories -> Indicators).

        Returns:
            Tuple РёР· (query_string, parameters)

        Example:
            >>> query, params = CypherQueries.get_all_hierarchy()
            >>> # Р’РµСЂРЅС‘С‚ РїРѕР»РЅС‹Р№ РіСЂР°С„ РѕС‚ Goal РґРѕ Indicators
        """
        query = """
        MATCH (g:Goal)-[:HAS_CATEGORY]->(c:Category)-[:HAS_INDICATOR]->(i:Indicator)
        RETURN g.name as goal, 
               c.name as category, c.weight as category_weight,
               i.id as indicator_id, i.name as indicator_name, i.weight as indicator_weight
        ORDER BY c.name, i.name
        """
        params = {}
        return query, params

    @staticmethod
    def create_goal_node() -> tuple[str, Dict[str, Any]]:
        """РЎРѕР·РґР°С‚СЊ СѓР·РµР» Goal РµСЃР»Рё РЅРµ СЃСѓС‰РµСЃС‚РІСѓРµС‚.

        Returns:
            Tuple РёР· (query_string, parameters)

        Example:
            >>> query, params = CypherQueries.create_goal_node()
            >>> # MERGE СЃРѕР·РґР°С‘С‚ СѓР·РµР» С‚РѕР»СЊРєРѕ РµСЃР»Рё РµРіРѕ РЅРµС‚
        """
        query = """
        MERGE (g:Goal {id: 'GOAL_INVEST'})
        ON CREATE SET g.name = 'РРЅРІРµСЃС‚РёС†РёРѕРЅРЅР°СЏ РїСЂРёРІР»РµРєР°С‚РµР»СЊРЅРѕСЃС‚СЊ РїСЂРѕРµРєС‚Р° РљР Рў',
                      g.created_at = datetime()
        RETURN g
        """
        params = {}
        return query, params

    @staticmethod
    def create_category_node(
        category_id: str, name: str, weight: float, description: str = ""
    ) -> tuple[str, Dict[str, Any]]:
        """РЎРѕР·РґР°С‚СЊ СѓР·РµР» Category Рё СЃРІСЏР·Р°С‚СЊ СЃ Goal.

        Args:
            category_id: ID РєР°С‚РµРіРѕСЂРёРё
            name: РќР°Р·РІР°РЅРёРµ РєР°С‚РµРіРѕСЂРёРё
            weight: Р’РµСЃ РєР°С‚РµРіРѕСЂРёРё (0.0-1.0)
            description: РћРїРёСЃР°РЅРёРµ РєР°С‚РµРіРѕСЂРёРё

        Returns:
            Tuple РёР· (query_string, parameters)
        """
        query = """
        MATCH (g:Goal {id: 'GOAL_INVEST'})
        MERGE (c:Category {id: $category_id})
        ON CREATE SET c.name = $name, 
                      c.weight = $weight, 
                      c.description = $description,
                      c.created_at = datetime()
        MERGE (g)-[:HAS_CATEGORY]->(c)
        RETURN c
        """
        params = {
            "category_id": category_id,
            "name": name,
            "weight": weight,
            "description": description,
        }
        return query, params

    @staticmethod
    def create_indicator_node(
        indicator_id: str,
        category_id: str,
        name: str,
        weight: float,
        description: str = "",
    ) -> tuple[str, Dict[str, Any]]:
        """РЎРѕР·РґР°С‚СЊ СѓР·РµР» Indicator Рё СЃРІСЏР·Р°С‚СЊ СЃ Category.

        Args:
            indicator_id: ID РёРЅРґРёРєР°С‚РѕСЂР°
            category_id: ID СЂРѕРґРёС‚РµР»СЊСЃРєРѕР№ РєР°С‚РµРіРѕСЂРёРё
            name: РќР°Р·РІР°РЅРёРµ РёРЅРґРёРєР°С‚РѕСЂР°
            weight: Р’РµСЃ РёРЅРґРёРєР°С‚РѕСЂР° РІРЅСѓС‚СЂРё РєР°С‚РµРіРѕСЂРёРё
            description: РћРїРёСЃР°РЅРёРµ РёРЅРґРёРєР°С‚РѕСЂР°

        Returns:
            Tuple РёР· (query_string, parameters)
        """
        query = """
        MATCH (c:Category {id: $category_id})
        MERGE (i:Indicator {id: $indicator_id})
        ON CREATE SET i.name = $name,
                      i.weight = $weight,
                      i.description = $description,
                      i.created_at = datetime()
        MERGE (c)-[:HAS_INDICATOR]->(i)
        RETURN i
        """
        params = {
            "indicator_id": indicator_id,
            "category_id": category_id,
            "name": name,
            "weight": weight,
            "description": description,
        }
        return query, params

    @staticmethod
    def delete_all_hierarchy() -> tuple[str, Dict[str, Any]]:
        """РЈРґР°Р»РёС‚СЊ РІСЃСЋ РёРµСЂР°СЂС…РёСЋ РњРђР (РґР»СЏ С‚РµСЃС‚РѕРІ/РїРµСЂРµСЃРѕР·РґР°РЅРёСЏ).

        Returns:
            Tuple РёР· (query_string, parameters)

        Warning:
            РСЃРїРѕР»СЊР·РѕРІР°С‚СЊ С‚РѕР»СЊРєРѕ РІ С‚РµСЃС‚Р°С… РёР»Рё РґР»СЏ РїРѕР»РЅРѕРіРѕ РїРµСЂРµСЃРѕР·РґР°РЅРёСЏ!
        """
        query = """
        MATCH (n)
        WHERE n:Goal OR n:Category OR n:Indicator
        DETACH DELETE n
        """
        params = {}
        return query, params
