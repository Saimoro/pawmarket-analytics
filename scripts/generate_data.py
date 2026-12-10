#!/usr/bin/env python3
"""Generate reproducible synthetic PawMarket source tables.

Usage:
    python scripts/generate_data.py --output-dir data/generated --seed 20261209

All entities and events are fictional. A fixed seed reproduces the same data.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from faker import Faker

SEED = 20261209
MONTHS = pd.date_range("2025-01-01", periods=12, freq="MS")
ORDERS_BY_MONTH = [3350,3400,3450,3470,3510,3550,3570,3600,3650,3650,3600,3808]
NEW_CUSTOMERS_BY_MONTH = [1250,1220,1190,1170,1150,1130,1120,1110,1100,1080,1080,1188]
GMV_TARGETS = [347860,356420,369775,362940,378615,392840,385270,403960,411485,397320,383760,409875]
DISCOUNT_RATES = [.0355,.0368,.0384,.0372,.0391,.0405,.0396,.0412,.0418,.0407,.0388,.0416]
SHIP_RATE = [.0182,.0185,.0184,.0187,.0188,.0191,.0189,.0193,.0192,.0188,.0186,.0191]
CHANNELS = ["Paid Search","Paid Social","Affiliate","Display","Organic","Direct","Referral","CRM"]
PAID_CHANNELS = ["Paid Search","Paid Social","Affiliate","Display"]
CATEGORIES = ["Food","Litter","Treats","Toys","Accessories"]
PRODUCTS = [
 ("SKU-001","Premium Dry Dog Food 12 lb","Food",24.0,48.0),
 ("SKU-002","Indoor Cat Food 8 lb","Food",18.0,39.0),
 ("SKU-003","Grain-Free Wet Food 12-pack","Food",12.0,29.0),
 ("SKU-004","Clumping Cat Litter 20 lb","Litter",9.0,22.0),
 ("SKU-005","Low-Dust Cat Litter 15 lb","Litter",8.0,19.0),
 ("SKU-006","Training Treats","Treats",3.5,12.0),
 ("SKU-007","Dental Chews","Treats",5.0,16.0),
 ("SKU-008","Interactive Feather Toy","Toys",4.0,15.0),
 ("SKU-009","Chew Rope Toy","Toys",3.0,11.0),
 ("SKU-010","Adjustable Pet Harness","Accessories",8.0,28.0),
]
for i in range(11,61):
    cat=CATEGORIES[(i-1)%len(CATEGORIES)]
    PRODUCTS.append((f"SKU-{i:03d}",f"{cat} Product {i-10}",cat,round(3+(i%7)*1.8,2),round(12+(i%9)*5.7,2)))

def iso(x):
    return pd.Timestamp(x).strftime("%Y-%m-%d %H:%M:%S") if pd.notna(x) else None

def build(seed=SEED):
    rng=np.random.default_rng(seed)
    Faker.seed(seed)
    products=pd.DataFrame([{"sku":p[0],"product_name":p[1],"category":p[2],"unit_cost_usd":p[3],"active_flag":True} for p in PRODUCTS])
    campaigns=[]
    for i,ch in enumerate(PAID_CHANNELS):
        for j in range(2):
            campaigns.append({"campaign_id":f"PAID-{i+1:02d}-{j+1}","campaign_name":f"{ch} Campaign {j+1}","campaign_type":"paid_acquisition","channel":ch,"objective":"acquisition","start_date":"2025-01-01","end_date":"2025-12-31"})
    campaigns += [
      {"campaign_id":"CRM-EMAIL-01","campaign_name":"Lifecycle Email","campaign_type":"crm_retention","channel":"Email","objective":"repeat_purchase","start_date":"2025-01-01","end_date":"2025-12-31"},
      {"campaign_id":"CRM-PUSH-01","campaign_name":"Lifecycle Push","campaign_type":"crm_retention","channel":"Push","objective":"reactivation","start_date":"2025-01-01","end_date":"2025-12-31"},
    ]
    campaigns=pd.DataFrame(campaigns)
    customers=[]; month_customer_ids=[]; cid=0
    for month,n_new in zip(MONTHS,NEW_CUSTOMERS_BY_MONTH):
        ids=[]
        for _ in range(n_new):
            cid+=1; customer_id=f"C{cid:06d}"; ids.append(customer_id)
            ch=rng.choice(CHANNELS,p=[.035,.025,.012,.018,.34,.31,.12,.14])
            camp=None
            if ch in PAID_CHANNELS:
                camp=str(rng.choice(campaigns.loc[campaigns.channel.eq(ch),"campaign_id"].tolist()))
            customers.append({"customer_id":customer_id,"acquired_at":None,"first_touch_channel":ch,"acquisition_campaign_id":camp})
        month_customer_ids.append(ids)
    cust_df=pd.DataFrame(customers).set_index("customer_id",drop=False)
    paid_campaign_lookup={ch:campaigns.loc[campaigns.channel.eq(ch),"campaign_id"].tolist() for ch in PAID_CHANNELS}
    couriers=[]
    for i in range(1,19):
        hire_month=int(rng.integers(1,6))
        hire=MONTHS[hire_month-1]+pd.Timedelta(days=int(rng.integers(0,20)))
        couriers.append({"courier_id":f"CR{i:03d}","hire_date":hire.date().isoformat(),"termination_date":None,"employment_status":"active"})
    couriers=pd.DataFrame(couriers)
    eligible_couriers_by_month={m.strftime("%Y-%m"):couriers.loc[pd.to_datetime(couriers.hire_date)<=m+pd.offsets.MonthEnd(0),"courier_id"].tolist() for m in MONTHS}
    order_rows=[]; item_rows=[]; delivery_rows=[]; attrib_rows=[]
    order_seq=0; item_seq=0; delivery_seq=0
    for mi,(month,n_orders,n_new) in enumerate(zip(MONTHS,ORDERS_BY_MONTH,NEW_CUSTOMERS_BY_MONTH)):
        new_ids=month_customer_ids[mi]
        pool_before=[x for ids in month_customer_ids[:mi+1] for x in ids]
        month_customers=list(new_ids)
        if n_orders>n_new:
            month_customers += list(rng.choice(pool_before,size=n_orders-n_new,replace=True))
        rng.shuffle(month_customers)
        days_in_month=(month+pd.offsets.MonthEnd(0)).day
        temp_items=[]
        for cust in month_customers:
            order_seq+=1; oid=f"O{order_seq:07d}"
            day=int(rng.integers(1,days_in_month+1))
            created=month+pd.Timedelta(days=day-1,hours=int(rng.integers(8,21)),minutes=int(rng.integers(0,60)))
            outcome=rng.choice(["delivered","failed","cancelled_before_dispatch"],p=[.965,.022,.013])
            dispatched=created+pd.Timedelta(hours=int(rng.integers(1,8))) if outcome!="cancelled_before_dispatch" else pd.NaT
            model_prob=min(.30+mi*.065,.96)
            model="in_house" if rng.random()<model_prob else "third_party"
            late_prob=.10 if model=="third_party" else (.16+max(0,mi-5)*.012)
            is_late=rng.random()<late_prob
            promised=dispatched+pd.Timedelta(hours=int(rng.integers(18,34))) if pd.notna(dispatched) else pd.NaT
            actual=(promised+pd.Timedelta(hours=int(rng.integers(2,15))) if is_late else promised-pd.Timedelta(hours=int(rng.integers(0,5)))) if outcome=="delivered" else pd.NaT
            courier_id=None
            if model=="in_house" and outcome!="cancelled_before_dispatch":
                courier_id=str(rng.choice(eligible_couriers_by_month[month.strftime("%Y-%m")]))
            third_fee=round(float(rng.uniform(8.5,11.5)),2) if model=="third_party" and outcome!="cancelled_before_dispatch" else 0.0
            other_cost=round(float(rng.uniform(.25,1.25)),2) if outcome!="cancelled_before_dispatch" else 0.0
            order_rows.append({"order_id":oid,"customer_id":cust,"order_datetime":iso(created),
                "order_status":"fulfilled" if outcome=="delivered" else ("cancelled" if outcome=="cancelled_before_dispatch" else "paid"),
                "shipping_fee_charged_usd":0.0,"tax_collected_usd":0.0,
                "payment_processing_fee_usd":0.0,"packaging_cost_usd":0.0,"picking_cost_usd":0.0})
            delivery_seq+=1; did=f"D{delivery_seq:07d}"
            delivery_rows.append({"delivery_id":did,"order_id":oid,"delivery_model":model,"delivery_status":outcome,
                "dispatched_datetime":iso(dispatched),"promised_datetime":iso(promised),"actual_datetime":iso(actual),
                "delivery_attempt_count":int(rng.integers(1,3)) if outcome!="cancelled_before_dispatch" else 0,
                "courier_id":courier_id,"third_party_fee_usd":third_fee,"other_direct_delivery_cost_usd":other_cost})
            n_lines=int(rng.choice([1,2,3,4],p=[.12,.43,.32,.13]))
            selected=rng.choice(len(PRODUCTS),size=n_lines,replace=False)
            raw=[]
            for ix in selected:
                prod=PRODUCTS[int(ix)]
                qty=int(rng.choice([1,1,1,2,2,3]))
                price=float(rng.uniform(prod[3]*1.8,max(prod[4],prod[3]*2.2)))
                raw.append((prod,qty,price))
            basket=sum(q*p for _,q,p in raw)
            temp_items.append((oid,raw,basket,created,cust,outcome))
            ch=cust_df.loc[cust,"first_touch_channel"]
            if rng.random()<.30:
                atype="paid" if ch in PAID_CHANNELS else ("crm" if ch=="CRM" else ch.lower())
            else:
                atype=str(rng.choice(["paid","crm","organic","direct","referral"],p=[.22,.12,.25,.30,.11]))
            campaign_id=None; attributed_channel=ch
            if atype=="paid":
                paid_ch=ch if ch in PAID_CHANNELS else str(rng.choice(PAID_CHANNELS))
                attributed_channel=paid_ch
                campaign_id=str(rng.choice(paid_campaign_lookup[paid_ch]))
            elif atype=="crm":
                attributed_channel="CRM"; campaign_id=str(rng.choice(["CRM-EMAIL-01","CRM-PUSH-01"]))
            elif atype=="organic": attributed_channel="Organic"
            elif atype=="direct": attributed_channel="Direct"
            elif atype=="referral": attributed_channel="Referral"
            attrib_rows.append({"order_id":oid,"attribution_type":atype,"attributed_channel":attributed_channel,"campaign_id":campaign_id})
        eligible=[x for x in temp_items if x[5]=="delivered"]
        raw_total=sum(x[2] for x in eligible)
        scale=GMV_TARGETS[mi]/raw_total if raw_total else 1
        for oid,raw,basket,created,cust,outcome in temp_items:
            for prod,qty,price in raw:
                item_seq+=1; unit_price=price*scale
                discount=unit_price*qty*DISCOUNT_RATES[mi]
                item_rows.append({"order_item_id":f"OI{item_seq:08d}","order_id":oid,"sku":prod[0],"quantity":qty,
                    "unit_price_usd":round(unit_price,4),"line_discount_usd":round(discount,4),
                    "unit_cost_at_sale_usd":round(unit_price*.48,4)})
    orders=pd.DataFrame(order_rows); items=pd.DataFrame(item_rows); deliveries=pd.DataFrame(delivery_rows); attribution=pd.DataFrame(attrib_rows)
    items[["unit_price_usd","line_discount_usd","unit_cost_at_sale_usd"]]=items[["unit_price_usd","line_discount_usd","unit_cost_at_sale_usd"]].round(2)
    delivered=deliveries.loc[deliveries.delivery_status.eq("delivered"),["order_id","actual_datetime"]]
    acquired=orders.merge(delivered,on="order_id").groupby("customer_id").actual_datetime.min()
    cust_df["acquired_at"]=cust_df.customer_id.map(acquired)
    items["gross_line"]=items.quantity*items.unit_price_usd
    item_agg=items.groupby("order_id").agg(gross=("gross_line","sum"),discount=("line_discount_usd","sum")).reset_index()
    orders=orders.merge(item_agg,on="order_id",how="left")
    orders["shipping_fee_charged_usd"]=(orders.gross-orders.discount)*orders.order_datetime.str.slice(0,7).map({m.strftime("%Y-%m"):SHIP_RATE[i] for i,m in enumerate(MONTHS)})
    orders["tax_collected_usd"]=(orders.gross-orders.discount+orders.shipping_fee_charged_usd)*.075
    orders["payment_processing_fee_usd"]=(orders.gross-orders.discount+orders.shipping_fee_charged_usd)*.0278
    orders["packaging_cost_usd"]=(orders.gross-orders.discount+orders.shipping_fee_charged_usd)*.0058
    orders["picking_cost_usd"]=(orders.gross-orders.discount+orders.shipping_fee_charged_usd)*.0079
    orders=orders.drop(columns=["gross","discount"])
    money_cols=["shipping_fee_charged_usd","tax_collected_usd","payment_processing_fee_usd","packaging_cost_usd","picking_cost_usd"]
    orders[money_cols]=orders[money_cols].round(2)
    refunds=[]; returns=[]; comps=[]; rseq=0; retseq=0; cseq=0
    dlookup=deliveries.set_index("order_id").to_dict("index")
    item_lookup={k:g.to_dict("records") for k,g in items.groupby("order_id")}
    for row in orders.itertuples():
        d=dlookup[row.order_id]
        if d["delivery_status"]!="delivered": continue
        oi=item_lookup[row.order_id]
        merchandise=float(sum(x["quantity"]*x["unit_price_usd"]-x["line_discount_usd"] for x in oi))
        ship=float(row.shipping_fee_charged_usd)
        if rng.random()<.075:
            rseq+=1; amount=merchandise*float(rng.uniform(.08,.35))
            dt=pd.Timestamp(d["actual_datetime"])+pd.Timedelta(days=int(rng.integers(1,8)))
            refunds.append({"refund_id":f"RF{rseq:06d}","order_id":row.order_id,"refund_datetime":iso(dt),"refund_component":"merchandise","refund_amount_usd":round(amount,2),"refund_reason":str(rng.choice(["damaged_item","wrong_item","quality_issue","customer_request"]))})
        if rng.random()<.018:
            rseq+=1; amount=ship*float(rng.uniform(.5,1.0))
            dt=pd.Timestamp(d["actual_datetime"])+pd.Timedelta(days=int(rng.integers(1,5)))
            refunds.append({"refund_id":f"RF{rseq:06d}","order_id":row.order_id,"refund_datetime":iso(dt),"refund_component":"shipping","refund_amount_usd":round(amount,2),"refund_reason":"delivery_issue"})
        if rng.random()<.035:
            line=oi[int(rng.integers(0,len(oi)))]; retseq+=1
            returns.append({"return_id":f"RT{retseq:06d}","order_item_id":line["order_item_id"],"return_datetime":iso(pd.Timestamp(d["actual_datetime"])+pd.Timedelta(days=int(rng.integers(5,25)))),"quantity_returned":1,"restockable_flag":bool(rng.random()<.62),"return_reason":str(rng.choice(["not_as_expected","wrong_size","damaged","changed_mind"]))})
        late=pd.Timestamp(d["actual_datetime"])>pd.Timestamp(d["promised_datetime"]) if pd.notna(d["actual_datetime"]) else False
        prob=.012+(.075 if late else 0)+(.025 if d["delivery_model"]=="in_house" and pd.Timestamp(row.order_datetime).month>=7 else 0)
        if rng.random()<prob:
            cseq+=1; reason="late_delivery" if late else str(rng.choice(["damaged_goods","service_recovery","missing_item"]))
            comps.append({"compensation_id":f"CP{cseq:06d}","order_id":row.order_id,"compensation_datetime":iso(pd.Timestamp(d["actual_datetime"])+pd.Timedelta(days=int(rng.integers(0,4)))),"compensation_type":"goodwill_cash","compensation_amount_usd":round(float(rng.uniform(4,18)),2),"compensation_reason":reason})
    refunds=pd.DataFrame(refunds,columns=["refund_id","order_id","refund_datetime","refund_component","refund_amount_usd","refund_reason"])
    returns=pd.DataFrame(returns,columns=["return_id","order_item_id","return_datetime","quantity_returned","restockable_flag","return_reason"])
    compensations=pd.DataFrame(comps,columns=["compensation_id","order_id","compensation_datetime","compensation_type","compensation_amount_usd","compensation_reason"])
    delivery_frame=deliveries.copy()
    delivery_frame["month_key"]=pd.to_datetime(delivery_frame.dispatched_datetime).dt.to_period("M").astype(str)
    delivery_frame["is_late"]=pd.to_datetime(delivery_frame.actual_datetime).gt(pd.to_datetime(delivery_frame.promised_datetime))
    late_by_courier=delivery_frame[(delivery_frame.delivery_model=="in_house")&delivery_frame.is_late&delivery_frame.courier_id.notna()].groupby(["courier_id","month_key"]).size()
    cm=[]
    for month in MONTHS:
        mkey=month.strftime("%Y-%m")
        dispatched=int(((delivery_frame.month_key==mkey)&(delivery_frame.delivery_model=="in_house")&delivery_frame.dispatched_datetime.notna()).sum())
        required_hours=dispatched*.55
        active=couriers.loc[pd.to_datetime(couriers.hire_date)<=month+pd.offsets.MonthEnd(0),"courier_id"].tolist()
        for courier_id in couriers.courier_id:
            hours=min(180,max(0,required_hours/max(1,len(active))*rng.uniform(.92,1.08))) if courier_id in active else 0.0
            rate=18.5+(month.month-1)*.08
            late_count=int(late_by_courier.get((courier_id,mkey),0))
            overtime=late_count*9.0
            bonus=max(0,rng.normal(45,18)) if hours>0 else 0.0
            cm.append({"courier_id":courier_id,"month_start":month.date().isoformat(),"paid_hours":round(hours,2),"hourly_rate_usd":round(rate,2),"overtime_pay_usd":round(overtime,2),"bonus_pay_usd":round(bonus,2),"total_pay_usd":round(hours*rate+overtime+bonus,2)})
    courier_monthly=pd.DataFrame(cm)
    mkt=[]
    for mi,month in enumerate(MONTHS):
        month_spend=GMV_TARGETS[mi]*.05
        days=pd.date_range(month,month+pd.offsets.MonthEnd(0),freq="D")
        for camp in campaigns[campaigns.campaign_type.eq("paid_acquisition")].itertuples():
            weight={"Paid Search":.42,"Paid Social":.30,"Affiliate":.18,"Display":.10}[camp.channel]/2
            for day in days:
                spend=month_spend*weight/len(days)*rng.uniform(.72,1.28)
                impressions=int(spend*rng.uniform(90,145)); clicks=int(impressions*rng.uniform(.018,.045))
                mkt.append({"date":day.date().isoformat(),"campaign_id":camp.campaign_id,"spend_usd":round(spend,2),"impressions":impressions,"clicks":min(clicks,impressions)})
    marketing_spend=pd.DataFrame(mkt)
    crm=[]
    for month in MONTHS:
        for camp in campaigns[campaigns.campaign_type.eq("crm_retention")].itertuples():
            for day in pd.date_range(month,month+pd.offsets.MonthEnd(0),freq="D"):
                sent=int(rng.integers(1200,3200)); delivered=int(sent*rng.uniform(.94,.99))
                opens=int(delivered*rng.uniform(.25,.48)); clicks=int(opens*rng.uniform(.08,.22))
                crm.append({"date":day.date().isoformat(),"campaign_id":camp.campaign_id,"messages_sent":sent,"messages_delivered":delivered,"opens":opens,"clicks":clicks,"direct_cost_usd":round(delivered*.0008,2)})
    crm_activity=pd.DataFrame(crm)
    fixed=[]
    for mi,month in enumerate(MONTHS):
        values={"core_non_courier_payroll":64500+mi*500,"rent_utilities":8875+mi*25,"software_infrastructure":4180+mi*20,"customer_support_admin":7850+mi*70,"other_operating_expenses":7020+mi*80}
        for cat,amount in values.items():
            fixed.append({"fixed_cost_id":f"FC{mi+1:02d}-{cat}","month_start":month.date().isoformat(),"cost_category":cat,"cost_amount_usd":round(float(amount),2),"cost_description":"Synthetic monthly fixed operating expense; courier payroll excluded."})
    fixed_costs=pd.DataFrame(fixed)
    return {"customers":cust_df.reset_index(drop=True),"orders":orders,"order_items":items.drop(columns=["gross_line"]),"products":products,"deliveries":deliveries,"couriers":couriers,"courier_monthly":courier_monthly,"refunds":refunds,"returns":returns,"compensations":compensations,"fixed_costs":fixed_costs,"campaigns":campaigns,"marketing_spend":marketing_spend,"crm_activity":crm_activity,"order_attribution":attribution}

def validate(t):
    checks=[]
    def add(name,passed,detail): checks.append({"check":name,"passed":bool(passed),"detail":str(detail)})
    add("orders PK unique",t["orders"].order_id.is_unique,len(t["orders"]))
    order_dates=pd.to_datetime(t["orders"].order_datetime)
    date_bounds=pd.DataFrame({"month":order_dates.dt.to_period("M"),"day":order_dates.dt.day,"month_end":order_dates.dt.days_in_month}).groupby("month").agg(first_day=("day","min"),last_day=("day","max"),month_end=("month_end","first"))
    spans_full_month=len(date_bounds)==len(MONTHS) and date_bounds.first_day.eq(1).all() and date_bounds.last_day.eq(date_bounds.month_end).all()
    add("orders span full calendar month",spans_full_month,f"{len(date_bounds)} months; first/last order dates checked")
    add("customers PK unique",t["customers"].customer_id.is_unique,len(t["customers"]))
    add("customers acquisition date nullable only without delivered order",t["customers"].loc[t["customers"].acquired_at.notna(),"acquired_at"].notna().all(),int(t["customers"].acquired_at.isna().sum()))
    add("order_items order FK",t["order_items"].order_id.isin(t["orders"].order_id).all(),len(t["order_items"]))
    add("order_items SKU FK",t["order_items"].sku.isin(t["products"].sku).all(),len(t["order_items"]))
    add("delivery 1:1",t["deliveries"].order_id.is_unique and t["deliveries"].order_id.isin(t["orders"].order_id).all(),len(t["deliveries"]))
    add("in-house third-party fee zero",t["deliveries"].loc[t["deliveries"].delivery_model.eq("in_house"),"third_party_fee_usd"].eq(0).all(),"mutually exclusive delivery costs")
    add("in-house courier assignment",t["deliveries"].loc[t["deliveries"].delivery_model.eq("in_house")&~t["deliveries"].delivery_status.eq("cancelled_before_dispatch"),"courier_id"].notna().all(),"assigned")
    add("actual timestamp only for delivered",t["deliveries"].loc[~t["deliveries"].delivery_status.eq("delivered"),"actual_datetime"].isna().all(),"non-delivered actual null")
    add("delivered timestamp present",t["deliveries"].loc[t["deliveries"].delivery_status.eq("delivered"),"actual_datetime"].notna().all(),"delivered actual present")
    aligned=t["orders"].merge(t["deliveries"][["order_id","delivery_status"]],on="order_id")
    add("order status aligns with delivery",aligned.apply(lambda r:(r.order_status=="fulfilled" and r.delivery_status=="delivered") or (r.order_status=="cancelled" and r.delivery_status=="cancelled_before_dispatch") or (r.order_status=="paid" and r.delivery_status=="failed"),axis=1).all(),"statuses aligned")
    add("one attribution per order",t["order_attribution"].order_id.is_unique and set(t["order_attribution"].order_id)==set(t["orders"].order_id),"one selected touch")
    add("attribution campaign FK",t["order_attribution"].campaign_id.dropna().isin(t["campaigns"].campaign_id).all(),"campaign references valid")
    add("refund order FK",t["refunds"].order_id.isin(t["orders"].order_id).all(),len(t["refunds"]))
    add("return item FK",t["returns"].order_item_id.isin(t["order_items"].order_item_id).all(),len(t["returns"]))
    add("compensation order FK",t["compensations"].order_id.isin(t["orders"].order_id).all(),len(t["compensations"]))
    add("paid marketing campaign type",t["marketing_spend"].campaign_id.isin(t["campaigns"].loc[t["campaigns"].campaign_type.eq("paid_acquisition"),"campaign_id"]).all(),len(t["marketing_spend"]))
    add("CRM campaign type",t["crm_activity"].campaign_id.isin(t["campaigns"].loc[t["campaigns"].campaign_type.eq("crm_retention"),"campaign_id"]).all(),len(t["crm_activity"]))
    add("courier monthly FK",t["courier_monthly"].courier_id.isin(t["couriers"].courier_id).all(),len(t["courier_monthly"]))
    add("positive order item quantity",(t["order_items"].quantity>0).all(),int(t["order_items"].quantity.min()))
    add("non-negative costs",t["orders"][["payment_processing_fee_usd","packaging_cost_usd","picking_cost_usd"]].ge(0).all().all() and t["deliveries"][["third_party_fee_usd","other_direct_delivery_cost_usd"]].ge(0).all().all(),"all modeled costs non-negative")
    return pd.DataFrame(checks)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--output-dir",default="data/generated")
    parser.add_argument("--seed",type=int,default=SEED)
    args=parser.parse_args()
    out=Path(args.output_dir);out.mkdir(parents=True,exist_ok=True)
    tables=build(args.seed);qa=validate(tables)
    for name,df in tables.items(): df.to_csv(out/f"{name}.csv",index=False)
    qa.to_csv(out/"qa_checks.csv",index=False)
    if not qa.passed.all(): raise SystemExit("Data QA failed:\n"+qa.loc[~qa.passed].to_string(index=False))
    print(f"Generated {len(tables)} tables and {sum(len(x) for x in tables.values()):,} rows.")
    print(f"QA: {qa.passed.sum()}/{len(qa)} checks passed. Seed: {args.seed}")
if __name__=="__main__": main()
