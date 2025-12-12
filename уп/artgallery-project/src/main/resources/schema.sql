-- Schema for Art Gallery (informational)
CREATE TABLE artists (artist_id BIGINT PRIMARY KEY AUTO_INCREMENT, name VARCHAR(255), bio VARCHAR(2000));
CREATE TABLE exhibitions (exhibition_id BIGINT PRIMARY KEY AUTO_INCREMENT, name VARCHAR(255), start_date VARCHAR(50), end_date VARCHAR(50), location VARCHAR(255));
CREATE TABLE paintings (painting_id BIGINT PRIMARY KEY AUTO_INCREMENT, title VARCHAR(255), year_created INT, price DOUBLE, artist_id BIGINT, exhibition_id BIGINT, status VARCHAR(50));
CREATE TABLE sales (sale_id BIGINT PRIMARY KEY AUTO_INCREMENT, painting_id BIGINT, customer_name VARCHAR(255), sale_date VARCHAR(50), sold_price DOUBLE, seller_id BIGINT);
CREATE TABLE users (user_id BIGINT PRIMARY KEY AUTO_INCREMENT, username VARCHAR(255), password VARCHAR(255), role VARCHAR(100), full_name VARCHAR(255));
-- Foreign keys (informational)
-- paintings.artist_id -> artists.artist_id
-- paintings.exhibition_id -> exhibitions.exhibition_id
-- sales.painting_id -> paintings.painting_id
-- sales.seller_id -> users.user_id
