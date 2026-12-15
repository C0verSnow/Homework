"""Core hydraulic engineering cost estimation engine (水总[2024]323号)."""

from typing import Any, Dict, List, Tuple

from budget_data import (
    ALTITUDE_FACTORS,
    BUILDING_ITEMS,
    BUILDING_UNIT_QUOTAS,
    ELECTROMECH_ITEMS,
    INDIRECT_RATES,
    INSTALL_UNIT_QUOTAS,
    MACHINE_PARAMS,
    MATERIAL_BASE_PRICES,
    MATERIAL_PRICES,
    METAL_ITEMS,
    MIX_RATIOS,
    OTHER_DIRECT_RATE,
    PROFIT_RATE,
    SECTION10_ANNUAL_INVESTMENT,
    StudentConfig,
    TAX_RATE,
    TEMP_DIVERSION_ITEMS,
    WAGE_TABLE,
)


def compute_student_budget(student: StudentConfig) -> Dict[str, Any]:
    """Compute complete engineering budget for one student."""
    wages = WAGE_TABLE[student.wage_zone]
    labor_factor, mech_factor = get_altitude_factors(student.altitude_m)
    machine_rates = compute_machine_rates(wages)
    mix_prices = compute_concrete_mortar_prices()

    building_unit_prices = {
        k: compute_building_unit_price(
            idx, k, q, wages, labor_factor, mech_factor, machine_rates, mix_prices
        )
        for idx, (k, q) in enumerate(BUILDING_UNIT_QUOTAS.items(), 1)
    }
    install_unit_prices = compute_install_unit_prices(
        wages, labor_factor, mech_factor, machine_rates, mix_prices
    )

    building_rows, part1_total = _compute_part1_building(building_unit_prices)
    em_rows, part2_eq, part2_inst, part2_total = _compute_part2_electromech(install_unit_prices)
    metal_rows, part3_eq, part3_inst, part3_total = _compute_part3_metal()
    temp_rows, diversion_total, house_temp, other_temp, part4_total = _compute_part4_temp(
        part1_total, part2_inst, part3_inst
    )

    total_jianan = round(part1_total + part2_inst + part3_inst + part4_total, 2)
    total_equipment = round(part2_eq + part3_eq, 2)
    p1_to_p4 = round(part1_total + part2_total + part3_total + part4_total, 2)
    ind_rows, part5_total = _compute_part5_independent(total_jianan, total_equipment, p1_to_p4)

    p1_to_p5 = round(p1_to_p4 + part5_total, 2)
    basic_reserve = round(p1_to_p5 * 0.065, 2)
    static_total = round(p1_to_p5 + basic_reserve, 2)
    price_reserve, loan_interest, grand_total = _compute_dynamic_investment(static_total)

    return {
        "student": student,
        "wages": wages,
        "labor_factor": labor_factor,
        "mech_factor": mech_factor,
        "machine_rates": machine_rates,
        "mix_prices": mix_prices,
        "building_unit_prices": building_unit_prices,
        "install_unit_prices": install_unit_prices,
        "building_rows": building_rows,
        "part1_total": part1_total,
        "em_rows": em_rows,
        "part2_eq": part2_eq,
        "part2_inst": part2_inst,
        "part2_total": part2_total,
        "metal_rows": metal_rows,
        "part3_eq": part3_eq,
        "part3_inst": part3_inst,
        "part3_total": part3_total,
        "temp_rows": temp_rows,
        "diversion_total": diversion_total,
        "house_temp": house_temp,
        "other_temp": other_temp,
        "part4_total": part4_total,
        "total_jianan": total_jianan,
        "ind_rows": ind_rows,
        "part5_total": part5_total,
        "p1_to_p5": p1_to_p5,
        "basic_reserve": basic_reserve,
        "static_total": static_total,
        "price_reserve": price_reserve,
        "loan_interest": loan_interest,
        "grand_total": grand_total,
        "section9": compute_section9_materials(),
        "section10": compute_section10_independent(),
    }


def get_altitude_factors(altitude_m: int) -> Tuple[float, float]:
    """Return (labor_factor, machine_factor) for a given altitude."""
    for low, high, lf, mf in ALTITUDE_FACTORS:
        in_range = (0 <= altitude_m <= high) if low == 0 else (low < altitude_m <= high)
        if in_range:
            return lf, mf
    raise ValueError(f"Unsupported altitude: {altitude_m}")


def compute_machine_rates(wages: Dict[str, float]) -> Dict[str, Dict[str, Any]]:
    """Compute full rate, base rate (oil at base price), and rate diff for all machines."""
    rates: Dict[str, Dict[str, Any]] = {}
    diesel_budget = MATERIAL_PRICES["柴油"][1]
    diesel_base = min(diesel_budget, MATERIAL_BASE_PRICES["柴油"])
    gas_budget = MATERIAL_PRICES["汽油"][1]
    gas_base = min(gas_budget, MATERIAL_BASE_PRICES["汽油"])
    elec_price = MATERIAL_PRICES["电"][1]
    wind_price = MATERIAL_PRICES["风"][1]
    water_price = MATERIAL_PRICES["水"][1]
    op_wage = wages["中级工"]

    for name, spec in MACHINE_PARAMS.items():
        if spec.fixed is not None:
            fixed_val = round(spec.fixed, 2)
            rates[name] = {
                "定额编号": spec.code,
                "折旧费": fixed_val,
                "修理及替换设备费": 0.0,
                "安装拆卸费": 0.0,
                "一类费用": fixed_val,
                "二类费用": 0.0,
                "二类费用基价": 0.0,
                "台时费": fixed_val,
                "台时费基价": fixed_val,
                "台时费价差": 0.0,
                "人工工时": 0.0,
                "柴油用量": 0.0,
                "汽油用量": 0.0,
                "电用量": 0.0,
                "风用量": 0.0,
                "水用量": 0.0,
            }
            continue

        cat1 = round(spec.dep + spec.rep + spec.inst, 2)
        non_fuel = (
            spec.labor_h * op_wage
            + spec.elec * elec_price
            + spec.wind * wind_price
            + spec.water * water_price
        )
        cat2_budget = round(non_fuel + spec.diesel * diesel_budget + spec.gas * gas_budget, 2)
        # 编制工程单价时，二类费用中的汽油、柴油按表4-3材料基价计入机械使用费，差额入材料补差
        cat2_base = round(non_fuel + spec.diesel * diesel_base + spec.gas * gas_base, 2)
        full_rate = round(cat1 + cat2_budget, 2)
        base_rate = round(cat1 + cat2_base, 2)
        rates[name] = {
            "定额编号": spec.code,
            "折旧费": round(spec.dep, 2),
            "修理及替换设备费": round(spec.rep, 2),
            "安装拆卸费": round(spec.inst, 2),
            "一类费用": cat1,
            "二类费用": cat2_budget,
            "二类费用基价": cat2_base,
            "台时费": full_rate,
            "台时费基价": base_rate,
            "台时费价差": round(full_rate - base_rate, 2),
            "人工工时": spec.labor_h,
            "柴油用量": spec.diesel,
            "汽油用量": spec.gas,
            "电用量": spec.elec,
            "风用量": spec.wind,
            "水用量": spec.water,
        }
    return rates


def compute_concrete_mortar_prices() -> Dict[str, Dict[str, Any]]:
    """Compute unit budget price, base price, and price diff for C20, M7.5, M10."""
    results: Dict[str, Dict[str, Any]] = {}
    for mix_name, comps in MIX_RATIOS.items():
        budget_total = 0.0
        base_total = 0.0
        comp_rows = []
        for mat, qty in comps.items():
            m_unit, mat_budget = MATERIAL_PRICES[mat]
            mat_base = MATERIAL_BASE_PRICES.get(mat, mat_budget)
            eff_base = min(mat_budget, mat_base)
            b_amt = qty * mat_budget
            base_amt = qty * eff_base
            budget_total += b_amt
            base_total += base_amt
            comp_rows.append((
                mat,
                m_unit,
                round(qty, 4),
                round(mat_budget, 2),
                round(eff_base, 2),
                round(mat_budget - eff_base, 2),
            ))
        b_round = round(budget_total, 2)
        base_round = round(base_total, 2)
        results[mix_name] = {
            "预算价": b_round,
            "基价": base_round,
            "价差": round(b_round - base_round, 2),
            "明细": comp_rows,
        }
    return results


def _material_unit_prices(mat: str, mix_prices: Dict[str, Dict[str, Any]]) -> Tuple[str, float, float]:
    """Return (unit, effective_base_price, unit_price_diff) for a material."""
    if mat in mix_prices:
        mp = mix_prices[mat]
        return "m³", mp["基价"], mp["价差"]
    unit, budget_p = MATERIAL_PRICES[mat]
    base_p = MATERIAL_BASE_PRICES.get(mat, budget_p)
    eff_base = min(budget_p, base_p)
    return unit, eff_base, round(budget_p - eff_base, 2)


def _compute_quota_breakdown(
    code_label: str,
    name: str,
    cat: str,
    quota: dict,
    wages: Dict[str, float],
    labor_factor: float,
    mech_factor: float,
    machine_rates: Dict[str, Dict[str, Any]],
    mix_prices: Dict[str, Dict[str, Any]],
    indirect_on_labor: bool,
) -> Dict[str, Any]:
    """Compute standard 6-column unit price breakdown for building or installation quotas."""
    ind_rate = INDIRECT_RATES[cat]
    method = quota.get("method", "")

    if "fixed_basic_direct" in quota:
        basic_direct = round(quota["fixed_basic_direct"], 2)
        other_direct = round(basic_direct * OTHER_DIRECT_RATE, 2)
        direct = round(basic_direct + other_direct, 2)
        indirect = round(direct * ind_rate, 2)
        profit = round((direct + indirect) * PROFIT_RATE, 2)
        tax = round((direct + indirect + profit) * TAX_RATE, 2)
        total = round(direct + indirect + profit + tax, 2)
        return {
            "单价编号": code_label,
            "名称": name,
            "定额编号": quota["quota_code"],
            "单位": quota["unit"],
            "类别": cat,
            "施工方法": method,
            "人工费": 0.0,
            "材料费": 0.0,
            "机械使用费": 0.0,
            "基本直接费": basic_direct,
            "其他直接费": other_direct,
            "直接费": direct,
            "间接费": indirect,
            "利润": profit,
            "材料补差": 0.0,
            "税金": tax,
            "单价": total,
            "明细": {
                "fixed_basic_direct": basic_direct,
                "machine_names": [],
                "mat_diff_items": [],
                "other_direct_rate": OTHER_DIRECT_RATE,
                "indirect_rate": ind_rate,
                "indirect_on_labor": indirect_on_labor,
                "profit_rate": PROFIT_RATE,
                "tax_rate": TAX_RATE,
            },
        }

    div = quota.get("base_divisor", 1.0)
    labor_items = []
    for grade, hrs in quota["labor"].items():
        adj_hrs = round(hrs * labor_factor / div, 4)
        wage = wages[grade]
        cost = round(adj_hrs * wage, 2)
        labor_items.append((grade, adj_hrs, wage, cost))
    labor_cost = round(sum(c for _, _, _, c in labor_items), 2)

    material_items = []
    mat_diff_items = []
    total_diesel_qty = 0.0
    total_gas_qty = 0.0
    for mat, qty in quota["materials"].items():
        q_unit = round(qty / div, 4)
        m_unit, eff_base, unit_diff = _material_unit_prices(mat, mix_prices)
        eff_base_r = round(eff_base, 2)
        b = round(q_unit * eff_base_r, 2)
        material_items.append((mat, m_unit, q_unit, eff_base_r, b))
        if mat == "柴油":
            total_diesel_qty += q_unit
        elif mat == "汽油":
            total_gas_qty += q_unit
        elif unit_diff > 0:
            u_diff = round(unit_diff, 2)
            mat_diff_items.append((mat, m_unit, q_unit, u_diff, round(q_unit * u_diff, 2)))

    mat_base_cost = round(sum(b for _, _, _, _, b in material_items), 2)
    adj_mat_pct = quota.get("adj_mat_pct", 0.0)
    adj_mat_cost = round(mat_base_cost * adj_mat_pct, 2) if adj_mat_pct > 0 else 0.0
    other_mat_pct = quota.get("other_mat_pct", 0.0)
    other_mat_cost = round(mat_base_cost * other_mat_pct, 2) if other_mat_pct > 0 else 0.0

    machine_items = []
    machine_names = list(quota["machines"].keys())
    for m, hrs in quota["machines"].items():
        adj_hrs = round(hrs * mech_factor / div, 4)
        mr = machine_rates[m]
        m_base_rate = mr["台时费基价"]
        cost = round(adj_hrs * m_base_rate, 2)
        machine_items.append((m, "台时", adj_hrs, m_base_rate, cost))
        total_diesel_qty += adj_hrs * mr["柴油用量"]
        total_gas_qty += adj_hrs * mr["汽油用量"]

    mech_cost = round(sum(c for _, _, _, _, c in machine_items), 2)
    adj_mech_pct = quota.get("adj_mech_pct", 0.0)
    adj_mech_cost = round(mech_cost * adj_mech_pct, 2) if adj_mech_pct > 0 else 0.0
    other_mech_pct = quota.get("other_mech_pct", 0.0)
    other_mech_cost = round(mech_cost * other_mech_pct, 2) if other_mech_pct > 0 else 0.0
    total_mech_cost = round(mech_cost + adj_mech_cost + other_mech_cost, 2)

    minor_mat_pct = quota.get("minor_mat_pct", 0.0)
    minor_base = round(labor_cost + total_mech_cost, 2)
    minor_mat_cost = round(minor_base * minor_mat_pct, 2) if minor_mat_pct > 0 else 0.0
    total_mat_cost = round(mat_base_cost + adj_mat_cost + other_mat_cost + minor_mat_cost, 2)

    # 施工机械及定额直接消耗的柴油、汽油超出表4-3基价部分统一计入材料补差
    if total_diesel_qty > 0:
        dq = round(total_diesel_qty, 4)
        _, _, d_diff = _material_unit_prices("柴油", mix_prices)
        mat_diff_items.append(("柴油", "kg", dq, d_diff, round(dq * d_diff, 2)))
    if total_gas_qty > 0:
        gq = round(total_gas_qty, 4)
        _, _, g_diff = _material_unit_prices("汽油", mix_prices)
        mat_diff_items.append(("汽油", "kg", gq, g_diff, round(gq * g_diff, 2)))
    mat_diff = round(sum(d for _, _, _, _, d in mat_diff_items), 2)

    basic_direct = round(labor_cost + total_mat_cost + total_mech_cost, 2)
    other_direct = round(basic_direct * OTHER_DIRECT_RATE, 2)
    direct = round(basic_direct + other_direct, 2)
    ind_base = labor_cost if indirect_on_labor else direct
    indirect = round(ind_base * ind_rate, 2)
    profit = round((direct + indirect) * PROFIT_RATE, 2)
    tax = round((direct + indirect + profit + mat_diff) * TAX_RATE, 2)
    total = round(direct + indirect + profit + mat_diff + tax, 2)

    return {
        "单价编号": code_label,
        "名称": name,
        "定额编号": quota["quota_code"],
        "单位": quota["unit"],
        "类别": cat,
        "施工方法": method,
        "人工费": labor_cost,
        "材料费": total_mat_cost,
        "机械使用费": total_mech_cost,
        "基本直接费": basic_direct,
        "其他直接费": other_direct,
        "直接费": direct,
        "间接费": indirect,
        "利润": profit,
        "材料补差": mat_diff,
        "税金": tax,
        "单价": total,
        "明细": {
            "base_divisor": div,
            "machine_names": machine_names,
            "raw_labor_hrs": {grade: round(hrs / div, 6) for grade, hrs in quota["labor"].items()},
            "labor_items": labor_items,
            "material_items": material_items,
            "adj_mat": (adj_mat_pct, mat_base_cost, adj_mat_cost) if adj_mat_pct > 0 else None,
            "other_mat": (other_mat_pct, mat_base_cost, other_mat_cost) if other_mat_pct > 0 else None,
            "minor_mat": (minor_mat_pct, minor_base, minor_mat_cost) if minor_mat_pct > 0 else None,
            "raw_machine_hrs": {m: round(hrs / div, 6) for m, hrs in quota["machines"].items()},
            "machine_items": machine_items,
            "adj_mech": (adj_mech_pct, mech_cost, adj_mech_cost) if adj_mech_pct > 0 else None,
            "other_mech": (other_mech_pct, mech_cost, other_mech_cost) if other_mech_pct > 0 else None,
            "mat_diff_items": mat_diff_items,
            "other_direct_rate": OTHER_DIRECT_RATE,
            "indirect_rate": ind_rate,
            "indirect_on_labor": indirect_on_labor,
            "profit_rate": PROFIT_RATE,
            "tax_rate": TAX_RATE,
        },
    }


def compute_building_unit_price(
    idx: int,
    name: str,
    quota: dict,
    wages: Dict[str, float],
    labor_factor: float,
    mech_factor: float,
    machine_rates: Dict[str, Dict[str, Any]],
    mix_prices: Dict[str, Dict[str, Any]],
) -> Dict[str, Any]:
    """Compute full building engineering unit price breakdown."""
    return _compute_quota_breakdown(
        code_label=f"建-{idx:02d}",
        name=name,
        cat=quota["category"],
        quota=quota,
        wages=wages,
        labor_factor=labor_factor,
        mech_factor=mech_factor,
        machine_rates=machine_rates,
        mix_prices=mix_prices,
        indirect_on_labor=False,
    )


def compute_install_unit_prices(
    wages: Dict[str, float],
    labor_factor: float,
    mech_factor: float,
    machine_rates: Dict[str, Dict[str, Any]],
    mix_prices: Dict[str, Dict[str, Any]],
) -> Dict[str, Dict[str, Any]]:
    """Compute installation unit prices (physical-quantity and rate-based)."""
    results: Dict[str, Dict[str, Any]] = {}
    ind_rate = INDIRECT_RATES["安装工程"]

    for idx, (name, q) in enumerate(INSTALL_UNIT_QUOTAS.items(), 1):
        results[name] = _compute_quota_breakdown(
            code_label=f"安-{idx:02d}",
            name=name,
            cat="安装工程",
            quota=q,
            wages=wages,
            labor_factor=labor_factor,
            mech_factor=mech_factor,
            machine_rates=machine_rates,
            mix_prices=mix_prices,
            indirect_on_labor=True,
        )

    # 费率形式: 发电电压设备 >10.5kV (07003): 人工3.7%, 材料2.0%, 机械1.1%, 装置性材料2.7%
    eq_origin = 2500000.0
    l_pct = 0.037 * labor_factor
    m_pct = 0.020
    mc_pct = 0.011 * mech_factor
    dev_mat_pct = 0.027
    labor_cost = round(eq_origin * l_pct, 2)
    install_mat_cost = round(eq_origin * m_pct, 2)
    dev_mat_cost = round(eq_origin * dev_mat_pct, 2)
    mat_cost = round(install_mat_cost + dev_mat_cost, 2)
    mech_cost = round(eq_origin * mc_pct, 2)
    basic_direct = round(labor_cost + mat_cost + mech_cost, 2)
    other_direct = round(basic_direct * OTHER_DIRECT_RATE, 2)
    direct = round(basic_direct + other_direct, 2)
    indirect = round(labor_cost * ind_rate, 2)
    profit = round((direct + indirect) * PROFIT_RATE, 2)
    tax = round((direct + indirect + profit) * TAX_RATE, 2)
    total = round(direct + indirect + profit + tax, 2)

    results["发电电压设备_费率法"] = {
        "单价编号": f"安-{len(results) + 1:02d}",
        "名称": "发电电压设备 (15kV, 费率法)",
        "定额编号": "07003",
        "单位": "相",
        "类别": "安装工程",
        "施工方法": "开关站15kV发电电压设备安装（出厂价250万元/相，按设备费费率法编制）",
        "人工费": labor_cost,
        "材料费": mat_cost,
        "机械使用费": mech_cost,
        "基本直接费": basic_direct,
        "其他直接费": other_direct,
        "直接费": direct,
        "间接费": indirect,
        "利润": profit,
        "材料补差": 0.0,
        "税金": tax,
        "单价": total,
        "综合费率": round(total / eq_origin * 100, 2),
        "明细": {
            "rate_based_origin": eq_origin,
            "labor_pct": l_pct,
            "install_mat_pct": m_pct,
            "install_mat_cost": install_mat_cost,
            "dev_mat_pct": dev_mat_pct,
            "dev_mat_cost": dev_mat_cost,
            "mech_pct": mc_pct,
            "machine_names": [],
            "mat_diff_items": [],
            "other_direct_rate": OTHER_DIRECT_RATE,
            "indirect_rate": ind_rate,
            "indirect_on_labor": True,
            "profit_rate": PROFIT_RATE,
            "tax_rate": TAX_RATE,
        },
    }
    return results


def _scale_quota_price(raw_up: float, quota_unit: str, item_unit: str) -> Tuple[float, bool]:
    """Scale 100-unit quota price (e.g. 100m³, 100m², 100m, 100根, 100m/单相) to 1-unit schedule price."""
    if quota_unit == f"100{item_unit}":
        return round(raw_up / 100.0, 2), True
    return raw_up, False


def _compute_part1_building(building_unit_prices: Dict[str, Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], float]:
    building_rows = []
    part1_total = 0.0
    for section, name, unit, qty, fixed_up, quota_key, fixed_tot in BUILDING_ITEMS:
        remark = ""
        if fixed_tot is not None:
            tot = fixed_tot
            up = None
        else:
            if fixed_up is not None:
                up = fixed_up
            else:
                q_price = building_unit_prices[quota_key]
                up, scaled = _scale_quota_price(q_price["单价"], q_price["单位"], unit)
                remark = f"{q_price['单价编号']}（{q_price['单位']}折算）" if scaled else q_price["单价编号"]
            tot = round(qty * up / 10000.0, 2)
        part1_total += tot
        building_rows.append({
            "部分": section,
            "名称": name,
            "单位": unit,
            "数量": qty,
            "单价(元)": up,
            "合计(万元)": round(tot, 2),
            "备注": remark,
        })
    return building_rows, round(part1_total, 2)


def _compute_part2_electromech(
    install_unit_prices: Dict[str, Dict[str, Any]],
) -> Tuple[List[Dict[str, Any]], float, float, float]:
    em_rows = []
    part2_eq = 0.0
    part2_inst = 0.0
    for section, name, unit, qty, eq_up, fixed_inst_up, quota_key in ELECTROMECH_ITEMS:
        remark = ""
        if fixed_inst_up is not None:
            inst_up = fixed_inst_up
        else:
            q_price = install_unit_prices[quota_key]
            inst_up, scaled = _scale_quota_price(q_price["单价"], q_price["单位"], unit)
            remark = f"{q_price['单价编号']}（{q_price['单位']}折算）" if scaled else q_price["单价编号"]
        eq_tot = round(qty * eq_up / 10000.0, 2)
        inst_tot = round(qty * inst_up / 10000.0, 2)
        part2_eq += eq_tot
        part2_inst += inst_tot
        em_rows.append({
            "部分": section,
            "名称": name,
            "单位": unit,
            "数量": qty,
            "设备单价(元)": eq_up,
            "安装单价(元)": inst_up,
            "设备费(万元)": eq_tot,
            "安装费(万元)": inst_tot,
            "备注": remark,
        })
    part2_eq = round(part2_eq, 2)
    part2_inst = round(part2_inst, 2)
    return em_rows, part2_eq, part2_inst, round(part2_eq + part2_inst, 2)


def _compute_part3_metal() -> Tuple[List[Dict[str, Any]], float, float, float]:
    metal_rows = []
    part3_eq = 0.0
    part3_inst = 0.0
    for section, name, unit, qty, eq_up, inst_up in METAL_ITEMS:
        eq_tot = round(qty * eq_up / 10000.0, 2)
        inst_tot = round(qty * inst_up / 10000.0, 2)
        part3_eq += eq_tot
        part3_inst += inst_tot
        metal_rows.append({
            "部分": section,
            "名称": name,
            "单位": unit,
            "数量": qty,
            "设备单价(元)": eq_up,
            "安装单价(元)": inst_up,
            "设备费(万元)": eq_tot,
            "安装费(万元)": inst_tot,
        })
    part3_eq = round(part3_eq, 2)
    part3_inst = round(part3_inst, 2)
    return metal_rows, part3_eq, part3_inst, round(part3_eq + part3_inst, 2)


def _compute_part4_temp(
    part1_total: float, part2_inst: float, part3_inst: float
) -> Tuple[List[Dict[str, Any]], float, float, float, float]:
    temp_rows = []
    diversion_total = 0.0
    for name, unit, qty, up in TEMP_DIVERSION_ITEMS:
        tot = round(qty * up / 10000.0, 2)
        diversion_total += tot
        temp_rows.append({"名称": name, "单位": unit, "数量": qty, "单价(元)": up, "合计(万元)": tot})
    diversion_total = round(diversion_total, 2)
    traffic_temp = 6.00
    power_temp = 5.00
    house_temp = round(175 * 10000.0 / 10000.0, 2)
    base_jianan_before_other_temp = (
        part1_total + part2_inst + part3_inst + diversion_total + traffic_temp + power_temp + house_temp
    )
    other_temp = round(base_jianan_before_other_temp * 0.045, 2)
    part4_total = round(diversion_total + traffic_temp + power_temp + house_temp + other_temp, 2)
    return temp_rows, diversion_total, house_temp, other_temp, part4_total


def compute_management_fee(jianan_wanyuan: float) -> float:
    """表4-11 枢纽工程建设管理费超额累进计算 (万元)."""
    if jianan_wanyuan <= 50000:
        return jianan_wanyuan * 0.045
    if jianan_wanyuan <= 100000:
        return jianan_wanyuan * 0.035 + 500.0
    if jianan_wanyuan <= 200000:
        return jianan_wanyuan * 0.025 + 1500.0
    if jianan_wanyuan <= 500000:
        return jianan_wanyuan * 0.018 + 2900.0
    return jianan_wanyuan * 0.006 + 8900.0


def _compute_part5_independent(
    total_jianan: float, total_equipment: float, p1_to_p4: float
) -> Tuple[List[Tuple[str, str, float, str]], float]:
    # 备品备件基数: 同容量同型号机组超过一台时只计一台设备费
    spare_parts_eq_base = round(total_equipment - 2 * (750.0 + 80.0 + 800.0 + 28.0), 2)
    mgmt_fee = round(compute_management_fee(total_jianan), 2)
    trial_run_fee = 24.00
    early_entry_fee = round(total_jianan * 0.0035, 2)
    training_fee = round(total_jianan * 0.0055, 2)
    mgmt_tools_fee = round(total_jianan * 0.0004, 2)
    spare_parts_fee = round(spare_parts_eq_base * 0.004, 2)
    tools_fee = round(total_equipment * 0.001, 2)
    prep_total = round(early_entry_fee + training_fee + mgmt_tools_fee + spare_parts_fee + tools_fee, 2)

    research_fee = round(total_jianan * 0.007, 2)
    survey_design_fee = 330.00
    sci_design_total = round(research_fee + survey_design_fee, 2)

    # 工程保险费基数为不含独立费用的工程部分投资合计(0.45%~0.50%取中值0.475%)；
    # 工程建设监理费按指导书规定取一至五部分不含监理费之和的2.5%
    insurance_fee = round(p1_to_p4 * 0.00475, 2)
    supervision_base = round(p1_to_p4 + mgmt_fee + trial_run_fee + prep_total + sci_design_total + insurance_fee, 2)
    supervision_fee = round(supervision_base * 0.025, 2)
    part5_total = round(
        mgmt_fee + supervision_fee + trial_run_fee + prep_total + sci_design_total + insurance_fee, 2
    )

    ind_rows = [
        ("一", "建设管理费", mgmt_fee, "按表4-11建安工程费超额累进"),
        ("二", "工程建设监理费", supervision_fee, "一至五部分(不含监理费)×2.5%"),
        ("三", "联合试运转费", trial_run_fee, "单机20MW水电机组8万元/台×3台"),
        ("四", "生产准备费", prep_total, "1~5项小计"),
        ("1", "生产及管理单位提前进厂费", early_entry_fee, "建安工程费×0.35%"),
        ("2", "生产职工培训费", training_fee, "建安工程费×0.55%(取上限)"),
        ("3", "管理用具购置费", mgmt_tools_fee, "建安工程费×0.04%"),
        ("4", "备品备件购置费", spare_parts_fee, "计费设备费×0.40%(同型机组计1台)"),
        ("5", "工器具及生产家具购置费", tools_fee, "全部设备费×0.10%"),
        ("五", "科研勘测设计费", sci_design_total, "1~2项小计"),
        ("1", "工程科学研究试验费", research_fee, "建安工程费×0.70%"),
        ("2", "工程勘测设计费", survey_design_fee, "指导书指定330万元"),
        ("六", "其他", insurance_fee, "1~2项小计"),
        ("1", "工程保险费", insurance_fee, "一至四部分投资合计×0.475%"),
        ("2", "其他税费", 0.0, ""),
    ]
    return ind_rows, part5_total


def _compute_dynamic_investment(static_total: float) -> Tuple[float, float, float]:
    half_s = static_total / 2.0
    p_idx = 0.065
    price_reserve = round(half_s * ((1 + p_idx) ** 1 - 1) + half_s * ((1 + p_idx) ** 2 - 1), 2)
    y1_loan = (half_s + half_s * ((1 + p_idx) - 1)) * 0.70
    y1_int = 0.5 * y1_loan * 0.0616
    y2_loan = (half_s + half_s * ((1 + p_idx) ** 2 - 1)) * 0.70
    y2_int = (y1_loan + y1_int + 0.5 * y2_loan) * 0.0616
    loan_interest = round(y1_int + y2_int, 2)
    grand_total = round(static_total + price_reserve + loan_interest, 2)
    return price_reserve, loan_interest, grand_total


def compute_section9_materials() -> Dict[str, float]:
    """第九题: 2376m³ 浆砌块石挡土墙(M7.5砂浆, 定额030018) 砂子与水泥用量分析."""
    vol = 2376.0
    mortar_per_100 = 34.4  # 三-6 浆砌块石挡土墙(030018): 34.4 m³砂浆/100m³砌体
    mortar_total = vol * mortar_per_100 / 100.0
    m75 = MIX_RATIOS["M7.5砌筑砂浆"]
    sand_m3 = mortar_total * m75["中砂"]
    cement_t = mortar_total * m75["水泥32.5"]
    return {
        "砌体工程量(m³)": vol,
        "每100m³砌体砂浆定额(m³)": mortar_per_100,
        "砂浆总用量(m³)": round(mortar_total, 2),
        "中砂用量(m³)": round(sand_m3, 2),
        "水泥32.5用量(t)": round(cement_t, 2),
    }


def compute_section10_independent() -> Dict[str, Any]:
    """第十题: 独立题目预备费及建设期融资利息计算 (万元)."""
    years = 3
    basic_reserve_rate = 0.05
    price_index = 0.06
    loan_ratio = 0.50
    interest_rate = 0.0628

    annual_basic = [
        sum(SECTION10_ANNUAL_INVESTMENT[k][y] for k in SECTION10_ANNUAL_INVESTMENT)
        for y in range(years)
    ]
    total_basic = sum(annual_basic)
    basic_reserve = [round(b * basic_reserve_rate, 2) for b in annual_basic]
    total_basic_reserve = round(sum(basic_reserve), 2)

    annual_static = [annual_basic[y] + basic_reserve[y] for y in range(years)]
    price_reserve = [
        round(annual_static[y] * ((1 + price_index) ** (y + 1) - 1), 2)
        for y in range(years)
    ]
    total_price_reserve = round(sum(price_reserve), 2)

    annual_interest = []
    cum_principal_interest = 0.0
    for y in range(years):
        fn_total = annual_static[y] + price_reserve[y]
        loan_n = fn_total * loan_ratio
        interest_n = round((cum_principal_interest + 0.5 * loan_n) * interest_rate, 2)
        annual_interest.append(interest_n)
        cum_principal_interest += loan_n + interest_n

    total_interest = round(sum(annual_interest), 2)
    grand_total = round(total_basic + total_basic_reserve + total_price_reserve + total_interest, 2)
    return {
        "分年度基本费用": [round(x, 2) for x in annual_basic],
        "基本费用合计": round(total_basic, 2),
        "分年度基本预备费": basic_reserve,
        "基本预备费合计": total_basic_reserve,
        "分年度价差预备费": price_reserve,
        "价差预备费合计": total_price_reserve,
        "分年度建设期融资利息": annual_interest,
        "建设期融资利息合计": total_interest,
        "总投资": grand_total,
    }
