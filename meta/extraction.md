# Extraction definitions

**Synthetic fixtures only.** This test adapts the conventions described in the KSDC README; it does not contain any source content, speaker identifiers, or statistics from the real corpus.

| Derived field | Definition |
| :--- | :--- |
| Session | Directory directly containing one or more EAF files, found recursively under spoken/ or written/. |
| Language | Initial three lowercase letters in an EAF filename. |
| Origin date | YYYYMMDD segment of the EAF filename; preserve year/month precision where MM or DD is 00, and mark unknown or impossible dates. |
| Source identifier | QID-like segment or legacy filename suffix, not resolved externally. |
| Tokens | Number of whitespace-separated nonempty strings in all nonempty normalized `orth@<SPEAKER>` annotation values. Excludes original-script and translation tiers. This is not language-specific tokenization. |
| Ref annotations | Number of nonempty values in `ref@<SPEAKER>` tiers; a proxy for utterances rather than manually verified units. |
| Contributor codes | Distinct tier suffixes for documented nonempty annotation tiers (ref, orth, orth(orig), ft...). The codes do not establish verified person identities, roles, gender or birth year. |
| Translation | At least one nonempty value in a normalized `ft-<LID>@<SPEAKER>` tier (not an original translation-source tier). |
| Checks | Missing/invalid dates, zero ref annotations, empty normalized text, multiple EAF files in one directory or unreadable EAF. |

All values are counts of available annotations, not assessments of completeness. Sessions with multiple EAFs are flagged and not counted for token/speaker statistics, to avoid possible duplicate counts before understanding their relationships. This example does not validate EAF against an XML schema.

The synthetic source uses legacy-style suffixes `_demoNN` rather than real Wikidata/BibTeX references. The date parser also supports a QID segment in the convention from the actual README. No external API or private data is accessed. Neither original annotation values nor recordings are copied to the generated website. The public test contains synthetic EAF files themselves.

The full corpus snapshot includes the extraction schema version, build time, and source commit. The website filter changes a browser-side view, not the underlying corpus.
