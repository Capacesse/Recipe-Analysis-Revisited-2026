-- The two rules never call a count wrong that the first version of the data confirms
select url, stars, shown, first_version from ratings where (impossible_average or more_reviews_than_ratings) and first_version < 1000
