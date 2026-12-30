-- After the repair, every average is possible with its number of ratings
select url, stars, ratings from ratings where abs(round(stars * ratings) / ratings - stars) > 0.05 + 1e-9
