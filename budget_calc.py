"""Core hydraulic engineering cost estimation engine (水总[2024]323号)."""

from typing import Dict, Any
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


def get_altitude_factors(altitude_m: int) -> tuple[float, float]:
    """Return (labor_factor, machine_factor) for a given altitude."""
    for low, high, lf, mf in ALTITUDE_FACTORS:
        if low <= altitude_m <= high:
            return lf, mf
    raise ValueError(f"Unsupported altitude: {altitude_m}")


def compute_machine_rates(wages: Dict[str, float]) -> Dict[str, Dict[str, float]]:
    """Compute hourly rates (元/台时) for all construction machines."""
    rates: Dict[str, Dict[str, float]] = {}
    diesel_price = MATERIAL_PRICES["柴油"][1]
    gas_price = MATERIAL_PRICES["汽油"][1]
    elec_price = MATERIAL_PRICES["电"][1]
    wind_price = MATERIAL_PRICES["风"][1]
    water_price = MATERIAL_PRICES["水"][1]
    op_wage = wages["中级工"]

    for name, (cat1, labor_h, diesel, gas, elec, wind, water, fixed) in MACHINE_PARAMS.items():
        if fixed is not None:
            rates[name] = {
                "一类费用": fixed,
                "二类费用": 0.0,
                "台时费": fixed,
                "柴油用量": 0.0,
                "汽油用量": 0.0,
            }
            continue
        cat2 = (
            labor_h * op_wage
            + diesel * diesel_price
            + gas * gas_price
            + elec * elec_price
            + wind * wind_price
            + water * water_price
        )
        rates[name] = {
            "一类费用": round(cat1, 2),
            "二类费用": round(cat2, 2),
            "台时费": round(cat1 + cat2, 2),
            "柴油用量": diesel,
            "汽油用量": gas,
        }
    return rates


def compute_concrete_mortar_prices() -> Dict[str, Dict[str, float]]:
    """Compute unit budget price, base price, and price diff for C20, M7.5, M10."""
    results: Dict[str, Dict[str, float]] = {}
    for mix_name, comps in MIX_RATIOS.items():
        budget_total = 0.0
        base_total = 0.0
        for mat, qty in comps.items():
            mat_budget = MATERIAL_PRICES[mat][1]
            # 水泥价格表中为元/t, 配合比单位已换算为t/m³
            mat_base = MATERIAL_BASE_PRICES.get(mat, mat_budget)
            # 若预算价高于基价，按基价计入基本直接费，差额入补差
            eff_base = min(mat_budget, mat_base)
            budget_total += qty * mat_budget
            base_total += qty * eff_base
        results[mix_name] = {
            "预算价": round(budget_total, 2),
            "基价": round(base_total, 2),
            "价差": round(budget_total - base_total, 2),
        }
    return results


def _material_unit_prices(mat: str, mix_prices: Dict[str, Dict[str, float]]) -> tuple[str, float, float]:
    """Return (unit, effective_base_price, unit_price_diff) for a material."""
    if mat in mix_prices:
        mp = mix_prices[mat]
        return "m³", mp["基价"], mp["价差"]
    unit, budget_p = MATERIAL_PRICES[mat]
    base_p = MATERIAL_BASE_PRICES.get(mat, budget_p)
    eff_base = min(budget_p, base_p)
    return unit, eff_base, budget_p - eff_base


def _material_cost_and_diff(mat: str, qty: float, mix_prices: Dict[str, Dict[str, float]]) -> tuple[float, float]:
    """Return (base_material_cost, material_price_diff) for a material quantity."""
    _, eff_base, unit_diff = _material_unit_prices(mat, mix_prices)
    return qty * eff_base, qty * unit_diff


def compute_building_unit_price(
    name: str,
    quota: dict,
    wages: Dict[str, float],
    labor_factor: float,
    mech_factor: float,
    machine_rates: Dict[str, Dict[str, float]],
    mix_prices: Dict[str, Dict[str, float]],
) -> Dict[str, Any]:
    """Compute full building engineering unit price breakdown."""
    cat = quota["category"]
    ind_rate = INDIRECT_RATES[cat]

    if "fixed_basic_direct" in quota:
        basic_direct = quota["fixed_basic_direct"]
        other_direct = basic_direct * OTHER_DIRECT_RATE
        direct = basic_direct + other_direct
        indirect = direct * ind_rate
        profit = (direct + indirect) * PROFIT_RATE
        tax = (direct + indirect + profit) * TAX_RATE
        total = direct + indirect + profit + tax
        return {
            "名称": name,
            "定额编号": quota["quota_code"],
            "单位": quota["unit"],
            "类别": cat,
            "人工费": 0.0,
            "材料费": 0.0,
            "机械使用费": 0.0,
            "基本直接费": round(basic_direct, 2),
            "其他直接费": round(other_direct, 2),
            "直接费": round(direct, 2),
            "间接费": round(indirect, 2),
            "利润": round(profit, 2),
            "材料补差": 0.0,
            "税金": round(tax, 2),
            "单价": round(total, 2),
            "明细": {
                "fixed_basic_direct": round(basic_direct, 2),
                "other_direct_rate": OTHER_DIRECT_RATE,
                "indirect_rate": ind_rate,
                "profit_rate": PROFIT_RATE,
                "tax_rate": TAX_RATE,
            },
        }

    div = quota["base_divisor"]
    # 1. 人工费 (乘高海拔人工调整系数)
    labor_items = []
    labor_cost = 0.0
    for grade, hrs in quota["labor"].items():
        adj_hrs = hrs * labor_factor / div
        wage = wages[grade]
        cost = adj_hrs * wage
        labor_cost += cost
        labor_items.append((grade, round(adj_hrs, 4), wage, round(cost, 2)))

    # 2. 材料费 & 材料补差
    mat_base_cost = 0.0
    mat_diff = 0.0
    material_items = []
    mat_diff_items = []
    for mat, qty in quota["materials"].items():
        q_unit = qty / div
        m_unit, eff_base, unit_diff = _material_unit_prices(mat, mix_prices)
        b = q_unit * eff_base
        d = q_unit * unit_diff
        mat_base_cost += b
        mat_diff += d
        material_items.append((mat, m_unit, round(q_unit, 4), round(eff_base, 2), round(b, 2)))
        if d > 0:
            mat_diff_items.append((mat, m_unit, round(q_unit, 4), round(unit_diff, 2), round(d, 2)))

    other_mat_pct = quota.get("other_mat_pct", 0.0)
    other_mat_cost = mat_base_cost * other_mat_pct
    # 3. 机械使用费 (乘高海拔机械调整系数)
    machine_items = []
    mech_cost = 0.0
    for m, hrs in quota["machines"].items():
        adj_hrs = hrs * mech_factor / div
        m_rate = machine_rates[m]["台时费"]
        cost = adj_hrs * m_rate
        mech_cost += cost
        machine_items.append((m, "台时", round(adj_hrs, 4), m_rate, round(cost, 2)))

    other_mech_pct = quota.get("other_mech_pct", 0.0)
    other_mech_cost = mech_cost * other_mech_pct
    total_mech_cost = mech_cost + other_mech_cost

    minor_mat_pct = quota.get("minor_mat_pct", 0.0)
    minor_mat_cost = (labor_cost + total_mech_cost) * minor_mat_pct
    total_mat_cost = mat_base_cost + other_mat_cost + minor_mat_cost

    basic_direct = labor_cost + total_mat_cost + total_mech_cost
    other_direct = basic_direct * OTHER_DIRECT_RATE
    direct = basic_direct + other_direct
    indirect = direct * ind_rate
    profit = (direct + indirect) * PROFIT_RATE
    tax = (direct + indirect + profit + mat_diff) * TAX_RATE
    total = direct + indirect + profit + mat_diff + tax

    return {
        "名称": name,
        "定额编号": quota["quota_code"],
        "单位": quota["unit"],
        "类别": cat,
        "人工费": round(labor_cost, 2),
        "材料费": round(total_mat_cost, 2),
        "机械使用费": round(total_mech_cost, 2),
        "基本直接费": round(basic_direct, 2),
        "其他直接费": round(other_direct, 2),
        "直接费": round(direct, 2),
        "间接费": round(indirect, 2),
        "利润": round(profit, 2),
        "材料补差": round(mat_diff, 2),
        "税金": round(tax, 2),
        "单价": round(total, 2),
        "明细": {
            "base_divisor": div,
            "labor_items": labor_items,
            "material_items": material_items,
            "other_mat": (other_mat_pct, round(mat_base_cost, 2), round(other_mat_cost, 2)) if other_mat_pct > 0 else None,
            "minor_mat": (minor_mat_pct, round(labor_cost + total_mech_cost, 2), round(minor_mat_cost, 2)) if minor_mat_pct > 0 else None,
            "machine_items": machine_items,
            "other_mech": (other_mech_pct, round(mech_cost, 2), round(other_mech_cost, 2)) if other_mech_pct > 0 else None,
            "mat_diff_items": mat_diff_items,
            "other_direct_rate": OTHER_DIRECT_RATE,
            "indirect_rate": ind_rate,
            "profit_rate": PROFIT_RATE,
            "tax_rate": TAX_RATE,
        },
    }


def compute_install_unit_prices(
    wages: Dict[str, float],
    labor_factor: float,
    mech_factor: float,
    machine_rates: Dict[str, Dict[str, float]],
    mix_prices: Dict[str, Dict[str, float]],
) -> Dict[str, Dict[str, Any]]:
    """Compute installation unit prices (physical-quantity and rate-based)."""
    results: Dict[str, Dict[str, Any]] = {}
    ind_rate = INDIRECT_RATES["安装工程"]  # 70% of labor

    for name, q in INSTALL_UNIT_QUOTAS.items():
        div = q["base_divisor"]
        labor_cost = sum(
            (hrs * labor_factor / div) * wages[grade]
            for grade, hrs in q["labor"].items()
        )
        mat_base_cost = 0.0
        mat_diff = 0.0
        for mat, qty in q["materials"].items():
            b, d = _material_cost_and_diff(mat, qty / div, mix_prices)
            mat_base_cost += b
            mat_diff += d
        adj_mat = mat_base_cost * q.get("adj_mat_pct", 0.0)
        other_mat = mat_base_cost * q.get("other_mat_pct", 0.0)
        total_mat = mat_base_cost + adj_mat + other_mat

        mech_cost = sum(
            (hrs * mech_factor / div) * machine_rates[m]["台时费"]
            for m, hrs in q["machines"].items()
        )
        adj_mech = mech_cost * q.get("adj_mech_pct", 0.0)
        other_mech = mech_cost * q.get("other_mech_pct", 0.0)
        total_mech = mech_cost + adj_mech + other_mech

        basic_direct = labor_cost + total_mat + total_mech
        other_direct = basic_direct * OTHER_DIRECT_RATE
        direct = basic_direct + other_direct
        indirect = labor_cost * ind_rate
        profit = (direct + indirect) * PROFIT_RATE
        tax = (direct + indirect + profit + mat_diff) * TAX_RATE
        total = direct + indirect + profit + mat_diff + tax

        results[name] = {
            "名称": name,
            "定额编号": q["quota_code"],
            "单位": q["unit"],
            "人工费": round(labor_cost, 2),
            "材料费": round(total_mat, 2),
            "机械使用费": round(total_mech, 2),
            "基本直接费": round(basic_direct, 2),
            "其他直接费": round(other_direct, 2),
            "直接费": round(direct, 2),
            "间接费": round(indirect, 2),
            "利润": round(profit, 2),
            "材料补差": round(mat_diff, 2),
            "税金": round(tax, 2),
            "单价": round(total, 2),
        }

    # 费率形式: 发电电压设备 >10.5kV (07003): 人工3.7%, 材料2.0%, 机械1.1%, 装置性材料2.7%
    # 随海拔调整人工与机械费率
    eq_origin = 2500000.0
    l_pct = 0.037 * labor_factor
    m_pct = 0.020
    mc_pct = 0.011 * mech_factor
    dev_mat_pct = 0.027
    basic_d_pct = l_pct + m_pct + mc_pct + dev_mat_pct
    other_d_pct = basic_d_pct * OTHER_DIRECT_RATE
    direct_pct = basic_d_pct + other_d_pct
    indirect_pct = l_pct * ind_rate
    profit_pct = (direct_pct + indirect_pct) * PROFIT_RATE
    tax_pct = (direct_pct + indirect_pct + profit_pct) * TAX_RATE
    total_pct = direct_pct + indirect_pct + profit_pct + tax_pct
    results["发电电压设备_费率法"] = {
        "名称": "发电电压设备 (15kV, 费率法)",
        "定额编号": "07003",
        "单位": "相",
        "人工费": round(eq_origin * l_pct, 2),
        "材料费": round(eq_origin * (m_pct + dev_mat_pct), 2),
        "机械使用费": round(eq_origin * mc_pct, 2),
        "基本直接费": round(eq_origin * basic_d_pct, 2),
        "其他直接费": round(eq_origin * other_d_pct, 2),
        "直接费": round(eq_origin * direct_pct, 2),
        "间接费": round(eq_origin * indirect_pct, 2),
        "利润": round(eq_origin * profit_pct, 2),
        "材料补差": 0.0,
        "税金": round(eq_origin * tax_pct, 2),
        "单价": round(eq_origin * total_pct, 2),
        "综合费率": round(total_pct * 100, 2),
    }
    return results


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


def compute_section9_materials() -> Dict[str, float]:
    """第九题: 2376m³ 浆砌块石挡土墙(M7.5砂浆) 砂子与水泥用量分析."""
    # 三-6 浆砌块石挡土墙定额中 100m³ 砌体消耗 M7.5 砂浆约 36.1 m³ (与浆砌卵石挡土墙 030024 一致)
    vol = 2376.0
    mortar_per_100 = 36.1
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

    # 静态投资(含基本预备费)作为价差预备费与融资利息计算基数
    annual_static = [annual_basic[y] + basic_reserve[y] for y in range(years)]
    price_reserve = [
        round(annual_static[y] * ((1 + price_index) ** (y + 1) - 1), 2)
        for y in range(years)
    ]
    total_price_reserve = round(sum(price_reserve), 2)

    # 建设期融资利息: S_n = (累计至上年本息和 + 当年贷款/2) * i
    annual_interest = []
    cum_principal_interest = 0.0
    for y in range(years):
        fn_total = annual_static[y] + price_reserve[y]
        loan_n = fn_total * loan_ratio
        interest_n = (cum_principal_interest + 0.5 * loan_n) * interest_rate
        interest_n = round(interest_n, 2)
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


def compute_student_budget(student: StudentConfig) -> Dict[str, Any]:
    """Compute complete engineering budget for one student."""
    wages = WAGE_TABLE[student.wage_zone]
    labor_factor, mech_factor = get_altitude_factors(student.altitude_m)
    machine_rates = compute_machine_rates(wages)
    mix_prices = compute_concrete_mortar_prices()

    building_unit_prices = {
        k: compute_building_unit_price(
            k, q, wages, labor_factor, mech_factor, machine_rates, mix_prices
        )
        for k, q in BUILDING_UNIT_QUOTAS.items()
    }
    install_unit_prices = compute_install_unit_prices(
        wages, labor_factor, mech_factor, machine_rates, mix_prices
    )

    # 表2 建筑工程概算表
    building_rows = []
    part1_total = 0.0
    for section, name, unit, qty, fixed_up, quota_key, fixed_tot in BUILDING_ITEMS:
        if fixed_tot is not None:
            tot = fixed_tot
            up = None
        else:
            if fixed_up is not None:
                up = fixed_up
            else:
                q_price = building_unit_prices[quota_key]
                raw_up = q_price["单价"]
                # 定额单价按 100m³ 编制而概算工程量按 m³ 计量时，折算为 元/m³
                up = round(raw_up / 100.0, 2) if (q_price["单位"] == "100m³" and unit == "m³") else raw_up
            tot = round(qty * up / 10000.0, 2)
        part1_total += tot
        building_rows.append({
            "部分": section,
            "名称": name,
            "单位": unit,
            "数量": qty,
            "单价(元)": up,
            "合计(万元)": round(tot, 2),
        })
    part1_total = round(part1_total, 2)

    # 表3 机电设备及安装工程
    em_rows = []
    part2_eq = 0.0
    part2_inst = 0.0
    for section, name, unit, qty, eq_up, fixed_inst_up, quota_key in ELECTROMECH_ITEMS:
        inst_up = (
            fixed_inst_up
            if fixed_inst_up is not None
            else install_unit_prices[quota_key]["单价"]
        )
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
        })
    part2_eq = round(part2_eq, 2)
    part2_inst = round(part2_inst, 2)
    part2_total = round(part2_eq + part2_inst, 2)

    # 表4 金属结构设备及安装工程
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
    part3_total = round(part3_eq + part3_inst, 2)

    # 表5 施工临时工程
    temp_rows = []
    diversion_total = 0.0
    for name, unit, qty, up in TEMP_DIVERSION_ITEMS:
        tot = round(qty * up / 10000.0, 2)
        diversion_total += tot
        temp_rows.append({"名称": name, "单位": unit, "数量": qty, "单价(元)": up, "合计(万元)": tot})
    traffic_temp = 6.00
    power_temp = 5.00
    house_temp = round(175 * 10000.0 / 10000.0, 2)  # 175.00 万元
    # 其他施工临时工程: 枢纽工程大(1)型 4.5% (基数为一至四部分建安工作量不含其他施工临时工程)
    base_jianan_before_other_temp = part1_total + part2_inst + part3_inst + diversion_total + traffic_temp + power_temp + house_temp
    other_temp = round(base_jianan_before_other_temp * 0.045, 2)
    part4_total = round(diversion_total + traffic_temp + power_temp + house_temp + other_temp, 2)

    # 全部建安工程费 (一至四部分建筑及安装费用之和)
    total_jianan = round(part1_total + part2_inst + part3_inst + part4_total, 2)
    total_equipment = round(part2_eq + part3_eq, 2)
    # 备品备件基数: 同容量同型号机组超过一台时只计一台设备费 (水轮机250万*3->750万, 发电机800万, 主阀28万*3->84万等)
    spare_parts_eq_base = round(total_equipment - 2 * (750.0 + 80.0 + 800.0 + 28.0), 2)

    # 表6 独立费用
    mgmt_fee = round(compute_management_fee(total_jianan), 2)
    trial_run_fee = 24.00  # 3台 * 8万元/台 (单机20MW <= 20MW)
    early_entry_fee = round(total_jianan * 0.0035, 2)
    training_fee = round(total_jianan * 0.0055, 2)  # 上限0.55%
    mgmt_tools_fee = round(total_jianan * 0.0004, 2)
    spare_parts_fee = round(spare_parts_eq_base * 0.004, 2)
    tools_fee = round(total_equipment * 0.001, 2)
    prep_total = round(early_entry_fee + training_fee + mgmt_tools_fee + spare_parts_fee + tools_fee, 2)

    research_fee = round(total_jianan * 0.007, 2)
    survey_design_fee = 330.00  # 指导书指定330万元
    sci_design_total = round(research_fee + survey_design_fee, 2)

    # 监理费 = (一至五部分不含监理费) * 2.5%
    # 工程保险费 = (一至五部分) * 0.475%
    # 先解联立或按一至四+独立其他项求监理费与保险费
    p1_to_p4 = round(part1_total + part2_total + part3_total + part4_total, 2)
    other_ind_before_ins = mgmt_fee + trial_run_fee + prep_total + sci_design_total
    supervision_fee = round((p1_to_p4 + other_ind_before_ins) * 0.025 / (1 - 0.025 - 0.00475), 2)
    insurance_fee = round((p1_to_p4 + other_ind_before_ins + supervision_fee) * 0.00475, 2)
    part5_total = round(mgmt_fee + supervision_fee + trial_run_fee + prep_total + sci_design_total + insurance_fee, 2)

    ind_rows = [
        ("一", "建设管理费", mgmt_fee),
        ("二", "工程建设监理费", supervision_fee),
        ("三", "联合试运转费", trial_run_fee),
        ("四", "生产准备费", prep_total),
        ("1", "  生产及管理单位提前进厂费", early_entry_fee),
        ("2", "  生产职工培训费", training_fee),
        ("3", "  管理用具购置费", mgmt_tools_fee),
        ("4", "  备品备件购置费", spare_parts_fee),
        ("5", "  工器具及生产家具购置费", tools_fee),
        ("五", "科研勘测设计费", sci_design_total),
        ("1", "  工程科学研究试验费", research_fee),
        ("2", "  工程勘测设计费", survey_design_fee),
        ("六", "其他", insurance_fee),
        ("1", "  工程保险费", insurance_fee),
        ("2", "  其他税费", 0.0),
    ]

    p1_to_p5 = round(p1_to_p4 + part5_total, 2)
    basic_reserve = round(p1_to_p5 * 0.065, 2)  # 5%~8%取中值6.5%
    static_total = round(p1_to_p5 + basic_reserve, 2)

    # 建设期2年均匀投入计算价差预备费与融资利息 (P=6.5%, b=70%, i=6.16%)
    half_s = static_total / 2.0
    p_idx = 0.065
    price_reserve = round(half_s * ((1 + p_idx) ** 1 - 1) + half_s * ((1 + p_idx) ** 2 - 1), 2)
    y1_loan = (half_s + half_s * ((1 + p_idx) - 1)) * 0.70
    y1_int = 0.5 * y1_loan * 0.0616
    y2_loan = (half_s + half_s * ((1 + p_idx) ** 2 - 1)) * 0.70
    y2_int = (y1_loan + y1_int + 0.5 * y2_loan) * 0.0616
    loan_interest = round(y1_int + y2_int, 2)
    grand_total = round(static_total + price_reserve + loan_interest, 2)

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
        "house_temp": house_temp,
        "other_temp": other_temp,
        "part4_total": part4_total,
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
