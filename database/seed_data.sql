USE supermarket_pos;

SET NAMES utf8mb4;

SET @sql = IF(
    (SELECT COUNT(*)
     FROM INFORMATION_SCHEMA.COLUMNS
     WHERE TABLE_SCHEMA = DATABASE()
       AND TABLE_NAME = 'invoices'
       AND COLUMN_NAME = 'subtotal_amount') = 0,
    'ALTER TABLE invoices ADD COLUMN subtotal_amount DECIMAL(12,2) NOT NULL DEFAULT 0 AFTER customer_id',
    'SELECT 1'
);
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @sql = IF(
    (SELECT COUNT(*)
     FROM INFORMATION_SCHEMA.COLUMNS
     WHERE TABLE_SCHEMA = DATABASE()
       AND TABLE_NAME = 'invoices'
       AND COLUMN_NAME = 'discount_amount') = 0,
    'ALTER TABLE invoices ADD COLUMN discount_amount DECIMAL(12,2) NOT NULL DEFAULT 0 AFTER subtotal_amount',
    'SELECT 1'
);
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @sql = IF(
    (SELECT COUNT(*)
     FROM INFORMATION_SCHEMA.COLUMNS
     WHERE TABLE_SCHEMA = DATABASE()
       AND TABLE_NAME = 'invoices'
       AND COLUMN_NAME = 'discount_percent') = 0,
    'ALTER TABLE invoices ADD COLUMN discount_percent DECIMAL(5,2) NOT NULL DEFAULT 0 AFTER discount_amount',
    'SELECT 1'
);
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @sql = IF(
    (SELECT COUNT(*)
     FROM INFORMATION_SCHEMA.COLUMNS
     WHERE TABLE_SCHEMA = DATABASE()
       AND TABLE_NAME = 'invoices'
       AND COLUMN_NAME = 'status') = 0,
    'ALTER TABLE invoices ADD COLUMN status ENUM(''pending'',''paid'',''cancelled'') NOT NULL DEFAULT ''paid'' AFTER payment_method',
    'SELECT 1'
);
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @sql = IF(
    (SELECT COUNT(*)
     FROM INFORMATION_SCHEMA.COLUMNS
     WHERE TABLE_SCHEMA = DATABASE()
       AND TABLE_NAME = 'users'
       AND COLUMN_NAME = 'email') = 0,
    'ALTER TABLE users ADD COLUMN email VARCHAR(255) UNIQUE AFTER full_name',
    'SELECT 1'
);
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

INSERT INTO users (username, password, full_name, email, role)
VALUES
    ('admin', 'pbkdf2_sha256$260000$YWRtaW4tc2VlZC1zYWx0IQ$i1HNtNSkkNV_mcZJdXoyFePgHCkFi5ldLu3flsxe6HM', 'Admin User', 'admin@example.com', 'admin'),
    ('staff', 'pbkdf2_sha256$260000$c3RhZmYtc2VlZC1zYWx0IQ$Rr93qgpld0pVpcgwhgavZ151F9eJ4QIcSGdStDFe9bQ', 'Staff User', 'staff@example.com', 'staff')
ON DUPLICATE KEY UPDATE
    password = VALUES(password),
    full_name = VALUES(full_name),
    email = VALUES(email),
    role = VALUES(role);

INSERT INTO categories (name)
VALUES
    ('Đồ uống'),
    ('Sữa'),
    ('Mì ăn liền'),
    ('Bánh kẹo'),
    ('Thực phẩm khô'),
    ('Gia vị'),
    ('Đồ gia dụng'),
    ('Chăm sóc cá nhân')
ON DUPLICATE KEY UPDATE
    name = VALUES(name);

INSERT INTO products (
    product_code,
    name,
    category_id,
    cost_price,
    price,
    quantity,
    min_quantity,
    status
)
VALUES
    ('SP001', 'Coca Cola', (SELECT id FROM categories WHERE name = 'Đồ uống'), 7000, 10000, 160, 20, 'active'),
    ('SP002', 'Mì Hảo Hảo', (SELECT id FROM categories WHERE name = 'Mì ăn liền'), 3000, 4500, 260, 30, 'active'),
    ('SP003', 'Sữa TH True Milk', (SELECT id FROM categories WHERE name = 'Sữa'), 25000, 32000, 80, 15, 'active'),
    ('SP004', 'Nước suối Lavie 500ml', (SELECT id FROM categories WHERE name = 'Đồ uống'), 3500, 6000, 180, 30, 'active'),
    ('SP005', 'Trà xanh Không Độ', (SELECT id FROM categories WHERE name = 'Đồ uống'), 6500, 11000, 120, 20, 'active'),
    ('SP006', 'Sữa chua Vinamilk', (SELECT id FROM categories WHERE name = 'Sữa'), 5000, 8000, 65, 20, 'active'),
    ('SP007', 'Bánh Oreo', (SELECT id FROM categories WHERE name = 'Bánh kẹo'), 8500, 13000, 75, 20, 'active'),
    ('SP008', 'Kẹo Alpenliebe', (SELECT id FROM categories WHERE name = 'Bánh kẹo'), 12000, 18000, 9, 15, 'active'),
    ('SP009', 'Gạo ST25 5kg', (SELECT id FROM categories WHERE name = 'Thực phẩm khô'), 110000, 145000, 22, 8, 'active'),
    ('SP010', 'Dầu ăn Tường An 1L', (SELECT id FROM categories WHERE name = 'Gia vị'), 36000, 48000, 32, 10, 'active'),
    ('SP011', 'Nước mắm Nam Ngư', (SELECT id FROM categories WHERE name = 'Gia vị'), 24000, 35000, 27, 10, 'active'),
    ('SP012', 'Đường Biên Hòa 1kg', (SELECT id FROM categories WHERE name = 'Gia vị'), 18000, 26000, 45, 12, 'active'),
    ('SP013', 'Khăn giấy Bless You', (SELECT id FROM categories WHERE name = 'Đồ gia dụng'), 14000, 22000, 8, 12, 'active'),
    ('SP014', 'Nước rửa chén Sunlight', (SELECT id FROM categories WHERE name = 'Đồ gia dụng'), 21000, 32000, 30, 10, 'active'),
    ('SP015', 'Kem đánh răng P/S', (SELECT id FROM categories WHERE name = 'Chăm sóc cá nhân'), 19000, 29000, 24, 10, 'active'),
    ('SP016', 'Dầu gội Clear 370g', (SELECT id FROM categories WHERE name = 'Chăm sóc cá nhân'), 64000, 89000, 18, 8, 'active')
ON DUPLICATE KEY UPDATE
    name = VALUES(name),
    category_id = VALUES(category_id),
    cost_price = VALUES(cost_price),
    price = VALUES(price),
    quantity = VALUES(quantity),
    min_quantity = VALUES(min_quantity),
    status = VALUES(status);

INSERT INTO customers (phone, full_name, email, points, rank_level, total_spent, status, created_at)
VALUES
    ('0901234567', 'Nguyễn Văn A', 'vana@example.com', 180, 'silver', 1800000, 'active', DATE_SUB(CURRENT_DATE, INTERVAL 40 DAY)),
    ('0912345678', 'Trần Thị B', 'thib@example.com', 520, 'gold', 5200000, 'active', DATE_SUB(CURRENT_DATE, INTERVAL 20 DAY)),
    ('0923456789', 'Lê Minh C', 'minhc@example.com', 82, 'bronze', 820000, 'active', DATE_SUB(CURRENT_DATE, INTERVAL 9 DAY)),
    ('0934567890', 'Phạm Thu D', 'thud@example.com', 760, 'diamond', 7600000, 'active', DATE_SUB(CURRENT_DATE, INTERVAL 5 DAY)),
    ('0945678901', 'Hoàng Anh E', 'anhe@example.com', 310, 'gold', 3100000, 'active', DATE_SUB(CURRENT_DATE, INTERVAL 2 DAY)),
    ('0956789012', 'Vũ Ngọc F', 'ngocf@example.com', 0, 'bronze', 0, 'active', DATE_SUB(CURRENT_DATE, INTERVAL 1 DAY))
ON DUPLICATE KEY UPDATE
    full_name = VALUES(full_name),
    email = VALUES(email),
    points = VALUES(points),
    rank_level = VALUES(rank_level),
    total_spent = VALUES(total_spent),
    status = VALUES(status),
    created_at = VALUES(created_at);

INSERT INTO loyalty_settings (rank_level, min_points, discount_percent)
VALUES
    ('bronze', 0, 0.00),
    ('silver', 100, 2.00),
    ('gold', 300, 5.00),
    ('diamond', 700, 10.00)
ON DUPLICATE KEY UPDATE
    min_points = VALUES(min_points),
    discount_percent = VALUES(discount_percent);

SET @admin_id = (SELECT id FROM users WHERE username = 'admin' LIMIT 1);
SET @staff_id = (SELECT id FROM users WHERE username = 'staff' LIMIT 1);

SET @customer_a = (SELECT id FROM customers WHERE phone = '0901234567' LIMIT 1);
SET @customer_b = (SELECT id FROM customers WHERE phone = '0912345678' LIMIT 1);
SET @customer_c = (SELECT id FROM customers WHERE phone = '0923456789' LIMIT 1);
SET @customer_d = (SELECT id FROM customers WHERE phone = '0934567890' LIMIT 1);
SET @customer_e = (SELECT id FROM customers WHERE phone = '0945678901' LIMIT 1);

SET @sp001 = (SELECT id FROM products WHERE product_code = 'SP001' LIMIT 1);
SET @sp002 = (SELECT id FROM products WHERE product_code = 'SP002' LIMIT 1);
SET @sp003 = (SELECT id FROM products WHERE product_code = 'SP003' LIMIT 1);
SET @sp004 = (SELECT id FROM products WHERE product_code = 'SP004' LIMIT 1);
SET @sp005 = (SELECT id FROM products WHERE product_code = 'SP005' LIMIT 1);
SET @sp006 = (SELECT id FROM products WHERE product_code = 'SP006' LIMIT 1);
SET @sp007 = (SELECT id FROM products WHERE product_code = 'SP007' LIMIT 1);
SET @sp008 = (SELECT id FROM products WHERE product_code = 'SP008' LIMIT 1);
SET @sp009 = (SELECT id FROM products WHERE product_code = 'SP009' LIMIT 1);
SET @sp010 = (SELECT id FROM products WHERE product_code = 'SP010' LIMIT 1);
SET @sp011 = (SELECT id FROM products WHERE product_code = 'SP011' LIMIT 1);
SET @sp012 = (SELECT id FROM products WHERE product_code = 'SP012' LIMIT 1);
SET @sp013 = (SELECT id FROM products WHERE product_code = 'SP013' LIMIT 1);
SET @sp014 = (SELECT id FROM products WHERE product_code = 'SP014' LIMIT 1);
SET @sp015 = (SELECT id FROM products WHERE product_code = 'SP015' LIMIT 1);
SET @sp016 = (SELECT id FROM products WHERE product_code = 'SP016' LIMIT 1);

SET SQL_SAFE_UPDATES = 0;

DELETE FROM stock_logs
WHERE note LIKE 'Seed invoice SEED-%'
   OR note LIKE 'Seed import %';

DELETE d
FROM invoice_details d
JOIN invoices i ON i.id = d.invoice_id
WHERE i.invoice_code LIKE 'SEED-%';

DELETE FROM invoices
WHERE invoice_code LIKE 'SEED-%';

INSERT INTO invoices (
    invoice_code,
    user_id,
    customer_id,
    total_amount,
    customer_money,
    change_money,
    payment_method,
    created_at
)
VALUES
    ('SEED-0001', @staff_id, @customer_a, 153000, 153000, 0, 'bank_transfer', DATE_ADD(DATE_SUB(CURRENT_DATE, INTERVAL 9 DAY), INTERVAL 9 HOUR)),
    ('SEED-0002', @staff_id, NULL, 129000, 150000, 21000, 'cash', DATE_ADD(DATE_SUB(CURRENT_DATE, INTERVAL 9 DAY), INTERVAL 16 HOUR)),
    ('SEED-0003', @admin_id, @customer_b, 311000, 311000, 0, 'card', DATE_ADD(DATE_SUB(CURRENT_DATE, INTERVAL 8 DAY), INTERVAL 10 HOUR)),
    ('SEED-0004', @staff_id, @customer_c, 145000, 150000, 5000, 'cash', DATE_ADD(DATE_SUB(CURRENT_DATE, INTERVAL 8 DAY), INTERVAL 18 HOUR)),
    ('SEED-0005', @staff_id, @customer_a, 226000, 226000, 0, 'bank_transfer', DATE_ADD(DATE_SUB(CURRENT_DATE, INTERVAL 7 DAY), INTERVAL 11 HOUR)),
    ('SEED-0006', @admin_id, NULL, 188000, 188000, 0, 'card', DATE_ADD(DATE_SUB(CURRENT_DATE, INTERVAL 7 DAY), INTERVAL 19 HOUR)),
    ('SEED-0007', @staff_id, @customer_c, 219000, 220000, 1000, 'cash', DATE_ADD(DATE_SUB(CURRENT_DATE, INTERVAL 6 DAY), INTERVAL 8 HOUR)),
    ('SEED-0008', @staff_id, @customer_d, 189000, 189000, 0, 'bank_transfer', DATE_ADD(DATE_SUB(CURRENT_DATE, INTERVAL 6 DAY), INTERVAL 15 HOUR)),
    ('SEED-0009', @admin_id, @customer_b, 443000, 443000, 0, 'card', DATE_ADD(DATE_SUB(CURRENT_DATE, INTERVAL 5 DAY), INTERVAL 9 HOUR)),
    ('SEED-0010', @staff_id, NULL, 183000, 200000, 17000, 'cash', DATE_ADD(DATE_SUB(CURRENT_DATE, INTERVAL 5 DAY), INTERVAL 20 HOUR)),
    ('SEED-0011', @staff_id, @customer_e, 276000, 276000, 0, 'bank_transfer', DATE_ADD(DATE_SUB(CURRENT_DATE, INTERVAL 4 DAY), INTERVAL 10 HOUR)),
    ('SEED-0012', @admin_id, @customer_a, 169000, 169000, 0, 'card', DATE_ADD(DATE_SUB(CURRENT_DATE, INTERVAL 4 DAY), INTERVAL 17 HOUR)),
    ('SEED-0013', @staff_id, NULL, 302000, 350000, 48000, 'cash', DATE_ADD(DATE_SUB(CURRENT_DATE, INTERVAL 3 DAY), INTERVAL 12 HOUR)),
    ('SEED-0014', @staff_id, @customer_d, 293000, 293000, 0, 'bank_transfer', DATE_ADD(DATE_SUB(CURRENT_DATE, INTERVAL 3 DAY), INTERVAL 19 HOUR)),
    ('SEED-0015', @admin_id, @customer_c, 288000, 300000, 12000, 'cash', DATE_ADD(DATE_SUB(CURRENT_DATE, INTERVAL 2 DAY), INTERVAL 9 HOUR)),
    ('SEED-0016', @staff_id, @customer_b, 329000, 329000, 0, 'card', DATE_ADD(DATE_SUB(CURRENT_DATE, INTERVAL 2 DAY), INTERVAL 18 HOUR)),
    ('SEED-0017', @staff_id, @customer_e, 408000, 408000, 0, 'bank_transfer', DATE_ADD(DATE_SUB(CURRENT_DATE, INTERVAL 1 DAY), INTERVAL 11 HOUR)),
    ('SEED-0018', @admin_id, NULL, 353000, 400000, 47000, 'cash', DATE_ADD(DATE_SUB(CURRENT_DATE, INTERVAL 1 DAY), INTERVAL 20 HOUR)),
    ('SEED-0019', @staff_id, @customer_a, 444000, 444000, 0, 'card', DATE_ADD(CURRENT_DATE, INTERVAL 10 HOUR)),
    ('SEED-0020', @staff_id, @customer_d, 519000, 519000, 0, 'bank_transfer', DATE_ADD(CURRENT_DATE, INTERVAL 16 HOUR));

INSERT INTO invoice_details (
    invoice_id,
    product_id,
    quantity,
    price,
    subtotal
)
VALUES
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0001'), @sp001, 6, 10000, 60000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0001'), @sp002, 10, 4500, 45000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0001'), @sp004, 8, 6000, 48000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0002'), @sp003, 2, 32000, 64000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0002'), @sp007, 3, 13000, 39000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0002'), @sp012, 1, 26000, 26000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0003'), @sp009, 1, 145000, 145000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0003'), @sp010, 2, 48000, 96000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0003'), @sp011, 2, 35000, 70000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0004'), @sp002, 12, 4500, 54000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0004'), @sp005, 5, 11000, 55000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0004'), @sp008, 2, 18000, 36000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0005'), @sp003, 4, 32000, 128000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0005'), @sp006, 6, 8000, 48000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0005'), @sp001, 5, 10000, 50000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0006'), @sp014, 2, 32000, 64000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0006'), @sp015, 2, 29000, 58000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0006'), @sp013, 3, 22000, 66000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0007'), @sp002, 18, 4500, 81000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0007'), @sp004, 12, 6000, 72000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0007'), @sp005, 6, 11000, 66000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0008'), @sp016, 1, 89000, 89000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0008'), @sp010, 1, 48000, 48000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0008'), @sp012, 2, 26000, 52000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0009'), @sp009, 2, 145000, 290000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0009'), @sp011, 3, 35000, 105000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0009'), @sp010, 1, 48000, 48000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0010'), @sp001, 10, 10000, 100000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0010'), @sp007, 5, 13000, 65000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0010'), @sp008, 1, 18000, 18000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0011'), @sp003, 5, 32000, 160000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0011'), @sp006, 10, 8000, 80000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0011'), @sp002, 8, 4500, 36000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0012'), @sp014, 3, 32000, 96000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0012'), @sp013, 2, 22000, 44000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0012'), @sp015, 1, 29000, 29000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0013'), @sp005, 12, 11000, 132000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0013'), @sp004, 15, 6000, 90000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0013'), @sp001, 8, 10000, 80000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0014'), @sp009, 1, 145000, 145000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0014'), @sp012, 3, 26000, 78000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0014'), @sp011, 2, 35000, 70000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0015'), @sp002, 20, 4500, 90000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0015'), @sp001, 12, 10000, 120000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0015'), @sp007, 6, 13000, 78000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0016'), @sp016, 2, 89000, 178000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0016'), @sp015, 3, 29000, 87000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0016'), @sp014, 2, 32000, 64000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0017'), @sp003, 8, 32000, 256000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0017'), @sp006, 8, 8000, 64000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0017'), @sp005, 8, 11000, 88000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0018'), @sp010, 3, 48000, 144000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0018'), @sp011, 3, 35000, 105000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0018'), @sp012, 4, 26000, 104000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0019'), @sp001, 15, 10000, 150000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0019'), @sp002, 24, 4500, 108000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0019'), @sp004, 20, 6000, 120000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0019'), @sp005, 6, 11000, 66000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0020'), @sp009, 2, 145000, 290000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0020'), @sp016, 1, 89000, 89000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0020'), @sp014, 3, 32000, 96000),
    ((SELECT id FROM invoices WHERE invoice_code = 'SEED-0020'), @sp013, 2, 22000, 44000);

UPDATE invoices i
JOIN (
    SELECT invoice_id, SUM(subtotal) AS subtotal_amount
    FROM invoice_details
    GROUP BY invoice_id
) d ON d.invoice_id = i.id
SET
    i.subtotal_amount = d.subtotal_amount,
    i.discount_amount = GREATEST(d.subtotal_amount - i.total_amount, 0),
    i.discount_percent = CASE
        WHEN d.subtotal_amount > 0 AND d.subtotal_amount > i.total_amount
            THEN ROUND((d.subtotal_amount - i.total_amount) * 100 / d.subtotal_amount, 2)
        ELSE 0
    END
WHERE i.invoice_code LIKE 'SEED-%'
   OR COALESCE(i.subtotal_amount, 0) = 0;

INSERT INTO stock_logs (product_id, type, quantity, note, created_at)
VALUES
    (@sp001, 'import', 120, 'Seed import đầu kỳ', DATE_ADD(DATE_SUB(CURRENT_DATE, INTERVAL 12 DAY), INTERVAL 8 HOUR)),
    (@sp002, 'import', 180, 'Seed import đầu kỳ', DATE_ADD(DATE_SUB(CURRENT_DATE, INTERVAL 12 DAY), INTERVAL 8 HOUR)),
    (@sp003, 'import', 80, 'Seed import sữa tươi', DATE_ADD(DATE_SUB(CURRENT_DATE, INTERVAL 11 DAY), INTERVAL 9 HOUR)),
    (@sp009, 'import', 30, 'Seed import gạo và thực phẩm khô', DATE_ADD(DATE_SUB(CURRENT_DATE, INTERVAL 10 DAY), INTERVAL 10 HOUR)),
    (@sp013, 'export', 2, 'Seed invoice SEED-0012', DATE_ADD(DATE_SUB(CURRENT_DATE, INTERVAL 4 DAY), INTERVAL 17 HOUR)),
    (@sp002, 'export', 20, 'Seed invoice SEED-0015', DATE_ADD(DATE_SUB(CURRENT_DATE, INTERVAL 2 DAY), INTERVAL 9 HOUR)),
    (@sp003, 'export', 8, 'Seed invoice SEED-0017', DATE_ADD(DATE_SUB(CURRENT_DATE, INTERVAL 1 DAY), INTERVAL 11 HOUR)),
    (@sp011, 'export', 3, 'Seed invoice SEED-0018', DATE_ADD(DATE_SUB(CURRENT_DATE, INTERVAL 1 DAY), INTERVAL 20 HOUR)),
    (@sp001, 'export', 15, 'Seed invoice SEED-0019', DATE_ADD(CURRENT_DATE, INTERVAL 10 HOUR)),
    (@sp009, 'export', 2, 'Seed invoice SEED-0020', DATE_ADD(CURRENT_DATE, INTERVAL 16 HOUR)),
    (@sp014, 'export', 3, 'Seed invoice SEED-0020', DATE_ADD(CURRENT_DATE, INTERVAL 16 HOUR));
