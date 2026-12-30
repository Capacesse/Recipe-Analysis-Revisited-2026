-- Every recipe of both files is still there
select url from (select url from all_recipes union select url from cuisines) anti join recipes using (url)
