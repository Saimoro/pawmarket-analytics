-- PawMarket Analytics v0.5.0
-- PostgreSQL 15+. Create an empty database, run this file, then load CSVs in sql/README.md.
-- Monetary values use NUMERIC(14,2); timestamps are stored as UTC-naive TIMESTAMP
-- because the generator emits UTC wall-clock strings.

CREATE TABLE customers (
  customer_id TEXT PRIMARY KEY,
  acquired_at TIMESTAMP NULL,
  first_touch_channel TEXT NOT NULL,
  acquisition_campaign_id TEXT NULL
);

CREATE TABLE products (
  sku TEXT PRIMARY KEY,
  product_name TEXT NOT NULL,
  category TEXT NOT NULL,
  unit_cost_usd NUMERIC(14,2) NOT NULL CHECK (unit_cost_usd >= 0),
  active_flag BOOLEAN NOT NULL
);

CREATE TABLE campaigns (
  campaign_id TEXT PRIMARY KEY,
  campaign_name TEXT NOT NULL,
  campaign_type TEXT NOT NULL,
  channel TEXT NOT NULL,
  objective TEXT NOT NULL,
  start_date DATE NOT NULL,
  end_date DATE NOT NULL
);

CREATE TABLE orders (
  order_id TEXT PRIMARY KEY,
  customer_id TEXT NOT NULL REFERENCES customers(customer_id),
  order_datetime TIMESTAMP NOT NULL,
  order_status TEXT NOT NULL,
  shipping_fee_charged_usd NUMERIC(14,2) NOT NULL DEFAULT 0,
  tax_collected_usd NUMERIC(14,2) NOT NULL DEFAULT 0,
  payment_processing_fee_usd NUMERIC(14,2) NOT NULL DEFAULT 0,
  packaging_cost_usd NUMERIC(14,2) NOT NULL DEFAULT 0,
  picking_cost_usd NUMERIC(14,2) NOT NULL DEFAULT 0
);

CREATE TABLE order_items (
  order_item_id TEXT PRIMARY KEY,
  order_id TEXT NOT NULL REFERENCES orders(order_id),
  sku TEXT NOT NULL REFERENCES products(sku),
  quantity INTEGER NOT NULL CHECK (quantity > 0),
  unit_price_usd NUMERIC(14,2) NOT NULL CHECK (unit_price_usd >= 0),
  line_discount_usd NUMERIC(14,2) NOT NULL DEFAULT 0 CHECK (line_discount_usd >= 0),
  unit_cost_at_sale_usd NUMERIC(14,2) NOT NULL CHECK (unit_cost_at_sale_usd >= 0)
);

CREATE TABLE couriers (
  courier_id TEXT PRIMARY KEY,
  hire_date DATE NOT NULL,
  termination_date DATE NULL,
  employment_status TEXT NOT NULL
);

CREATE TABLE deliveries (
  delivery_id TEXT PRIMARY KEY,
  order_id TEXT NOT NULL UNIQUE REFERENCES orders(order_id),
  delivery_model TEXT NOT NULL,
  delivery_status TEXT NOT NULL,
  dispatched_datetime TIMESTAMP NULL,
  promised_datetime TIMESTAMP NULL,
  actual_datetime TIMESTAMP NULL,
  delivery_attempt_count INTEGER NOT NULL DEFAULT 0,
  courier_id TEXT NULL REFERENCES couriers(courier_id),
  third_party_fee_usd NUMERIC(14,2) NOT NULL DEFAULT 0,
  other_direct_delivery_cost_usd NUMERIC(14,2) NOT NULL DEFAULT 0
);

CREATE TABLE courier_monthly (
  courier_id TEXT NOT NULL REFERENCES couriers(courier_id),
  month_start DATE NOT NULL,
  paid_hours NUMERIC(10,2) NOT NULL DEFAULT 0,
  hourly_rate_usd NUMERIC(10,2) NOT NULL DEFAULT 0,
  overtime_pay_usd NUMERIC(14,2) NOT NULL DEFAULT 0,
  bonus_pay_usd NUMERIC(14,2) NOT NULL DEFAULT 0,
  total_pay_usd NUMERIC(14,2) NOT NULL DEFAULT 0,
  PRIMARY KEY (courier_id, month_start)
);

CREATE TABLE refunds (
  refund_id TEXT PRIMARY KEY,
  order_id TEXT NOT NULL REFERENCES orders(order_id),
  refund_datetime TIMESTAMP NOT NULL,
  refund_component TEXT NOT NULL,
  refund_amount_usd NUMERIC(14,2) NOT NULL CHECK (refund_amount_usd >= 0),
  refund_reason TEXT NOT NULL
);

CREATE TABLE returns (
  return_id TEXT PRIMARY KEY,
  order_item_id TEXT NOT NULL REFERENCES order_items(order_item_id),
  return_datetime TIMESTAMP NOT NULL,
  quantity_returned INTEGER NOT NULL CHECK (quantity_returned > 0),
  restockable_flag BOOLEAN NOT NULL,
  return_reason TEXT NOT NULL
);

CREATE TABLE compensations (
  compensation_id TEXT PRIMARY KEY,
  order_id TEXT NOT NULL REFERENCES orders(order_id),
  compensation_datetime TIMESTAMP NOT NULL,
  compensation_type TEXT NOT NULL,
  compensation_amount_usd NUMERIC(14,2) NOT NULL CHECK (compensation_amount_usd >= 0),
  compensation_reason TEXT NOT NULL
);

CREATE TABLE fixed_costs (
  fixed_cost_id TEXT PRIMARY KEY,
  month_start DATE NOT NULL,
  cost_category TEXT NOT NULL,
  cost_amount_usd NUMERIC(14,2) NOT NULL CHECK (cost_amount_usd >= 0),
  cost_description TEXT NOT NULL
);

CREATE TABLE marketing_spend (
  date DATE NOT NULL,
  campaign_id TEXT NOT NULL REFERENCES campaigns(campaign_id),
  spend_usd NUMERIC(14,2) NOT NULL CHECK (spend_usd >= 0),
  impressions BIGINT NOT NULL DEFAULT 0,
  clicks BIGINT NOT NULL DEFAULT 0,
  PRIMARY KEY (date, campaign_id)
);

CREATE TABLE crm_activity (
  date DATE NOT NULL,
  campaign_id TEXT NOT NULL REFERENCES campaigns(campaign_id),
  messages_sent BIGINT NOT NULL DEFAULT 0,
  messages_delivered BIGINT NOT NULL DEFAULT 0,
  opens BIGINT NOT NULL DEFAULT 0,
  clicks BIGINT NOT NULL DEFAULT 0,
  direct_cost_usd NUMERIC(14,2) NOT NULL DEFAULT 0 CHECK (direct_cost_usd >= 0),
  PRIMARY KEY (date, campaign_id)
);

CREATE TABLE order_attribution (
  order_id TEXT PRIMARY KEY REFERENCES orders(order_id),
  attribution_type TEXT NOT NULL,
  attributed_channel TEXT NOT NULL,
  campaign_id TEXT NULL REFERENCES campaigns(campaign_id)
);

CREATE INDEX idx_orders_customer_datetime ON orders(customer_id, order_datetime);
CREATE INDEX idx_deliveries_status_actual ON deliveries(delivery_status, actual_datetime);
CREATE INDEX idx_deliveries_dispatch_model ON deliveries(dispatched_datetime, delivery_model);
CREATE INDEX idx_order_items_order ON order_items(order_id);
CREATE INDEX idx_refunds_event_month ON refunds(refund_datetime);
CREATE INDEX idx_returns_event_month ON returns(return_datetime);
CREATE INDEX idx_compensations_event_month ON compensations(compensation_datetime);
CREATE INDEX idx_marketing_spend_campaign_date ON marketing_spend(campaign_id, date);
CREATE INDEX idx_customers_acquired_at ON customers(acquired_at);
