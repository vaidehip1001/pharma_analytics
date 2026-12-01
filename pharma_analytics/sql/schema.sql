-- ============================================================
-- 📦 PART 3: MySQL Database Schema
-- ============================================================
-- Project: Pharmaceutical Sales & Demand Analysis System
-- Company: Lupin Limited (Simulated)
-- Database: pharma_analytics
-- Tables: medicines, regions, suppliers, distributors,
--         sales, inventory
-- ============================================================

CREATE DATABASE IF NOT EXISTS pharma_analytics
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE pharma_analytics;

-- ─────────────────────────────────────────────
-- TABLE 1: regions
-- Stores all geographic sales regions
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS regions (
    region_id   INT AUTO_INCREMENT PRIMARY KEY,
    region_name VARCHAR(50) NOT NULL UNIQUE,
    zone        VARCHAR(20),
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ─────────────────────────────────────────────
-- TABLE 2: suppliers
-- Stores pharmaceutical supplier/manufacturer info
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS suppliers (
    supplier_id   INT AUTO_INCREMENT PRIMARY KEY,
    supplier_name VARCHAR(100) NOT NULL UNIQUE,
    contact_email VARCHAR(100),
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ─────────────────────────────────────────────
-- TABLE 3: medicines
-- Master table for all pharmaceutical products
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS medicines (
    medicine_id   VARCHAR(10)  PRIMARY KEY,
    medicine_name VARCHAR(100) NOT NULL,
    category      VARCHAR(50)  NOT NULL,
    unit_price    DECIMAL(10,2) NOT NULL,
    supplier_id   INT,
    FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id)
        ON UPDATE CASCADE ON DELETE SET NULL
);

-- ─────────────────────────────────────────────
-- TABLE 4: distributors
-- Stores distributor details linked to regions
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS distributors (
    distributor_id   INT AUTO_INCREMENT PRIMARY KEY,
    distributor_name VARCHAR(100) NOT NULL,
    region_id        INT,
    FOREIGN KEY (region_id) REFERENCES regions(region_id)
        ON UPDATE CASCADE ON DELETE SET NULL
);

-- ─────────────────────────────────────────────
-- TABLE 5: sales
-- Core transactional table — every sale record
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS sales (
    sale_id        VARCHAR(10)  PRIMARY KEY,
    medicine_id    VARCHAR(10)  NOT NULL,
    region_id      INT          NOT NULL,
    distributor_id INT,
    sales_date     DATE         NOT NULL,
    month          TINYINT      NOT NULL,
    year           SMALLINT     NOT NULL,
    quarter        VARCHAR(2)   NOT NULL,
    quantity_sold  INT          NOT NULL,
    unit_price     DECIMAL(10,2) NOT NULL,
    revenue        DECIMAL(12,2) NOT NULL,
    FOREIGN KEY (medicine_id)    REFERENCES medicines(medicine_id)    ON UPDATE CASCADE,
    FOREIGN KEY (region_id)      REFERENCES regions(region_id)        ON UPDATE CASCADE,
    FOREIGN KEY (distributor_id) REFERENCES distributors(distributor_id) ON UPDATE CASCADE ON DELETE SET NULL,
    INDEX idx_sales_date    (sales_date),
    INDEX idx_medicine      (medicine_id),
    INDEX idx_region        (region_id),
    INDEX idx_year_month    (year, month)
);

-- ─────────────────────────────────────────────
-- TABLE 6: inventory
-- Tracks stock levels per medicine per sale record
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS inventory (
    inventory_id     INT AUTO_INCREMENT PRIMARY KEY,
    sale_id          VARCHAR(10) UNIQUE,
    medicine_id      VARCHAR(10) NOT NULL,
    stock_available  INT         NOT NULL,
    reorder_level    INT         NOT NULL,
    stock_status     VARCHAR(20) NOT NULL DEFAULT 'Adequate',
    expiry_date      DATE,
    last_updated     TIMESTAMP   DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (medicine_id) REFERENCES medicines(medicine_id) ON UPDATE CASCADE,
    FOREIGN KEY (sale_id)     REFERENCES sales(sale_id)         ON UPDATE CASCADE ON DELETE SET NULL,
    INDEX idx_inv_medicine (medicine_id),
    INDEX idx_stock_status (stock_status)
);

-- ============================================================
-- 📊 BUSINESS INTELLIGENCE SQL QUERIES
-- ============================================================

-- Q1: Top 10 Best-Selling Medicines by Revenue
-- SELECT m.medicine_name, m.category,
--        SUM(s.quantity_sold) AS total_qty,
--        SUM(s.revenue)       AS total_revenue
-- FROM sales s JOIN medicines m USING(medicine_id)
-- GROUP BY m.medicine_id, m.medicine_name, m.category
-- ORDER BY total_revenue DESC LIMIT 10;

-- Q2: Region-wise Total Revenue
-- SELECT r.region_name,
--        SUM(s.quantity_sold) AS total_qty,
--        SUM(s.revenue)       AS total_revenue,
--        COUNT(s.sale_id)     AS total_transactions
-- FROM sales s JOIN regions r USING(region_id)
-- GROUP BY r.region_name
-- ORDER BY total_revenue DESC;

-- Q3: Monthly Revenue Trend
-- SELECT year, month,
--        SUM(revenue) AS monthly_revenue,
--        SUM(quantity_sold) AS monthly_qty
-- FROM sales
-- GROUP BY year, month
-- ORDER BY year, month;

-- Q4: Category-wise Performance
-- SELECT m.category,
--        COUNT(DISTINCT m.medicine_id) AS num_medicines,
--        SUM(s.quantity_sold) AS total_qty,
--        SUM(s.revenue)       AS total_revenue
-- FROM sales s JOIN medicines m USING(medicine_id)
-- GROUP BY m.category ORDER BY total_revenue DESC;

-- Q5: Low Stock Medicines (below reorder level)
-- SELECT m.medicine_name, m.category,
--        i.stock_available, i.reorder_level,
--        (i.reorder_level - i.stock_available) AS shortage_qty
-- FROM inventory i JOIN medicines m USING(medicine_id)
-- WHERE i.stock_status = 'Low Stock'
-- ORDER BY shortage_qty DESC;

-- Q6: Distributor Performance
-- SELECT d.distributor_name, r.region_name,
--        COUNT(s.sale_id) AS num_sales,
--        SUM(s.revenue)   AS total_revenue
-- FROM sales s
-- JOIN distributors d USING(distributor_id)
-- JOIN regions r ON d.region_id = r.region_id
-- GROUP BY d.distributor_name, r.region_name
-- ORDER BY total_revenue DESC LIMIT 10;

-- Q7: Seasonal Revenue by Quarter
-- SELECT year, quarter,
--        SUM(revenue) AS quarterly_revenue
-- FROM sales
-- GROUP BY year, quarter
-- ORDER BY year, quarter;

-- Q8: Medicines Expiring Within 90 Days
-- SELECT m.medicine_name, i.stock_available,
--        i.expiry_date,
--        DATEDIFF(i.expiry_date, CURDATE()) AS days_to_expiry
-- FROM inventory i JOIN medicines m USING(medicine_id)
-- WHERE i.expiry_date <= DATE_ADD(CURDATE(), INTERVAL 90 DAY)
-- ORDER BY days_to_expiry;
