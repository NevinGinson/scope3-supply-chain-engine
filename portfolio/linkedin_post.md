# LinkedIn post

## Carousel caption (attach the 5 slides from /linkedin, in order)

> Everyone talks about Scope 3 being 70–90% of a company's footprint. Fewer people talk about what
> the data actually looks like when it arrives.
>
> I built a Scope 3 pipeline to find out, and the messy part turned out to be the whole project.
>
> The test dataset I built has 936 supplier transactions with the problems a real procurement
> export has: the same supplier written 123 different ways, 56 rows with no currency, 47 with no
> spend, 19 duplicate invoices, units switching between kg / t / to / tonnes in one column, and a
> handful of suppliers who sent real product carbon footprints that need completely different
> handling from the other 900 rows.
>
> The engine cleans all of that, converts currencies to the emission factors' base year (2022 USD —
> skipping the inflation adjustment is a surprisingly common error), matches each line to a real
> emission factor, and then applies the GHG Protocol method hierarchy: supplier-specific data
> first, then activity-based, then spend-based, then honestly marking rows it can't resolve.
>
> Two things I'm glad I built in:
>
> → **It doesn't trust "primary data" blindly.** A supplier-reported number implying more than
> 20 kg CO₂e per dollar gets rejected — EPA's most carbon-intensive commodity is cement at 3.92,
> so anything above that is a unit error, not data.
>
> → **176 double-counting warnings.** Duplicate invoices, freight billed inside a goods price *and*
> separately, upstream/downstream transport confusion. The engine flags them rather than silently
> "fixing" them, because whether freight is in a supplier's price is a question about a contract,
> not about data.
>
> The result: 2.1% of emissions from primary data, ±46% uncertainty on the total, and an
> improvement engine that ranks suppliers by *removable uncertainty* rather than emissions — 98.7%
> of it sits in just 20 supplier-category groups. That's who you call first.
>
> Real emission factors throughout (US EPA v1.3, UK DEFRA). The supplier ledger is synthetic and
> labelled as such everywhere — the point was to build the pipeline, not to pretend I have a real
> company's spend data.
>
> Python, Streamlit, 82 tests. Code and full methodology on GitHub (link in the comments).
>
> #Scope3 #CarbonAccounting #CSRD #Sustainability #ESG #DataEngineering #Python

## Notes
- Lead with the **data problem**, not the tech. That's what carbon-accounting people recognise.
- Slide 1 (the list of what's wrong with the ledger) is the hook — it's instantly familiar to
  anyone who has opened a real procurement export.
- GitHub link in the **first comment**, not the post body.
- #Scope3 and #CSRD are the tags recruiters in this space follow.
