"""Автодиагностика ошибок в KPI."""

import numpy as np
from typing import Dict, Any, List

def diagnose_kpi_issues(result: Dict[str, Any]) -> List[str]:
    """
    Автоматическая диагностика потенциальных проблем в результатах.
    
    Returns:
        Список предупреждений
    """
    warnings = []
    
    if 'kpi' not in result:
        warnings.append("Missing KPI section")
        return warnings
    
    kpi = result['kpi']
    cashflow = result.get('cashflow', [])
    
    # Check IRR range
    irr = kpi.get('irr', 0)
    if irr < -0.5 or irr > 2.0:
        warnings.append(f"IRR out of reasonable range: {irr:.1%}")
    
    # Check NPV sign
    npv = kpi.get('npv', 0)
    if npv < -1e9:  # Unrealistically negative
        warnings.append(f"Unrealistically negative NPV: {npv:,.0f}")
    
    # Check cashflow consistency
    if cashflow:
        total_fcf = sum(row.get('fcf', 0) for row in cashflow)
        reported_fcf = result.get('aggregates', {}).get('fcf_total', 0)
        if abs(total_fcf - reported_fcf) > 1:
            warnings.append("FCF total mismatch between cashflow and aggregates")
    
    # Check VAT logic
    aggregates = result.get('aggregates', {})
    vat_out = aggregates.get('vat_output_total', 0)
    vat_in = aggregates.get('vat_input_total', 0)
    revenue = aggregates.get('revenue_total', 0)

    if revenue > 0 and vat_out / revenue > 0.5:
        warnings.append("VAT output suspiciously high relative to revenue")

    # New diagnostics per requirements

    # 1. VAT mismatch: |VAT_out - VAT_in| significant
    vat_diff = abs(vat_out - vat_in)
    if max(vat_out, vat_in) > 0:
        vat_diff_pct = vat_diff / max(vat_out, vat_in)
        if vat_diff_pct > 0.01:  # 1% threshold
            warnings.append(f"vat_mismatch: VAT input/output difference {vat_diff_pct:.1%} > 1%")

    # 2. CAPEX anomaly: check if CAPEX grows with positive indexation
    if cashflow:
        capex_values = [row.get('capex_gross', 0) for row in cashflow]
        # Check if later CAPEX > earlier CAPEX (should grow with indexation)
        early_capex = np.mean(capex_values[:12]) if len(capex_values) >= 12 else 0
        late_capex = np.mean(capex_values[-12:]) if len(capex_values) >= 12 else 0
        if early_capex > 0 and late_capex <= early_capex:
            warnings.append("capex_anomaly: CAPEX not growing despite positive indexation")

    # 3. IRR instability check (simplified - check if IRR calculation is stable)
    if 'irr' in kpi and cashflow:
        base_irr = kpi['irr']
        # Test small perturbation
        cf_list = [row.get('fcf', 0) for row in cashflow]
        if cf_list and len(cf_list) > 1:
            # Add small perturbation to first CF
            perturbed_cf = cf_list.copy()
            perturbed_cf[0] *= 1.001  # 0.1% change

            try:
                from .metrics import calc_irr
                perturbed_irr = calc_irr(perturbed_cf)
                if abs(base_irr - perturbed_irr) > 0.005:  # 0.5 percentage points
                    warnings.append(f"irr_unstable: IRR changes {abs(base_irr - perturbed_irr):.1%} > 0.5 п.п. on small perturbation")
            except:
                pass

    # 4. Timing mismatch: check revenue starts early, CAPEX concentrated early
    if cashflow:
        # Revenue should start in first few quarters (convert to quarters)
        revenue_quarters = [i for i, row in enumerate(cashflow) if row.get('revenue_net', 0) > 0]
        if revenue_quarters and revenue_quarters[0] > 2:  # Revenue starts after 2 quarters
            warnings.append("timing_mismatch: Revenue starts too late in the project")

        # CAPEX should be concentrated in early quarters
        capex_total = sum(row.get('capex_net', 0) for row in cashflow)
        capex_early = sum(row.get('capex_net', 0) for row in cashflow[:4])  # First 4 quarters
        if capex_total > 0 and capex_early / capex_total < 0.7:  # Less than 70% in first year
            warnings.append("timing_mismatch: CAPEX not concentrated in early project phase")

    # 5. Excel comparison diagnostics (new)
    # These will be checked when Excel data is available
    excel_ref = result.get('excel_reference', {})
    if excel_ref:
        # IRR deviation from Excel
        excel_irr = excel_ref.get('irr_excel')
        if excel_irr is not None and 'irr' in kpi:
            irr_diff = abs(kpi['irr'] - excel_irr)
            if irr_diff > 0.0005:  # 0.05 п.п.
                warnings.append(f"irr_deviation: IRR differs from Excel by {irr_diff:.3%} > 0.05 п.п.")

        # NPV deviation from Excel
        excel_npv = excel_ref.get('npv_excel')
        if excel_npv is not None and 'npv' in kpi:
            npv_diff_pct = abs(kpi['npv'] - excel_npv) / abs(excel_npv) if excel_npv != 0 else 0
            if npv_diff_pct > 0.01:  # 1%
                warnings.append(f"npv_deviation: NPV differs from Excel by {npv_diff_pct:.1%} > 1%")

        # Revenue deviation from Excel
        excel_revenue = excel_ref.get('revenue_excel')
        if excel_revenue is not None and 'revenue_total' in aggregates:
            rev_diff_pct = abs(aggregates['revenue_total'] - excel_revenue) / abs(excel_revenue) if excel_revenue != 0 else 0
            if rev_diff_pct > 0.005:  # 0.5%
                warnings.append(f"revenue_deviation: Revenue differs from Excel by {rev_diff_pct:.1%} > 0.5%")

        # CAPEX deviation from Excel
        excel_capex = excel_ref.get('capex_excel')
        if excel_capex is not None and 'capex_total' in aggregates:
            capex_diff_pct = abs(aggregates['capex_total'] - excel_capex) / abs(excel_capex) if excel_capex != 0 else 0
            if capex_diff_pct > 0.005:  # 0.5%
                warnings.append(f"capex_deviation: CAPEX differs from Excel by {capex_diff_pct:.1%} > 0.5%")

    # 6. VAT carryover balance check
    if cashflow:
        # Check VAT balance across all periods
        total_vat_in = sum(row.get('vat_input', 0) for row in cashflow)
        total_vat_out = sum(row.get('vat_output', 0) for row in cashflow)
        total_vat_payable = sum(row.get('vat_payable', 0) for row in cashflow)
        final_vat_carry = cashflow[-1].get('vat_carry', 0) if cashflow else 0

        vat_balance_diff = abs(total_vat_in - (total_vat_out + total_vat_payable + final_vat_carry))
        if vat_balance_diff > 1e-6:
            warnings.append(f"vat_carry_mismatch: VAT balance error of {vat_balance_diff:.2f}")

    return warnings
