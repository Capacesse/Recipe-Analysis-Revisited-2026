-- Work cannot take longer than the total time. Eleven recipes break this through typing errors, such as 3,000 minutes in the oven.
select count(*) as recipes from dishes where minutes > 0 and minutes_of_work > minutes having recipes > 11
