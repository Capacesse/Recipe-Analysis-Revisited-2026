-- Wherever the full count is known, the data shows its thousands. If this fails, the idea behind the repair is wrong.
select url, shown, first_version from ratings where first_version >= 1000 and shown <> first_version // 1000
