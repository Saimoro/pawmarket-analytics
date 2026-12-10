-- PawMarket Analytics | PostgreSQL 15+
-- Run the file in one session: Query 01 creates TEMP VIEW monthly_financials,
-- which Query 12 reuses. Aggregate one-to-many facts before joining.
-- Revenue is recognized on successful delivery. Refunds use event month.
-- Operating-profit bridge includes restockable-return COGS credits and CRM direct costs.

-- 01. Monthly financial bridge: revenue, contribution and operating profit.
CREATE TEMP VIEW monthly_financials AS
WITH delivered AS (
  SELECT o.order_id, date_trunc('month',d.actual_datetime)::date month_start,
         o.shipping_fee_charged_usd,o.payment_processing_fee_usd,
         o.packaging_cost_usd,o.picking_cost_usd
  FROM orders o JOIN deliveries d USING(order_id)
  WHERE d.delivery_status='delivered'
),
lines AS (
  SELECT order_id,SUM(quantity*unit_price_usd) gross_sales,
         SUM(line_discount_usd) discounts,
         SUM(quantity*unit_cost_at_sale_usd) gross_cogs
  FROM order_items GROUP BY order_id
),
sales AS (
  SELECT d.month_start,SUM(l.gross_sales) gross_sales,SUM(l.discounts) discounts,
         SUM(d.shipping_fee_charged_usd) shipping_fees,SUM(l.gross_cogs) gross_cogs,
         SUM(d.payment_processing_fee_usd) payment_fees,
         SUM(d.packaging_cost_usd) packaging_costs,SUM(d.picking_cost_usd) picking_costs
  FROM delivered d JOIN lines l USING(order_id) GROUP BY d.month_start
),
refunds_m AS (
  SELECT date_trunc('month',refund_datetime)::date month_start,
         SUM(refund_amount_usd) FILTER(WHERE refund_component='merchandise') merchandise_refunds,
         SUM(refund_amount_usd) FILTER(WHERE refund_component='shipping') shipping_refunds
  FROM refunds GROUP BY 1
),
returns_m AS (
  SELECT date_trunc('month',r.return_datetime)::date month_start,
         SUM(r.quantity_returned*oi.unit_cost_at_sale_usd) return_cogs_credit
  FROM returns r JOIN order_items oi USING(order_item_id)
  WHERE r.restockable_flag GROUP BY 1
),
crm_m AS (
  SELECT date_trunc('month',date)::date month_start,SUM(direct_cost_usd) crm_direct_cost
  FROM crm_activity GROUP BY 1
),
delivery_m AS (
  SELECT date_trunc('month',dispatched_datetime)::date month_start,
         SUM(third_party_fee_usd+other_direct_delivery_cost_usd) direct_delivery_cost
  FROM deliveries WHERE dispatched_datetime IS NOT NULL GROUP BY 1
),
payroll_m AS (
  SELECT month_start,SUM(total_pay_usd) courier_payroll FROM courier_monthly GROUP BY 1
),
comp_m AS (
  SELECT date_trunc('month',compensation_datetime)::date month_start,
         SUM(compensation_amount_usd) compensation_cost
  FROM compensations GROUP BY 1
),
paid_m AS (
  SELECT date_trunc('month',date)::date month_start,SUM(spend_usd) paid_media_spend
  FROM marketing_spend GROUP BY 1
),
fixed_m AS (
  SELECT month_start,SUM(cost_amount_usd) fixed_operating_cost FROM fixed_costs GROUP BY 1
)
SELECT s.month_start,
       s.gross_sales-s.discounts-COALESCE(r.merchandise_refunds,0) net_merchandise_revenue,
       s.shipping_fees-COALESCE(r.shipping_refunds,0) net_shipping_revenue,
       s.gross_cogs-COALESCE(rt.return_cogs_credit,0) cogs,
       s.payment_fees,s.packaging_costs,s.picking_costs,
       COALESCE(d.direct_delivery_cost,0)+COALESCE(p.courier_payroll,0) delivery_cost,
       COALESCE(c.compensation_cost,0) compensation_cost,
       COALESCE(pm.paid_media_spend,0) paid_media_spend,
       COALESCE(f.fixed_operating_cost,0) fixed_operating_cost,
       COALESCE(cr.crm_direct_cost,0) crm_direct_cost
FROM sales s
LEFT JOIN refunds_m r USING(month_start)
LEFT JOIN returns_m rt USING(month_start)
LEFT JOIN crm_m cr USING(month_start)
LEFT JOIN delivery_m d USING(month_start)
LEFT JOIN payroll_m p USING(month_start)
LEFT JOIN comp_m c USING(month_start)
LEFT JOIN paid_m pm USING(month_start)
LEFT JOIN fixed_m f USING(month_start);

SELECT month_start,net_merchandise_revenue,net_shipping_revenue,
       net_merchandise_revenue+net_shipping_revenue net_revenue,
       cogs,net_merchandise_revenue-cogs gross_profit,
       payment_fees,packaging_costs,picking_costs,delivery_cost,compensation_cost,
       net_merchandise_revenue+net_shipping_revenue-cogs-payment_fees-packaging_costs
         -picking_costs-delivery_cost-compensation_cost contribution_before_paid_marketing,
       paid_media_spend,
       net_merchandise_revenue+net_shipping_revenue-cogs-payment_fees-packaging_costs
         -picking_costs-delivery_cost-compensation_cost-paid_media_spend contribution_after_paid_marketing,
       fixed_operating_cost,crm_direct_cost,
       net_merchandise_revenue+net_shipping_revenue-cogs-payment_fees-packaging_costs
         -picking_costs-delivery_cost-compensation_cost-paid_media_spend
         -fixed_operating_cost-crm_direct_cost operating_profit,
       (net_merchandise_revenue+net_shipping_revenue-cogs-payment_fees-packaging_costs
         -picking_costs-delivery_cost-compensation_cost-paid_media_spend
         -fixed_operating_cost-crm_direct_cost)/NULLIF(net_merchandise_revenue+net_shipping_revenue,0) operating_margin
FROM monthly_financials
WHERE month_start >= DATE '2025-01-01'
  AND month_start < DATE '2026-01-01'
ORDER BY month_start;


-- 02. Orders by creation month vs successful deliveries by delivery month.
WITH created AS (
  SELECT date_trunc('month',order_datetime)::date month_start,COUNT(*) orders_created
  FROM orders GROUP BY 1
),
delivered AS (
  SELECT date_trunc('month',actual_datetime)::date month_start,COUNT(*) delivered_orders
  FROM deliveries WHERE delivery_status='delivered' GROUP BY 1
)
SELECT COALESCE(c.month_start,d.month_start) month_start,
       COALESCE(c.orders_created,0) orders_created,
       COALESCE(d.delivered_orders,0) delivered_orders
FROM created c FULL JOIN delivered d USING(month_start)
ORDER BY 1;


-- 03. Paid new-customer CAC by first-touch channel and campaign.
WITH customers_m AS (
  SELECT date_trunc('month',acquired_at)::date month_start,
         acquisition_campaign_id campaign_id,first_touch_channel channel,
         COUNT(DISTINCT customer_id) new_paid_customers
  FROM customers
  WHERE acquired_at IS NOT NULL AND first_touch_channel IN('Paid Search','Paid Social','Affiliate','Display')
  GROUP BY 1,2,3
),
spend_m AS (
  SELECT date_trunc('month',date)::date month_start,campaign_id,SUM(spend_usd) spend_usd
  FROM marketing_spend GROUP BY 1,2
)
SELECT s.month_start,c.channel,s.campaign_id,
       COALESCE(c.new_paid_customers,0) new_paid_customers,s.spend_usd,
       s.spend_usd/NULLIF(c.new_paid_customers,0) paid_new_customer_cac
FROM spend_m s JOIN campaigns cp USING(campaign_id)
LEFT JOIN customers_m c USING(month_start,campaign_id)
WHERE cp.campaign_type='paid_acquisition'
ORDER BY 1,2,3;


-- 04. ROAS by selected single-touch campaign attribution.
WITH line_revenue AS (
  SELECT oi.order_id,SUM(oi.quantity*oi.unit_price_usd-oi.line_discount_usd) merchandise_net
  FROM order_items oi GROUP BY oi.order_id
),
refunds_o AS (
  SELECT order_id,SUM(refund_amount_usd) refunds FROM refunds GROUP BY order_id
),
order_revenue AS (
  SELECT o.order_id,l.merchandise_net+o.shipping_fee_charged_usd-COALESCE(r.refunds,0) net_revenue
  FROM orders o JOIN deliveries d USING(order_id) JOIN line_revenue l USING(order_id)
  LEFT JOIN refunds_o r USING(order_id)
  WHERE d.delivery_status='delivered'
),
attributed AS (
  SELECT a.campaign_id,a.attributed_channel,SUM(r.net_revenue) attributed_net_revenue
  FROM order_attribution a JOIN order_revenue r USING(order_id)
  WHERE a.attribution_type='paid' AND a.campaign_id IS NOT NULL
  GROUP BY 1,2
),
spend AS (SELECT campaign_id,SUM(spend_usd) spend_usd FROM marketing_spend GROUP BY 1)
SELECT a.campaign_id,a.attributed_channel,a.attributed_net_revenue,s.spend_usd,
       a.attributed_net_revenue/NULLIF(s.spend_usd,0) roas
FROM attributed a JOIN spend s USING(campaign_id)
ORDER BY roas DESC;


-- 05. Contribution-based ROMI by paid campaign.
-- Courier payroll is allocated evenly over in-house delivered orders in each month.
WITH lines AS (
  SELECT order_id,SUM(quantity*unit_price_usd-line_discount_usd) merchandise_net,
         SUM(quantity*unit_cost_at_sale_usd) cogs
  FROM order_items GROUP BY order_id
),
refunds_o AS (SELECT order_id,SUM(refund_amount_usd) refunds FROM refunds GROUP BY order_id),
returns_o AS (
  SELECT oi.order_id,SUM(r.quantity_returned*oi.unit_cost_at_sale_usd) return_credit
  FROM returns r JOIN order_items oi USING(order_item_id)
  WHERE r.restockable_flag GROUP BY oi.order_id
),
comp_o AS (SELECT order_id,SUM(compensation_amount_usd) compensation FROM compensations GROUP BY order_id),
inhouse_n AS (
  SELECT date_trunc('month',actual_datetime)::date month_start,COUNT(*) n
  FROM deliveries WHERE delivery_status='delivered' AND delivery_model='in_house' GROUP BY 1
),
payroll AS (SELECT month_start,SUM(total_pay_usd) payroll FROM courier_monthly GROUP BY 1),
order_contribution AS (
  SELECT o.order_id,
         l.merchandise_net+o.shipping_fee_charged_usd-COALESCE(ro.refunds,0)
         -l.cogs+COALESCE(rt.return_credit,0)
         -o.payment_processing_fee_usd-o.packaging_cost_usd-o.picking_cost_usd
         -d.third_party_fee_usd-d.other_direct_delivery_cost_usd
         -CASE WHEN d.delivery_model='in_house'
               THEN COALESCE(p.payroll/NULLIF(n.n,0),0) ELSE 0 END
         -COALESCE(c.compensation,0) contribution_before_marketing
  FROM orders o JOIN deliveries d USING(order_id) JOIN lines l USING(order_id)
  LEFT JOIN refunds_o ro USING(order_id) LEFT JOIN returns_o rt USING(order_id)
  LEFT JOIN comp_o c USING(order_id)
  LEFT JOIN inhouse_n n ON n.month_start=date_trunc('month',d.actual_datetime)::date
  LEFT JOIN payroll p ON p.month_start=date_trunc('month',d.actual_datetime)::date
  WHERE d.delivery_status='delivered'
),
attributed AS (
  SELECT a.campaign_id,SUM(c.contribution_before_marketing) attributed_contribution
  FROM order_attribution a JOIN order_contribution c USING(order_id)
  WHERE a.attribution_type='paid' AND a.campaign_id IS NOT NULL GROUP BY 1
),
spend AS (SELECT campaign_id,SUM(spend_usd) spend_usd FROM marketing_spend GROUP BY 1)
SELECT s.campaign_id,a.attributed_contribution,s.spend_usd,
       (a.attributed_contribution-s.spend_usd)/NULLIF(s.spend_usd,0) contribution_romi
FROM spend s JOIN attributed a USING(campaign_id)
ORDER BY contribution_romi DESC;


-- 06. Monthly cohort retention by cohort age; immature cohort months remain absent.
WITH cohorts AS (
  SELECT customer_id,date_trunc('month',acquired_at)::date cohort_month FROM customers WHERE acquired_at IS NOT NULL
),
purchases AS (
  SELECT DISTINCT o.customer_id,date_trunc('month',d.actual_datetime)::date purchase_month
  FROM orders o JOIN deliveries d USING(order_id) WHERE d.delivery_status='delivered'
),
activity AS (
  SELECT c.cohort_month,
         ((EXTRACT(YEAR FROM p.purchase_month)-EXTRACT(YEAR FROM c.cohort_month))*12
          +EXTRACT(MONTH FROM p.purchase_month)-EXTRACT(MONTH FROM c.cohort_month))::int age_month,
         COUNT(DISTINCT p.customer_id) active_customers
  FROM cohorts c JOIN purchases p USING(customer_id)
  WHERE p.purchase_month>=c.cohort_month GROUP BY 1,2
),
sizes AS (SELECT cohort_month,COUNT(*) cohort_size FROM cohorts GROUP BY 1)
SELECT a.cohort_month,a.age_month,s.cohort_size,a.active_customers,
       a.active_customers::numeric/NULLIF(s.cohort_size,0) retention_rate
FROM activity a JOIN sizes s USING(cohort_month)
WHERE a.age_month BETWEEN 0 AND 11 ORDER BY 1,2;


-- 07. 90-day repeat purchase rate; include only customers with a full follow-up window.
WITH eligible AS (
  SELECT customer_id,acquired_at FROM customers
  WHERE acquired_at IS NOT NULL AND acquired_at::date<=DATE '2026-01-01'-INTERVAL '90 days'
),
repeaters AS (
  SELECT DISTINCT e.customer_id
  FROM eligible e JOIN orders o USING(customer_id) JOIN deliveries d USING(order_id)
  WHERE d.delivery_status='delivered'
    AND d.actual_datetime>e.acquired_at
    AND d.actual_datetime<=e.acquired_at+INTERVAL '90 days'
)
SELECT COUNT(*) eligible_customers,(SELECT COUNT(*) FROM repeaters) repeat_customers,
       (SELECT COUNT(*) FROM repeaters)::numeric/NULLIF(COUNT(*),0) repeat_rate_90d
FROM eligible;


-- 08. Delivery SLA, success rate and duration by month and delivery model.
SELECT date_trunc('month',dispatched_datetime)::date month_start,delivery_model,
       COUNT(*) FILTER(WHERE delivery_status IN('delivered','failed')) dispatched_orders,
       COUNT(*) FILTER(WHERE delivery_status='delivered') delivered_orders,
       COUNT(*) FILTER(WHERE delivery_status='failed') failed_orders,
       COUNT(*) FILTER(WHERE delivery_status='delivered' AND actual_datetime<=promised_datetime)::numeric
         /NULLIF(COUNT(*) FILTER(WHERE delivery_status='delivered'),0) on_time_rate,
       COUNT(*) FILTER(WHERE delivery_status='delivered')::numeric
         /NULLIF(COUNT(*) FILTER(WHERE delivery_status IN('delivered','failed')),0) delivery_success_rate,
       AVG(EXTRACT(EPOCH FROM(actual_datetime-dispatched_datetime))/3600)
         FILTER(WHERE delivery_status='delivered') avg_delivery_hours,
       percentile_cont(.90) WITHIN GROUP(ORDER BY EXTRACT(EPOCH FROM(actual_datetime-dispatched_datetime))/3600)
         FILTER(WHERE delivery_status='delivered') p90_delivery_hours
FROM deliveries WHERE dispatched_datetime IS NOT NULL
GROUP BY 1,2 ORDER BY 1,2;


-- 09. Courier productivity and payroll per in-house delivery.
WITH delivered AS (
  SELECT date_trunc('month',dispatched_datetime)::date month_start,
         COUNT(*) FILTER(WHERE delivery_status='delivered') delivered_orders
  FROM deliveries WHERE delivery_model='in_house' AND dispatched_datetime IS NOT NULL GROUP BY 1
),
hours AS (
  SELECT month_start,COUNT(*) FILTER(WHERE paid_hours>0) active_couriers,
         SUM(paid_hours) paid_hours,SUM(total_pay_usd) payroll
  FROM courier_monthly GROUP BY 1
)
SELECT d.month_start,d.delivered_orders,h.active_couriers,h.paid_hours,h.payroll,
       d.delivered_orders::numeric/NULLIF(h.active_couriers,0) deliveries_per_active_courier,
       d.delivered_orders::numeric/NULLIF(h.paid_hours,0) deliveries_per_paid_hour,
       h.payroll/NULLIF(d.delivered_orders,0) payroll_per_delivery
FROM delivered d LEFT JOIN hours h USING(month_start) ORDER BY 1;


-- 10. Delivery cost per delivered order by model; payroll is allocated only to in-house.
WITH direct AS (
  SELECT date_trunc('month',dispatched_datetime)::date month_start,delivery_model,
         COUNT(*) FILTER(WHERE delivery_status='delivered') delivered_orders,
         SUM(third_party_fee_usd+other_direct_delivery_cost_usd) direct_cost
  FROM deliveries WHERE dispatched_datetime IS NOT NULL GROUP BY 1,2
),
payroll AS (SELECT month_start,SUM(total_pay_usd) payroll FROM courier_monthly GROUP BY 1)
SELECT d.month_start,d.delivery_model,d.delivered_orders,d.direct_cost,
       CASE WHEN d.delivery_model='in_house' THEN COALESCE(p.payroll,0) ELSE 0 END allocated_payroll,
       (d.direct_cost+CASE WHEN d.delivery_model='in_house' THEN COALESCE(p.payroll,0) ELSE 0 END)
          /NULLIF(d.delivered_orders,0) delivery_cost_per_order
FROM direct d LEFT JOIN payroll p USING(month_start) ORDER BY 1,2;


-- 11. Compensation cost and event rate by month, delivery model and reason.
WITH delivered AS (
  SELECT order_id,date_trunc('month',actual_datetime)::date month_start,delivery_model
  FROM deliveries WHERE delivery_status='delivered'
),
comp AS (
  SELECT order_id,compensation_reason,COUNT(*) events,SUM(compensation_amount_usd) cost
  FROM compensations GROUP BY 1,2
)
SELECT d.month_start,d.delivery_model,c.compensation_reason,
       COUNT(DISTINCT d.order_id) compensated_orders,SUM(c.events) compensation_events,SUM(c.cost) compensation_cost
FROM delivered d JOIN comp c USING(order_id)
GROUP BY 1,2,3 ORDER BY 1,2,3;


-- 12. LAG trend: monthly revenue, margin, delivery cost and on-time rate.
WITH sla AS (
  SELECT date_trunc('month',dispatched_datetime)::date month_start,
         COUNT(*) FILTER(WHERE delivery_status='delivered' AND actual_datetime<=promised_datetime)::numeric
         /NULLIF(COUNT(*) FILTER(WHERE delivery_status='delivered'),0) on_time_rate
  FROM deliveries WHERE dispatched_datetime IS NOT NULL GROUP BY 1
),
trend AS (
  SELECT f.month_start,f.net_merchandise_revenue+f.net_shipping_revenue net_revenue,
         (f.net_merchandise_revenue+f.net_shipping_revenue-f.cogs-f.payment_fees-f.packaging_costs
          -f.picking_costs-f.delivery_cost-f.compensation_cost-f.paid_media_spend
          -f.fixed_operating_cost-f.crm_direct_cost)
          /NULLIF(f.net_merchandise_revenue+f.net_shipping_revenue,0) operating_margin,
         f.delivery_cost,s.on_time_rate
  FROM monthly_financials f LEFT JOIN sla s USING(month_start)
)
SELECT month_start,net_revenue,
       net_revenue-LAG(net_revenue) OVER(ORDER BY month_start) revenue_change_usd,
       net_revenue/NULLIF(LAG(net_revenue) OVER(ORDER BY month_start),0)-1 revenue_change_pct,
       operating_margin,
       operating_margin-LAG(operating_margin) OVER(ORDER BY month_start) margin_change,
       delivery_cost,delivery_cost-LAG(delivery_cost) OVER(ORDER BY month_start) delivery_cost_change,
       on_time_rate,on_time_rate-LAG(on_time_rate) OVER(ORDER BY month_start) on_time_change
FROM trend
WHERE month_start >= DATE '2025-01-01'
  AND month_start < DATE '2026-01-01'
ORDER BY month_start;


-- 13. Identify each customer's first successful purchase with ROW_NUMBER().
-- This event-level result is the source-of-truth cohort start for retention analysis.
WITH ranked_purchases AS (
  SELECT
    o.customer_id,
    o.order_id,
    d.actual_datetime AS first_successful_delivery_at,
    ROW_NUMBER() OVER (
      PARTITION BY o.customer_id
      ORDER BY d.actual_datetime, o.order_id
    ) AS purchase_rank
  FROM orders o
  JOIN deliveries d USING(order_id)
  WHERE d.delivery_status='delivered'
)
SELECT customer_id,order_id,first_successful_delivery_at
FROM ranked_purchases
WHERE purchase_rank=1
ORDER BY first_successful_delivery_at,customer_id;
