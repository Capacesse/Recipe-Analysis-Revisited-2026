-- What does a recipe ask of the cook, and is it a main dish?
create or replace table dishes as
select
    r.url,
    r.name,
    r.cuisine,
    -- The total time also contains waiting: homemade wine takes 5 minutes of work and 42 days in total
    r.total_time as minutes,
    r.prep_time + r.cook_time as minutes_of_work,
    greatest(r.total_time - r.prep_time - r.cook_time, 0) as minutes_of_waiting,
    l.lines as ingredients,
    r.calories,
    r.protein,
    r.servings,
    coalesce(
        r.calories between 250 and 1200 and r.protein >= 20  -- per serving, as in the data
        -- Some things have the calories and the protein of a dinner, but are none
        and not regexp_matches(lower(r.name), 'dog food|shake|smoothie|parfait|french toast|waffle|pancake|jerky|souse|pecan pie|(sausage|hamburger) gravy')
        and not regexp_matches(lower(r.name), '\b(marinade|brine|dressing|mayonnaise|salsa|stock|rub|seasoning|mix|dip|popcorn|tapas|squares|poppers|cocktail)( [ivx]+)?$')
        and not (lower(r.name) like '%sauce' and not regexp_matches(lower(r.name), '\b(with|in|and)\b')),
        false
    ) as main_dish
from recipes r
join ingredient_lines l using (url);
