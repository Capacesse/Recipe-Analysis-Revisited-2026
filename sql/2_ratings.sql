-- How many people really rated each recipe?
-- In the data, counts from 1,000 up are cut to the thousands: 20,938 ratings became 20.
create or replace table ratings as
with evidence as (
    select
        r.url,
        r.avg_rating as stars,
        r.total_ratings as shown,
        f.n_ratings as first_version,
        -- 1 rating cannot give an average of 4.5. The nearest possible average is a whole number of stars divided by the number of ratings.
        abs(round(r.avg_rating * r.total_ratings) / r.total_ratings - r.avg_rating) > 0.05 + 1e-9 as impossible_average,
        -- Nobody can write a review without giving a rating
        coalesce(r.reviews > r.total_ratings, false) as more_reviews_than_ratings
    from recipes r
    left join first_version f using (url)
    where r.avg_rating is not null
)
select
    *,
    case
        when first_version >= 1000 then first_version       -- the full count, from the author's first version
        when impossible_average or more_reviews_than_ratings then shown * 1000  -- at least this many
        else shown
    end as ratings,
    ratings >= 1000 as popular
from evidence;
