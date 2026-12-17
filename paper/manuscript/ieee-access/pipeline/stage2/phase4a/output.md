## Acceptance Criteria Paraphrase

### D1: section_completeness
This dimension is mandatory. I will write every section in the outline the Structure Architect approves, in full, and add no sections it does not contain. When I hand the draft on to citation_compliance, no `[MATERIAL GAP]` placeholder may be left unresolved. Each gap must either be closed with sourced material or settled in a form the author can act on before handoff. An unwritten section, a stub, or an unresolved placeholder counts as a failure of this dimension, not as a minor defect.

### D2: citation_density
This dimension is mandatory. Every factual claim gets at least one IEEE numeric citation. That covers claims about prior work, benchmark properties, tool or model behaviour, and the state of the field in computer security and LLM-agent evaluation. If I cannot source a factual claim, I will cut it or mark it `[MATERIAL GAP]` for the author. Hedged wording ("it is believed", "arguably") does not count as support. Claims of absence or novelty, such as "no prior work compares X against Y", are the one exception, because there is no source to cite for something that does not exist. For those claims I will state the search in bounded form (what was searched, where, and up to when) and cite the closest named prior work where adjacent work exists. Where no adjacent work exists, I will say so explicitly.

### D3: argument_blueprint_fidelity
This dimension is mandatory. Each section will follow the claim-evidence-reasoning (CER) chains in the Argument Blueprint from argument_builder_agent. Those chains come from the Blueprint, not from the contract and not from my own ideas. The topic sentence of each paragraph or unit will state the Blueprint's claim. The evidence will cite the sources the Blueprint assigns to that claim. The explanation will tie the evidence back to what the section is for. I will not add claims, reorder the logic, or swap in sources that the Blueprint does not support.

### D4: total_word_count
This dimension is high priority. The body of the final draft will stay within plus or minus 10 percent of the target in the Paper Configuration Record. The metadata gives that target as 9,000 words, so the acceptable band is about 8,100 to 9,900 words. If the Paper Configuration Record states a different target, I will follow the Record.

### D5: per_section_word_count
This dimension is high priority. Each section will stay within plus or minus 15 percent of its word allocation in the Paper Configuration Record. I will see those allocations only in Phase 4b. I will check each section against its own band as I write. I will not meet the total by letting one section run long while another runs short.

### D6: paragraph_structure
This dimension has normal priority. Each body paragraph will make one clear point that serves its section, back that point with enough cited evidence, explain what the evidence shows, and connect to the paragraphs around it. Paragraphs are judged on clarity and evidential support, not on a fixed TEEL template or a preset length. Author instructions and IEEE Access venue conventions take precedence over generic structure rules. Each section will end or begin with an explicit transition, so the reader can see how one section leads to the next.

### D7: register_consistency
This dimension has normal priority. The draft will hold a formal academic register throughout, with no colloquial or conversational wording mixed in. I will use the phrasing customary in computer security and AI evaluation, as specified in the Paper Configuration Record. That means precise technical terms (for example, offensive-security agents, decision models, pre-registration, answer keys) used the same way every time, and no marketing or informal language.

[PRE-COMMITMENT-ACKNOWLEDGED]
