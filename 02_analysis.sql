USE price_watch;
-- Q1. Yearly average price of onion and potato (2024 covers Jan-Sep)
SELECT commodity, YEAR(month) AS yr, ROUND(AVG(price),2) AS avg_price
FROM prices WHERE commodity IN ('Onion','Potato') GROUP BY commodity, yr ORDER BY commodity, yr;
-- Q2. Biggest one-month price jumps (window function)
WITH c AS (SELECT commodity, month, price,
  LAG(price) OVER (PARTITION BY commodity ORDER BY month) AS prev FROM prices)
SELECT commodity, month, prev, price, ROUND((price/prev-1)*100,1) AS jump_pct
FROM c WHERE prev IS NOT NULL ORDER BY jump_pct DESC LIMIT 10;
-- Q3. Commodities on alert in the latest month
SELECT commodity, price, ROUND(avg_12m,2) AS avg_12m FROM prices
WHERE alert=1 AND month=(SELECT MAX(month) FROM prices);
-- Q4. Price rise from first to latest month
SELECT a.commodity, a.price AS first_price, b.price AS latest_price,
  ROUND((b.price/a.price-1)*100,1) AS rise_pct
FROM prices a JOIN prices b USING (commodity)
WHERE a.month=(SELECT MIN(month) FROM prices) AND b.month=(SELECT MAX(month) FROM prices)
ORDER BY rise_pct DESC;
