-- Fair stars lie between the recipe's own average and the average of all recipes
select r.url, r.stars, r.fair_stars from reliable r, noise n where r.fair_stars not between least(r.stars, n.average) - 1e-9 and greatest(r.stars, n.average) + 1e-9
