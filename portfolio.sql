-- One client per source row. History ordered April to September 2005.
WITH features AS (
 SELECT c.*, h.months_late,
 CASE WHEN sep >= 2 THEN '3 | Code 2+'
      WHEN sep = 1 THEN '2 | Code 1'
      ELSE '1 | Code <= 0' END AS status_band,
 CASE WHEN aug >= 2 AND sep >= 2 THEN '4 | Both months'
      WHEN sep >= 2 THEN '3 | September only'
      WHEN aug >= 2 THEN '2 | August only'
      ELSE '1 | Neither month' END AS transition_band
 FROM #cards c
 CROSS APPLY (
   SELECT COUNT(*) AS months_late
   FROM (VALUES (apr),(may_code),(jun),(jul),(aug),(sep)) v(code)
   WHERE code >= 2
 ) h
), bands AS (
 SELECT client_id, outcome, credit_limit, dimension, segment
 FROM features
 CROSS APPLY (VALUES ('Status',status_band),('Transition',transition_band),
 ('Frequency',CONCAT(months_late,' months'))) g(dimension,segment)
), totals AS (
 SELECT dimension, segment, COUNT(*) AS clients, SUM(outcome) AS defaults,
 SUM(CAST(credit_limit AS bigint)) AS limits_ntd,
 SUM(CASE WHEN outcome=1 THEN CAST(credit_limit AS bigint) ELSE 0 END) AS flagged_ntd
 FROM bands GROUP BY dimension,segment
)
SELECT *, SUM(defaults) OVER(PARTITION BY dimension) AS portfolio_defaults
FROM totals ORDER BY dimension,segment;
