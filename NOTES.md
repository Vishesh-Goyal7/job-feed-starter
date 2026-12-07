Experience ranges used the upper number, hiding eligible fresher jobs. Now the minimum is used.
City aliases and duplicate keys were case-sensitive. Now whitespace, casing and city aliases are normalised.
Duplicates use company + title + canonical city but URL tracking parameters do not affect identity.
The first duplicate wins, preserving starter behavior even when later copies disagree on experience or date.
Added search with optional city/title filters, fresher toggle and newest-first ordering.
Feed/search return normalised copies without mutating input. Default data loading works outside the project directory.
Added JSON API routes and Vercel serverless entrypoints; static frontend and API share one deployment.
Added backend regression tests. The supplied tests remain unchanged.
Discarded no source data. Duplicate records are omitted only from returned results.
Added responsive API-driven frontend and Vercel configuration; local checks pass, live deployment is pending.
