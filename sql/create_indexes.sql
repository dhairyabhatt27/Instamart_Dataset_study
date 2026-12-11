-- Indexes for the joins / GROUP BYs used by the analysis queries.
-- Built after the data is loaded (much faster than indexing during inserts).
-- Without them every query rescans ~33M order_products rows.
CREATE INDEX IF NOT EXISTS idx_orders_user ON orders(user_id, order_number);
CREATE INDEX IF NOT EXISTS idx_order_products_product ON order_products(product_id);
CREATE INDEX IF NOT EXISTS idx_products_aisle ON products(aisle_id);
CREATE INDEX IF NOT EXISTS idx_products_department ON products(department_id);
ANALYZE;
