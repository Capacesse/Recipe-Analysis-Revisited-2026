-- One row per recipe, from both files.
-- The group joined the second file to the first one, which silently dropped every recipe that is only in the second file.
create or replace table recipes as
select a.*, c.country as cuisine
from all_recipes a
left join cuisines c using (url)
union all by name
select c.* exclude (country), c.country as cuisine
from cuisines c
anti join all_recipes a using (url);
