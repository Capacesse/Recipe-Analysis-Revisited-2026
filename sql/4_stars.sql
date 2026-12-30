-- How much of a recipe's average is luck?
-- With n ratings, the averages of different recipes vary by (variance between recipes) + (variance between people) / n.
-- A straight line through the squared deviations gives both numbers.
create or replace table noise as
with centred as (
    select 1.0 / ratings as one_over_n, power(stars - avg(stars) over (), 2) as squared_deviation, avg(stars) over () as average
    from ratings
)
select
    any_value(average) as average,
    regr_slope(squared_deviation, one_over_n) as variance_between_people,
    regr_intercept(squared_deviation, one_over_n) as variance_between_recipes,
    variance_between_people / variance_between_recipes as weight  -- so many ratings are half luck, half recipe
from centred;

-- Fair stars: an average of few ratings is pulled towards the average of all recipes.
-- A recipe counts here if it has at least 10 ratings, like in the group project, but by its real number of ratings.
create or replace table reliable as
select
    d.*,
    r.stars,
    r.shown,
    r.ratings,
    r.popular,
    (n.weight * n.average + r.ratings * r.stars) / (n.weight + r.ratings) as fair_stars,
    d.minutes <= 30 as quick,
    d.ingredients <= 10 as simple
from dishes d
join ratings r using (url)
cross join noise n
where r.ratings >= 10 and d.minutes > 0;
