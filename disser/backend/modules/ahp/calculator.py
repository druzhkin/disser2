import numpy as np
from typing import List, Dict, Any, Optional, TYPE_CHECKING
from backend.models.ahp import AHPWeights, AHPResult

if TYPE_CHECKING:
    from backend.modules.ontology.neo4j_loader import Neo4jOntologyLoader


class AHP_Calculator:
    """РљР°Р»СЊРєСѓР»СЏС‚РѕСЂ РјРµС‚РѕРґР° Р°РЅР°Р»РёР·Р° РёРµСЂР°СЂС…РёР№ (РњРђР) СЃ РёРЅС‚РµРіСЂР°С†РёРµР№ Neo4j"""

    def __init__(self, use_ontology: bool = False):
        """РРЅРёС†РёР°Р»РёР·РёСЂРѕРІР°С‚СЊ РєР°Р»СЊРєСѓР»СЏС‚РѕСЂ.
        
        Args:
            use_ontology: РСЃРїРѕР»СЊР·РѕРІР°С‚СЊ РєСЂРёС‚РµСЂРёРё РёР· Neo4j РѕРЅС‚РѕР»РѕРіРёРё
        """
        # РЎС‚Р°РЅРґР°СЂС‚РЅР°СЏ С€РєР°Р»Р° РЎР°Р°С‚Рё
        self.saaty_scale = {
            1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: 6, 7: 7, 8: 8, 9: 9,
            0.5: 1/2, 1/3: 1/3, 1/4: 1/4, 1/5: 1/5, 1/6: 1/6, 1/7: 1/7, 1/8: 1/8, 1/9: 1/9
        }
        self.use_ontology = use_ontology
        self.ontology_loader: Optional['Neo4jOntologyLoader'] = None

    def initialize_from_ontology(self, loader: 'Neo4jOntologyLoader') -> None:
        """Р—Р°РіСЂСѓР·РёС‚СЊ СЃС‚СЂСѓРєС‚СѓСЂСѓ РђРќРџ РёР· РѕРЅС‚РѕР»РѕРіРёРё Neo4j.
        
        Args:
            loader: Р—Р°РіСЂСѓР·С‡РёРє Neo4j РѕРЅС‚РѕР»РѕРіРёРё
            
        Example:
            >>> calc = AHP_Calculator(use_ontology=True)
            >>> loader = Neo4jOntologyLoader(mock=True)
            >>> calc.initialize_from_ontology(loader)
        """
        self.ontology_loader = loader
        self.use_ontology = True
        
        # Р—Р°РіСЂСѓР¶Р°РµРј РєСЂРёС‚РµСЂРёРё РёР· РѕРЅС‚РѕР»РѕРіРёРё
        all_criteria = loader.get_all_criteria()
        
        # Р—РґРµСЃСЊ РјРѕР¶РЅРѕ РґРѕР±Р°РІРёС‚СЊ РІР°Р»РёРґР°С†РёСЋ СЃС‚СЂСѓРєС‚СѓСЂС‹ РєСЂРёС‚РµСЂРёРµРІ
        if not all_criteria:
            raise ValueError("No criteria loaded from ontology")

    def calculate_from_weights(self, weights: AHPWeights) -> AHPResult:
        """Р Р°СЃС‡С‘С‚ РёРЅРґРµРєСЃР° СѓС‡Р°СЃС‚РєР° РёР· РіРѕС‚РѕРІС‹С… РІРµСЃРѕРІ РєСЂРёС‚РµСЂРёРµРІ.

        Args:
            weights: Р’РµСЃР° РєСЂРёС‚РµСЂРёРµРІ

        Returns:
            Р РµР·СѓР»СЊС‚Р°С‚ СЂР°СЃС‡С‘С‚Р°
        """
        # РќРѕСЂРјР°Р»РёР·Р°С†РёСЏ РІРµСЃРѕРІ
        total = weights.accessibility + weights.ecology + weights.transport + weights.socialInfra + weights.economics
        if total == 0:
            normalized_weights = AHPWeights(accessibility=0.2, ecology=0.2, transport=0.2, socialInfra=0.2, economics=0.2)
        else:
            normalized_weights = AHPWeights(
                accessibility=weights.accessibility / total,
                ecology=weights.ecology / total,
                transport=weights.transport / total,
                socialInfra=weights.socialInfra / total,
                economics=weights.economics / total
            )

        # Р’С‹С‡РёСЃР»РµРЅРёРµ РѕС†РµРЅРєРё СѓС‡Р°СЃС‚РєР° (РёРЅС‚РµРіСЂРёСЂСѓРµРј РѕС†РµРЅРєРё СЃ РІРµСЃРѕРІС‹РјРё РєРѕСЌС„С„РёС†РёРµРЅС‚Р°РјРё)
        # Р’ СЂРµР°Р»СЊРЅРѕРј РїСЂРѕРµРєС‚Рµ Р·РґРµСЃСЊ РґРѕР»Р¶РЅС‹ Р±С‹С‚СЊ РѕС†РµРЅРєРё РґР»СЏ РєР°Р¶РґРѕРіРѕ РєСЂРёС‚РµСЂРёСЏ
        mock_scores = {
            "accessibility": 0.8,
            "ecology": 0.6,
            "transport": 0.7,
            "socialInfra": 0.5,
            "economics": 0.9
        }

        site_index = sum(
            mock_scores[criterion] * getattr(normalized_weights, criterion)
            for criterion in ["accessibility", "ecology", "transport", "socialInfra", "economics"]
        )

        criteria_scores = mock_scores.copy()

        return AHPResult(
            siteIndex=min(site_index, 1.0),  # РћРіСЂР°РЅРёС‡РёРІР°РµРј РЅР° 1.0
            criteriaScores=criteria_scores,
            consistencyRatio=0.0,  # Р”Р»СЏ РїСЂСЏРјС‹С… РІРµСЃРѕРІ РѕС‚РЅРѕС€РµРЅРёРµ СЃРѕРіР»Р°СЃРѕРІР°РЅРЅРѕСЃС‚Рё = 0
            isConsistent=True,
            weights=normalized_weights
        )

    def calculate_from_matrix(self, matrix: np.ndarray) -> tuple[AHPResult, float]:
        """Р Р°СЃС‡С‘С‚ РІРµСЃРѕРІ РїРѕ РјРµС‚РѕРґСѓ РњРђР РёР· РјР°С‚СЂРёС†С‹ РїР°СЂРЅС‹С… СЃСЂР°РІРЅРµРЅРёР№.

        Args:
            matrix: РљРІР°РґСЂР°С‚РЅР°СЏ РјР°С‚СЂРёС†Р° РїР°СЂРЅС‹С… СЃСЂР°РІРЅРµРЅРёР№

        Returns:
            РљРѕСЂС‚РµР¶ (СЂРµР·СѓР»СЊС‚Р°С‚, CR - consistency ratio)
        """
        if matrix.shape[0] != matrix.shape[1]:
            raise ValueError("Matrix must be square")

        n = matrix.shape[0]

        # РќРѕСЂРјР°Р»РёР·РёСЂРѕРІР°С‚СЊ РјР°С‚СЂРёС†Сѓ
        column_sums = np.sum(matrix, axis=0)
        normalized_matrix = matrix / column_sums

        # Р’С‹С‡РёСЃР»РµРЅРёРµ РІРµСЃРѕРІ (СЃСЂРµРґРЅРµРµ РїРѕ СЃС‚СЂРѕРєР°Рј)
        weights = np.mean(normalized_matrix, axis=1)

        # Р’С‹С‡РёСЃР»РµРЅРёРµ consistency ratio
        weighted_sum = np.sum(matrix * weights, axis=1)
        lambda_max = np.mean(weighted_sum / weights)
        ci = (lambda_max - n) / (n - 1)
        ri = self._get_random_index(n)
        cr = ci / ri if ri > 0 else 0

        # РЎРѕР·РґР°С‘Рј РѕР±СЉРµРєС‚ РІРµСЃРѕРІ
        ahp_weights = AHPWeights(
            accessibility=float(weights[0]) if len(weights) > 0 else 0.2,
            ecology=float(weights[1]) if len(weights) > 1 else 0.2,
            transport=float(weights[2]) if len(weights) > 2 else 0.2,
            socialInfra=float(weights[3]) if len(weights) > 3 else 0.2,
            economics=float(weights[4]) if len(weights) > 4 else 0.2
        )

        # Р’С‹С‡РёСЃР»РµРЅРёРµ РѕС†РµРЅРєРё СѓС‡Р°СЃС‚РєР°
        mock_scores = {
            "accessibility": 0.8,
            "ecology": 0.6,
            "transport": 0.7,
            "socialInfra": 0.5,
            "economics": 0.9
        }

        site_index = sum(
            mock_scores[criterion] * getattr(ahp_weights, criterion)
            for criterion in ["accessibility", "ecology", "transport", "socialInfra", "economics"]
        )

        criteria_scores = mock_scores.copy()

        result = AHPResult(
            siteIndex=min(site_index, 1.0),
            criteriaScores=criteria_scores,
            consistencyRatio=float(cr),
            isConsistent=cr < 0.1,  # CR < 10% СЃС‡РёС‚Р°РµС‚СЃСЏ СЃРѕРіР»Р°СЃРѕРІР°РЅРЅС‹Рј
            weights=ahp_weights
        )

        return result, float(cr)

    def _get_random_index(self, n: int) -> float:
        """РџРѕР»СѓС‡РёС‚СЊ СЃР»СѓС‡Р°Р№РЅС‹Р№ РёРЅРґРµРєСЃ РґР»СЏ Р·Р°РґР°РЅРЅРѕРіРѕ СЂР°Р·РјРµСЂР° РјР°С‚СЂРёС†С‹"""
        ri_values = {
            1: 0.0, 2: 0.0, 3: 0.58, 4: 0.9, 5: 1.12, 6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45
        }
        return ri_values.get(n, 1.49)  # Р”Р»СЏ n > 9 РёСЃРїРѕР»СЊР·СѓРµС‚СЃСЏ РїСЂРёР±Р»РёР¶РµРЅРёРµ


def parse_csv_comparisons(csv_content: str) -> np.ndarray:
    """РџР°СЂСЃРёРЅРі CSV РІ РјР°С‚СЂРёС†Сѓ СЃСЂР°РІРЅРµРЅРёР№.

    Args:
        csv_content: РЎРѕРґРµСЂР¶РёРјРѕРµ CSV С„Р°Р№Р»Р°

    Returns:
        РњР°С‚СЂРёС†Р° РїР°СЂРЅС‹С… СЃСЂР°РІРЅРµРЅРёР№
    """
    lines = csv_content.strip().split('\n')
    if len(lines) < 5:
        raise ValueError("CSV must contain at least 5 rows")

    matrix = []
    for line in lines[:5]:  # Р‘РµСЂС‘Рј С‚РѕР»СЊРєРѕ РїРµСЂРІС‹Рµ 5 СЃС‚СЂРѕРє (5 РєСЂРёС‚РµСЂРёРµРІ)
        values = line.split(',')
        row = []
        for val in values[:5]:  # Р‘РµСЂС‘Рј С‚РѕР»СЊРєРѕ РїРµСЂРІС‹Рµ 5 СЃС‚РѕР»Р±С†РѕРІ
            try:
                row.append(float(val.strip()))
            except ValueError:
                row.append(1.0)  # РџРѕ СѓРјРѕР»С‡Р°РЅРёСЋ
        matrix.append(row)

    return np.array(matrix)
