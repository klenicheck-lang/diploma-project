CREATE TABLE public.market_sales (
	client_id varchar NULL,
	gender varchar NULL,
	purchase_date date NULL,
	purchase_time time NULL,
	product_id varchar NULL,
	quantity int4 NULL,
	price_per_item int4 NULL,
	discount_per_item int4 NULL,
	total_price int4 NULL,
	CONSTRAINT market_sales_unique UNIQUE (client_id, gender, purchase_date, purchase_time, product_id, quantity, price_per_item, discount_per_item, total_price)
);