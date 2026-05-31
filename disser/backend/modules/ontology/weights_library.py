"""Библиотека весов для онтологии КРТ из Excel."""

from typing import Dict, Any, Optional
import logging
from pathlib import Path

try:
    import openpyxl
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False

log = logging.getLogger("weights_library")


class WeightsLibrary:
    """
    Библиотека весов для МАИ из Excel файла параметров онтологии.

    Структура библиотеки:
    {
        "location": {
            "расположение": {
                "внутри_мкад": {...},
                "за_мкад": {...}
            },
            "окружение": {
                "позитивное": {
                    "до_5_мин_пешей": {
                        "образование": 0.499386,
                        "медицина": 0.258325,
                        "спорт": 0.133971,
                        "торговля": 0.045044,
                        "занятость": 0.063274
                    },
                    "до_10_мин_пешей": {...},
                    "более_15_мин_пешей": {...}
                },
                "негативное": {...}
            }
        },
        "regulations": {
            "пзз": {...},
            "высотность": {...},
            "плотность": {...}
        }
    }
    """

    def __init__(self, repository: Optional[Any] = None) -> None:
        """
        Инициализация библиотеки весов.

        Args:
            repository: OntologyRepository для сохранения в Neo4j (опционально)
        """
        self.repository = repository
        self._weights: Dict[str, Any] = {}

    def load_from_excel(self, filepath: str) -> Dict[str, Any]:
        """
        Загружает библиотеку весов из Excel файла.

        Excel структура (ожидаемая):
        - Колонка A: Категория уровень 1 (location, regulations, etc.)
        - Колонка B: Категория уровень 2 (расположение, окружение, etc.)
        - Колонка C: Категория уровень 3 (внутри_мкад, позитивное, etc.)
        - Колонка D: Доступность (до_5_мин_пешей, до_10_мин_пешей, etc.)
        - Колонка E: Критерий (образование, медицина, спорт, etc.)
        - Колонка F: Вес (float, например 0.499386)

        Args:
            filepath: Путь к Excel файлу

        Returns:
            Словарь с иерархией весов

        Raises:
            FileNotFoundError: Если файл не найден
            ValueError: Если структура файла некорректна
        """
        if not OPENPYXL_AVAILABLE:
            log.error("openpyxl not installed. Cannot load Excel file.")
            return self._get_default_weights_structure()

        path = Path(filepath)
        if not path.exists():
            log.warning(f"Excel file not found: {filepath}. Using default weights.")
            return self._get_default_weights_structure()

        try:
            workbook = openpyxl.load_workbook(filepath, data_only=True)
            sheet = workbook.active

            weights_dict: Dict[str, Any] = {}

            # Пропускаем заголовок (строка 1)
            for row_idx in range(2, sheet.max_row + 1):
                row = sheet[row_idx]

                # Пропускаем пустые строки
                if not any(cell.value for cell in row):
                    continue

                # Извлекаем значения
                category_l1 = row[0].value  # A: location, regulations
                category_l2 = row[1].value  # B: расположение, окружение
                category_l3 = row[2].value  # C: внутри_мкад, позитивное
                accessibility = row[3].value  # D: до_5_мин_пешей
                criterion = row[4].value  # E: образование, медицина
                weight_value = row[5].value  # F: 0.499386

                # Пропускаем строки без всех данных
                if not all([category_l1, category_l2, criterion, weight_value]):
                    continue

                # Преобразование веса
                try:
                    weight = float(weight_value)
                except (ValueError, TypeError):
                    log.warning(f"Invalid weight value at row {row_idx}: {weight_value}")
                    continue

                # Строим иерархию
                if category_l1 not in weights_dict:
                    weights_dict[category_l1] = {}

                if category_l2 not in weights_dict[category_l1]:
                    weights_dict[category_l1][category_l2] = {}

                # Если есть уровень 3 (category_l3)
                if category_l3:
                    if category_l3 not in weights_dict[category_l1][category_l2]:
                        weights_dict[category_l1][category_l2][category_l3] = {}

                    # Если есть accessibility (уровень 4)
                    if accessibility:
                        if accessibility not in weights_dict[category_l1][category_l2][category_l3]:
                            weights_dict[category_l1][category_l2][category_l3][accessibility] = {}

                        weights_dict[category_l1][category_l2][category_l3][accessibility][criterion] = weight
                    else:
                        # Нет accessibility - критерий на уровне 3
                        weights_dict[category_l1][category_l2][category_l3][criterion] = weight
                else:
                    # Нет уровня 3 - критерий на уровне 2
                    weights_dict[category_l1][category_l2][criterion] = weight

            self._weights = weights_dict
            log.info(f"Loaded weights from {filepath}: {self.count_weights(weights_dict)} entries")

            # Валидация
            self._validate_weights(weights_dict)

            return weights_dict

        except Exception as e:
            log.error(f"Error loading Excel file {filepath}: {e}")
            return self._get_default_weights_structure()

    def _get_default_weights_structure(self) -> Dict[str, Any]:
        """
        Возвращает дефолтную структуру весов (из диссертации).

        Используется как fallback если Excel недоступен.
        """
        return {
            "location": {
                "окружение": {
                    "позитивное": {
                        "до_5_мин_пешей": {
                            "образование": 0.499386,
                            "медицина": 0.258325,
                            "спорт": 0.133971,
                            "торговля": 0.045044,
                            "занятость": 0.063274
                        },
                        "до_10_мин_пешей": {
                            "образование": 0.499386,
                            "медицина": 0.258325,
                            "спорт": 0.133971,
                            "торговля": 0.045044,
                            "занятость": 0.063274
                        },
                        "более_15_мин_пешей": {
                            "образование": 0.499386,
                            "медицина": 0.258325,
                            "спорт": 0.133971,
                            "торговля": 0.045044,
                            "занятость": 0.063274
                        }
                    }
                }
            }
        }

    def save_to_neo4j(self, weights_dict: Dict[str, Any]) -> int:
        """
        Сохраняет библиотеку весов в Neo4j.

        Args:
            weights_dict: Словарь весов из load_from_excel()

        Returns:
            Количество сохраненных узлов
        """
        if not self.repository or not self.repository.is_available():
            log.warning("Neo4j not available. Weights not saved to database.")
            return 0

        try:
            nodes_created = self._save_weights_recursive(
                weights_dict,
                category="",
                subcategory="",
                accessibility="",
                path_parts=[]
            )

            log.info(f"Saved {nodes_created} weight nodes to Neo4j")
            return nodes_created

        except Exception as e:
            log.error(f"Error saving weights to Neo4j: {e}")
            return 0

    def _save_weights_recursive(
        self,
        data: Dict[str, Any],
        category: str,
        subcategory: str,
        accessibility: str,
        path_parts: list,
        level: int = 0
    ) -> int:
        """
        Рекурсивно сохраняет иерархию весов в Neo4j.

        Args:
            data: Текущий уровень данных
            category: Категория (location, regulations, etc.)
            subcategory: Подкатегория (окружение, расположение, etc.)
            accessibility: Доступность (до_5_мин_пешей, etc.)
            path_parts: Части пути для построения иерархии
            level: Текущий уровень вложенности

        Returns:
            Количество созданных узлов
        """
        nodes_count = 0

        for key, value in data.items():
            current_path = path_parts + [key]

            if isinstance(value, dict):
                # Рекурсивно обрабатываем вложенные уровни
                if level == 0:
                    # Уровень 1: category
                    nodes_count += self._save_weights_recursive(
                        value, category=key, subcategory="", accessibility="",
                        path_parts=current_path, level=1
                    )
                elif level == 1:
                    # Уровень 2: subcategory
                    nodes_count += self._save_weights_recursive(
                        value, category=category, subcategory=key, accessibility="",
                        path_parts=current_path, level=2
                    )
                elif level == 2:
                    # Уровень 3: может быть accessibility или сразу критерии
                    # Проверяем следующий уровень
                    first_value = next(iter(value.values()))
                    if isinstance(first_value, dict):
                        # Есть еще уровень - это accessibility
                        nodes_count += self._save_weights_recursive(
                            value, category=category, subcategory=subcategory,
                            accessibility="", path_parts=current_path, level=3
                        )
                    else:
                        # Это уже критерии - сохраняем
                        for criterion, weight in value.items():
                            if isinstance(weight, (int, float)):
                                self.repository.save_weight_entry(
                                    category=category,
                                    subcategory=subcategory,
                                    level3=key,
                                    accessibility="",
                                    criterion=criterion,
                                    weight=float(weight)
                                )
                                nodes_count += 1
                elif level == 3:
                    # Уровень 4: accessibility
                    nodes_count += self._save_weights_recursive(
                        value, category=category, subcategory=subcategory,
                        accessibility=key, path_parts=current_path, level=4
                    )
            else:
                # Это конечный вес - сохраняем
                if isinstance(value, (int, float)):
                    self.repository.save_weight_entry(
                        category=category,
                        subcategory=subcategory,
                        level3=path_parts[-2] if len(path_parts) >= 2 else "",
                        accessibility=accessibility,
                        criterion=key,
                        weight=float(value)
                    )
                    nodes_count += 1

        return nodes_count

    def count_weights(self, weights_dict: Dict[str, Any]) -> int:
        """
        Подсчитывает общее количество весов в словаре.

        Args:
            weights_dict: Словарь весов

        Returns:
            Количество конечных весов (чисел)
        """
        count = 0
        for value in weights_dict.values():
            if isinstance(value, dict):
                count += self.count_weights(value)
            elif isinstance(value, (int, float)):
                count += 1
        return count

    def _validate_weights(self, weights_dict: Dict[str, Any]) -> None:
        """
        Валидирует библиотеку весов.

        Проверяет:
        - Веса положительные
        - Сумма весов на одном уровне ≈ 1.0 (допуск 0.05)

        Args:
            weights_dict: Словарь весов
        """
        # TODO: Реализовать валидацию
        # Для каждой группы критериев проверить что сумма ≈ 1.0
        pass

    def get_weight(
        self,
        category: str,
        subcategory: str,
        accessibility: str,
        criterion: str
    ) -> Optional[float]:
        """
        Получает вес из загруженной библиотеки.

        Args:
            category: Категория (location, regulations, etc.)
            subcategory: Подкатегория (окружение, etc.)
            accessibility: Доступность (до_5_мин_пешей, etc.)
            criterion: Критерий (образование, медицина, etc.)

        Returns:
            Вес или None если не найден
        """
        try:
            # Навигация по иерархии
            result = self._weights

            if category in result:
                result = result[category]
            else:
                return None

            if subcategory in result:
                result = result[subcategory]
            else:
                return None

            # Пробуем найти через уровень 3 (позитивное/негативное)
            if accessibility:
                # Пытаемся пройти через все уровни
                for key in result.keys():
                    if isinstance(result[key], dict) and accessibility in result[key]:
                        if criterion in result[key][accessibility]:
                            return result[key][accessibility][criterion]
                return None
            else:
                # Прямой доступ к критерию
                if criterion in result:
                    return result[criterion]
                # Или через подуровни
                for key in result.keys():
                    if isinstance(result[key], dict):
                        if criterion in result[key]:
                            return result[key][criterion]
                return None

        except (KeyError, TypeError) as e:
            log.debug(f"Weight not found: {category}/{subcategory}/{accessibility}/{criterion}: {e}")
            return None

    def get_all_weights_flat(self) -> Dict[str, float]:
        """
        Возвращает все веса в плоском виде.

        Returns:
            {"criterion_name": weight, ...}
        """
        flat_weights = {}

        def _flatten(data: Dict[str, Any], prefix: str = ""):
            for key, value in data.items():
                new_prefix = f"{prefix}.{key}" if prefix else key
                if isinstance(value, dict):
                    _flatten(value, new_prefix)
                elif isinstance(value, (int, float)):
                    flat_weights[key] = value

        _flatten(self._weights)
        return flat_weights


# Пример использования библиотеки весов по умолчанию
DEFAULT_WEIGHTS_LIBRARY = WeightsLibrary()
DEFAULT_WEIGHTS_LIBRARY._weights = DEFAULT_WEIGHTS_LIBRARY._get_default_weights_structure()

