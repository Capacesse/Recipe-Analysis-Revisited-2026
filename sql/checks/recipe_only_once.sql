-- Every recipe is in the table once
select url, count(*) as times from recipes group by url having times > 1
