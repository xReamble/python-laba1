SELECT COUNT(*) AS rows FROM interviews;

SELECT h.code, h.label, COUNT(*) AS interviews, AVG(i.bmi5) AS avg_bmi
FROM interviews i
JOIN health_codes h ON i.health_code = h.code
GROUP BY h.code, h.label
ORDER BY h.code;

SELECT state_code, seqno, idate, bmi5
FROM interviews
WHERE idate >= '2011-07-01' AND idate < '2011-07-08'
ORDER BY idate, state_code, seqno;
