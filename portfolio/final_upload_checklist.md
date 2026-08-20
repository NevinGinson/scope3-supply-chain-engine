# Final upload checklist

Everything is built. These are the steps only you can do.

## 1. Create the GitHub repo — ACTION
```bash
cd scope3-engine
git init && git add . && git commit -m "Scope 3 Supply-Chain Emissions Engine"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/scope3-supply-chain-emissions-engine.git
git push -u origin main
```
- Description: use the one-liner in `portfolio/recruiter_pitch.md`
- Topics: `scope3` `carbon-accounting` `ghg-protocol` `csrd` `sustainability` `esg` `streamlit` `python`

## 2. Check it renders — ACTION
- [ ] README displays, hero image loads
- [ ] `figures/` images load
- [ ] the synthetic-data disclaimer is visible near the top

## 3. Post on LinkedIn — ACTION
- Caption from `portfolio/linkedin_post.md`
- Attach the 5 slides from `linkedin/` in order (01→05)
- GitHub link in the **first comment**
- Optionally add `linkedin_featured_square.png` to your Featured section

## 4. CV — ACTION
- Pick a bullet set from `portfolio/cv_bullets.md` (German version for the Lebenslauf)

## Already done
- [x] 936-row synthetic ledger, all 15 categories, realistic mess
- [x] Real EPA v1.3 + DEFRA factor tables (documented sample subsets)
- [x] 10 engines: cleaning, currency, units, matching, calculation, primary/secondary,
      data quality, double-counting, uncertainty, improvement
- [x] 12-page Streamlit dashboard, every page execution-tested
- [x] 6 figures + 8 dashboard screenshots + hero + square + 5 carousels (exact sizes)
- [x] 9 docs (methodology, calculation, primary/secondary, data quality, double-counting,
      data sources, limitations, validation, how-to-run)
- [x] 82 tests + 33-check validation harness
- [x] README, PROJECT_STATUS, LICENSE, .gitignore, config.py

## Keep OFF the public repo
- `portfolio/interview_talking_points.md` — already in `.gitignore`, so a normal `git add .`
  will skip it.

## The honesty sentence — keep it exactly
> Synthetic procurement dataset designed to reproduce realistic Scope 3 data-quality problems,
> processed using real open emission-factor sources.

It's on every dashboard page and at the top of the README. It's why the project is credible.
Don't soften it, and don't let a recruiter's enthusiasm turn it into "I calculated a company's
Scope 3 footprint."
