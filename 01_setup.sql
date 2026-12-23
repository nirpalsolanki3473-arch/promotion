-- Run python/analysis.py first, then: mysql --local-infile=1 -u root -p < sql/01_setup.sql
CREATE DATABASE IF NOT EXISTS price_watch;
USE price_watch;
DROP TABLE IF EXISTS prices;
CREATE TABLE prices (commodity VARCHAR(40), month DATE, price DECIMAL(8,2),
  mom_pct DOUBLE NULL, yoy_pct DOUBLE NULL, avg_12m DOUBLE NULL, alert TINYINT,
  PRIMARY KEY (commodity, month));
LOAD DATA LOCAL INFILE 'outputs/prices_clean.csv' INTO TABLE prices
FIELDS TERMINATED BY ',' LINES TERMINATED BY '\n' IGNORE 1 LINES
(commodity, month, price, @m, @y, @a, alert)
SET mom_pct=NULLIF(@m,''), yoy_pct=NULLIF(@y,''), avg_12m=NULLIF(@a,'');
