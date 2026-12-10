#!/usr/bin/env python3
"""Recompute 2025 Q01/Q12 findings from the canonical event-level generator."""
from __future__ import annotations
import json
from pathlib import Path
import pandas as pd
from generate_data import build, validate, SEED

def month(s):
    return pd.to_datetime(s).dt.to_period("M").dt.to_timestamp()

def main():
    t = build(SEED)
    qa = validate(t)
    if not qa.passed.all():
        raise SystemExit("QA failed: " + qa.loc[~qa.passed].to_json(orient="records"))

    orders = t["orders"].copy()
    orders["order_month"] = month(orders["order_datetime"])
    deliveries = t["deliveries"].copy()
    deliveries["dispatch_month"] = month(deliveries["dispatched_datetime"])
    deliveries["delivery_month"] = month(deliveries["actual_datetime"])
    items = t["order_items"].copy()
    lines = items.assign(
        gross=items.quantity * items.unit_price_usd,
        cogs=items.quantity * items.unit_cost_at_sale_usd
    ).groupby("order_id", as_index=False).agg(
        gross_sales=("gross", "sum"),
        discounts=("line_discount_usd", "sum"),
        gross_cogs=("cogs", "sum")
    )

    delivered = deliveries.loc[deliveries.delivery_status.eq("delivered"),
        ["order_id", "delivery_month"]].merge(orders, on="order_id").merge(lines, on="order_id")
    sales = delivered.groupby("delivery_month").agg(
        gross_sales=("gross_sales", "sum"),
        discounts=("discounts", "sum"),
        shipping_fees=("shipping_fee_charged_usd", "sum"),
        gross_cogs=("gross_cogs", "sum"),
        payment_fees=("payment_processing_fee_usd", "sum"),
        packaging_costs=("packaging_cost_usd", "sum"),
        picking_costs=("picking_cost_usd", "sum")
    ).rename_axis("month_start")

    refunds = t["refunds"].copy()
    refunds["month_start"] = month(refunds["refund_datetime"])
    refunds_m = refunds.pivot_table(index="month_start", columns="refund_component",
        values="refund_amount_usd", aggfunc="sum", fill_value=0)
    returns = t["returns"].merge(items[["order_item_id", "unit_cost_at_sale_usd"]], on="order_item_id")
    returns["month_start"] = month(returns["return_datetime"])
    returns["return_credit"] = returns.quantity_returned * returns.unit_cost_at_sale_usd * returns.restockable_flag.astype(int)
    returns_m = returns.groupby("month_start").return_credit.sum()

    deliveries_cost = deliveries.loc[deliveries.dispatched_datetime.notna()].copy()
    deliveries_cost["month_start"] = deliveries_cost.dispatch_month
    delivery_m = (deliveries_cost.assign(direct_cost=deliveries_cost.third_party_fee_usd + deliveries_cost.other_direct_delivery_cost_usd)
        .groupby("month_start").direct_cost.sum())
    payroll = t["courier_monthly"].assign(month_start=pd.to_datetime(t["courier_monthly"].month_start)).groupby("month_start").total_pay_usd.sum()
    comps = t["compensations"].copy()
    comps["month_start"] = month(comps["compensation_datetime"])
    comp_m = comps.groupby("month_start").compensation_amount_usd.sum()
    paid = t["marketing_spend"].copy()
    paid["month_start"] = month(paid["date"])
    paid_m = paid.groupby("month_start").spend_usd.sum()
    crm = t["crm_activity"].copy()
    crm["month_start"] = month(crm["date"])
    crm_m = crm.groupby("month_start").direct_cost_usd.sum()
    fixed = t["fixed_costs"].copy()
    fixed["month_start"] = pd.to_datetime(fixed["month_start"])

    m = sales.copy()
    m["merchandise_refunds"] = refunds_m.get("merchandise", pd.Series(dtype=float))
    m["shipping_refunds"] = refunds_m.get("shipping", pd.Series(dtype=float))
    m["return_cogs_credit"] = returns_m
    m["direct_delivery_cost"] = delivery_m
    m["courier_payroll"] = payroll
    m["compensation_cost"] = comp_m
    m["paid_media_spend"] = paid_m
    m["crm_direct_cost"] = crm_m
    m["fixed_operating_cost"] = fixed.groupby("month_start").cost_amount_usd.sum()
    m = m.fillna(0)
    m["net_merchandise_revenue"] = m.gross_sales - m.discounts - m.merchandise_refunds
    m["net_shipping_revenue"] = m.shipping_fees - m.shipping_refunds
    m["net_revenue"] = m.net_merchandise_revenue + m.net_shipping_revenue
    m["cogs"] = m.gross_cogs - m.return_cogs_credit
    m["delivery_cost"] = m.direct_delivery_cost + m.courier_payroll
    m["operating_profit"] = (m.net_revenue - m.cogs - m.payment_fees - m.packaging_costs
        - m.picking_costs - m.delivery_cost - m.compensation_cost - m.paid_media_spend
        - m.fixed_operating_cost - m.crm_direct_cost)
    m["operating_margin"] = m.operating_profit / m.net_revenue

    # Q12 uses dispatch month for the on-time delivery denominator.
    sla = deliveries.loc[deliveries.dispatched_datetime.notna()].copy()
    sla["month_start"] = sla.dispatch_month
    sla["on_time"] = sla.delivery_status.eq("delivered") & (
        pd.to_datetime(sla.actual_datetime) <= pd.to_datetime(sla.promised_datetime))
    sla["delivered"] = sla.delivery_status.eq("delivered")
    sla_m = sla.groupby("month_start").agg(on_time=("on_time", "sum"), delivered=("delivered", "sum"))
    sla_m["on_time_rate"] = sla_m.on_time / sla_m.delivered
    m = m.join(sla_m[["on_time_rate"]], how="left")

    m = m.loc[(m.index >= "2025-01-01") & (m.index < "2026-01-01")].sort_index()
    cols = ["net_revenue", "operating_profit", "operating_margin", "delivery_cost", "on_time_rate"]
    feb_sep = m.loc["2025-02-01":"2025-09-01", cols].mean()
    oct_dec = m.loc["2025-10-01":"2025-12-01", cols].mean()
    comparison = {}
    for c in cols:
        a, b = float(feb_sep[c]), float(oct_dec[c])
        comparison[c] = {"feb_sep_avg": a, "oct_dec_avg": b,
            "absolute_change": b-a,
            "relative_change_pct": (b/a-1)*100 if a else None}
    monthly = []
    for idx, row in m.iterrows():
        monthly.append({"month": idx.strftime("%Y-%m"), **{c: (None if pd.isna(row[c]) else float(row[c])) for c in cols}})
    endpoints = {
        "m01": {c: float(m.iloc[0][c]) for c in cols},
        "m12": {c: float(m.iloc[-1][c]) for c in cols}
    }
    result = {
        "seed": SEED, "qa_passed": int(qa.passed.sum()), "qa_total": int(len(qa)),
        "rows": {k: int(len(v)) for k,v in t.items()},
        "monthly": monthly, "feb_sep_vs_oct_dec": comparison, "endpoints": endpoints
    }
    out = Path("artifacts"); out.mkdir(exist_ok=True)
    (out / "findings_2025.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
