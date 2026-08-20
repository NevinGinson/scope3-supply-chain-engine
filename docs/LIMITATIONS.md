# Limitations

Written before anyone asks.

1. **The supplier ledger is synthetic.** It is designed to reproduce realistic Scope 3
   data-quality problems. It is not real company data and no total here is any company's
   footprint.
2. **Emission factors are real open data, but shipped as documented sample subsets.**
   ~88 of EPA's 1,016 NAICS commodities and 23 DEFRA factors. Every row is flagged
   `is_sample_subset = yes`, with the source URL and replacement instructions.
3. **EPA factors are US EEIO / spend-based.** They are US-economy industry averages. Applying
   them to European suppliers is a screening approximation — a German steel supplier's actual
   intensity may differ substantially from the US industry average.
4. **Spend-based estimates are screening-level only.** They tell you where to look, not what a
   supplier actually emits. Two suppliers with identical spend get identical emissions, which is
   obviously wrong and is exactly why primary data matters.
5. **Primary supplier data is better but still needs validation.** A supplier-reported number
   with no methodology behind it is not automatically superior to a well-matched factor.
6. **Double counting can occur** when supplier-specific and spend-based methods are mixed, when
   freight sits inside a goods price and is also invoiced separately, or when Cat 4 and Cat 9 are
   confused. The engine flags these; it cannot resolve them without a human.
7. **Category mapping requires review.** Keyword matching is a first pass, and the crosswalk
   carries an explicit `mapping_confidence` for that reason.
8. **Not an assured corporate GHG inventory.** No assurance, no audit, no verification.
9. **Portfolio tool.** Built to demonstrate the Scope 3 data workflow end to end.

## What would change with real data

Real supplier PCFs would move rows from spend-based to supplier-specific, collapsing the
uncertainty on the biggest suppliers. That is the single highest-value improvement, and the
improvement-priority engine exists to identify exactly which suppliers to ask first.
