from datetime import datetime

DELIVERY_PRODUCT_ID = 9999
DELIVERY_PRICE = 60
ORDER_COUNT = 10

sql = """
DO $$
DECLARE
    i INTEGER;
    customer_id INTEGER;
    order_id INTEGER;
    order_name TEXT;
    order_date TIMESTAMP;
    num_lines INTEGER;
    product_record RECORD;
    quantity INTEGER;
    start_date TIMESTAMP := '2025-01-01';
    end_date TIMESTAMP := '2026-05-31';
BEGIN
    FOR i IN 1..%s LOOP

        -- Random customer
        SELECT id
        INTO customer_id
        FROM res_partner
        WHERE customer_rank > 0
        ORDER BY random()
        LIMIT 1;

        -- Random date
        order_date := start_date +
            (random() * (end_date - start_date));

        order_name := 'SO' || LPAD(i::TEXT, 6, '0');

        -- Create sale order
        INSERT INTO sale_order (
            name,
            partner_id,
            state,
            date_order,
            create_date,
            write_date
        )
        VALUES (
            order_name,
            customer_id,
            'sale',
            order_date,
            NOW(),
            NOW()
        )
        RETURNING id INTO order_id;

        -- Random 2–5 products
        num_lines := floor(random() * 4 + 2);

        FOR product_record IN
            SELECT
                pp.id AS product_id,
                pt.name,
                pt.list_price
            FROM product_product pp
            JOIN product_template pt
                ON pp.product_tmpl_id = pt.id
            ORDER BY random()
            LIMIT num_lines
        LOOP

            quantity := floor(random() * 4 + 1);

            INSERT INTO sale_order_line (
                order_id,
                product_id,
                name,
                product_uom_qty,
                price_unit,
                customer_lead,
                create_date,
                write_date
            )
            VALUES (
                order_id,
                product_record.product_id,
                product_record.name,
                quantity,
                product_record.list_price,
                0,
                NOW(),
                NOW()
            );
        END LOOP;

        -- Delivery line
        INSERT INTO sale_order_line (
            order_id,
            product_id,
            name,
            product_uom_qty,
            price_unit,
            customer_lead,
            create_date,
            write_date
        )
        VALUES (
            order_id,
            %s,
            'Delivery',
            1,
            %s,
            0,
            NOW(),
            NOW()
        );

    END LOOP;
END $$;
"""

env.cr.execute(sql, (ORDER_COUNT, DELIVERY_PRODUCT_ID, DELIVERY_PRICE))
env.cr.commit()

print(f"Created {ORDER_COUNT} sale orders")
