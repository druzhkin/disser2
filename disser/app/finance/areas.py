"""Расчёт площадей по функциям и продаваемых."""

from .schema import CalcRequest


def compute_areas(inp: CalcRequest) -> dict:
    """Вычисляет площади по функциям и продаваемые площади.

    Returns:
        Словарь с полями:
        - gfa_total: общая площадь застройки (м²)
        - res_total: жилая площадь (м²)
        - com_total: коммерческая площадь (м²)
        - soc_total: социальная площадь (м²)
        - res_sell: продаваемая жилая площадь (м²)
        - com_sell: продаваемая коммерческая площадь (м²)
    """
    # GFA = area_ga * 10_000 * density_m2_per_ga / 10_000 = area_ga * density_m2_per_ga
    gfa_total = inp.site.area_ga * inp.site.density_m2_per_ga

    # Разделение по функциям
    res_total = gfa_total * inp.mix.residential_share
    com_total = gfa_total * inp.mix.commercial_share
    soc_total = gfa_total * inp.mix.social_share

    # Продаваемые площади
    res_sell = res_total * inp.mix.sellable_ratio_res
    com_sell = com_total * inp.mix.sellable_ratio_com

    return {
        "gfa_total": round(gfa_total, 2),
        "res_total": round(res_total, 2),
        "com_total": round(com_total, 2),
        "soc_total": round(soc_total, 2),
        "res_sell": round(res_sell, 2),
        "com_sell": round(com_sell, 2),
    }
