# Module 2: Requirements Verification Questions

## Question 1: Rule text boundaries
When parsing a rule (like FIN-001), should the text include:

A. Everything from the heading line to just before the next heading (excluding blockquotes)  
B. Everything from the heading line to just before the next heading (including blockquotes that are part of the rule)  
C. Only the paragraph text, excluding all blockquotes  
D. Other (please describe)

**Recommended:** B  
**Why:** The handbook shows rules with bullet lists inside blockquotes (like the grade limits in FIN-001). These are essential parts of the rule, not separate sections.

[Answer]: B, The handbook shows rules with bullet lists inside blockquotes (like the grade limits in FIN-001). These are essential parts of the rule, not separate sections.

## Question 2: Score calculation from Chroma
When Chroma returns a cosine distance d, the score should be:

A. 1 - d, clamped between 0 and 1  
B. max(0, 1 - d) to ensure non-negative  
C. (1 - d) without any clamping (could be negative or > 1)  
D. Other (please describe)

**Recommended:** A  
**Why:** Cosine distance is normally 0 to 2, so 1-d gives 1 (identical) to -1 (opposite). Clamping to [0,1] handles any numerical edge cases and gives an intuitive similarity percentage.

[Answer]:A, 1 minus the cosine distance, kept between 0 and 1.

## Question 3: Rule ID extraction order
When the reply says "Per FIN-001 and FIN-003, see also FIN-001 again", should found_rule_ids return:

A. ["FIN-001", "FIN-003"] - each ID once, in first-mention order  
B. ["FIN-001", "FIN-003", "FIN-001"] - preserving repeats  
C. ["FIN-001"] - only the first ID mentioned  
D. Other (please describe)

**Recommended:** A  
**Why:** Deduplication makes sense for a citations list, and "in the order the reply first names them" suggests first occurrence matters, not repeats.

[Answer]:A, Each ID once, in the order the reply first names it, and only IDs the search returned. Plain Python, no AI call.

## Question 4: Handling whitespace in rule text
Should the text field for each rule:

A. Strip leading and trailing whitespace only  
B. Preserve all original whitespace exactly as in the source  
C. Normalize internal whitespace (collapse multiple spaces/newlines)  
D. Other (please describe)

**Recommended:** A  
**Why:** Trimming edges is standard (the test file and your note say "with spaces trimmed"). Internal formatting should stay intact for readability.

[Answer]: A, Trimming edges is standard (the test file and your note say "with spaces trimmed"). Internal formatting should stay intact for readability.

## Question 5: Empty or malformed rules
If the handbook has a heading that matches RULE_ID_PATTERN but has no text before the next heading:

A. Include it with empty text field  
B. Skip it entirely  
C. Raise an error  
D. Other (please describe)

**Recommended:** A  
**Why:** The pattern matched, so it's a valid rule structure. Empty text is better than failing or silently dropping data. The handbook download could change.

[Answer]:

## Question 6: Case-sensitive rule ID matching
When found_rule_ids() searches for rule IDs in the reply, should it match:

A. Case-insensitively (fin-001 matches FIN-001)  
B. Case-sensitively, exact match only (FIN-001 matches FIN-001)  
C. Normalize to uppercase before matching  
D. Other (please describe)

**Recommended:** B  
**Why:** The given RULE_ID pattern in handbook_search.py is `[A-Z]+-\d{3}`, which only matches uppercase. Gemini should return properly formatted IDs, and exact matching prevents false positives.

[Answer]:

## Assumptions

1. **The RULE_ID_PATTERN is correct as given**: `### \*\*([A-Z]+-\d{3}) (.+?)\*\*` matches headings like `### **FIN-001 Meals**` after cleaning. I will not modify it.

2. **Chroma's query() returns results in best-match order**: The collection uses cosine distance, and query() returns the closest matches first.

3. **TOP_K=5 is sufficient**: The constant in handbook_search.py limits results to 5 passages, which is enough for context without overwhelming the LLM.

4. **The handbook structure is stable**: Each rule starts with a level-3 heading matching the pattern, followed by its content, then the next heading or end of file.

5. **Rule IDs in replies are always uppercase with hyphen**: The regex `\b[A-Z]+-\d{3}\b` will find rule IDs in Gemini's replies reliably.

6. **No nested or multi-part rules**: Each rule is a single continuous section. There are no sub-rules or rule parts scattered across the handbook.
