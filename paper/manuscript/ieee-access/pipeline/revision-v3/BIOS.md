# Author biographies and affiliation addresses (IEEE Access)

Prepared 2026-12-18. Draft for the authors to check. `main.tex` has not been edited.

Every fact below comes from a source listed in the sources table. Anything uncertain or missing is
marked `[CONFIRM: ...]`. Search for `CONFIRM` and resolve every marker before submission. The
markers are plain text and compile as they are, so a leftover one will show up in the PDF.

Format note. In `ieeeaccess.cls`, the environment argument prints the name, so the text starts at
"received ..." (see `template/access-sample.tex`, line 756). A membership grade goes right after the
name argument, e.g. `{Blerim Rexha} (Member, IEEE) received ...`. If the author line should show it
too, use `\IEEEmembership{Member, IEEE}` there. The bios avoid gendered pronouns and use surnames.

---

## 1. Biographies (ready to paste)

### Ilir Osmanaj

```latex
\begin{IEEEbiographynophoto}{Ilir Osmanaj}
received the B.Sc. degree in computer engineering from the University of Prishtina, Kosovo, in 2015,
and the M.Sc. degree in data science from the Technical University of Vienna (TU Wien), Austria, in
2021. Osmanaj is currently pursuing the Ph.D. degree [CONFIRM: field/program] with the
[CONFIRM: Faculty of Electrical and Computer Engineering,] University of Prishtina. Osmanaj is also
Head of AI Engineering at Jupus GmbH, Cologne, Germany, and was previously CTO and co-founder of
Dante AI. Osmanaj's research
interests include LLM-based agents for offensive security, multi-agent architectures for autonomous
API penetration testing, end-to-end exploit verification, and the evaluation of agentic AI systems.
[CONFIRM: IEEE membership grade, if any; otherwise delete]
\end{IEEEbiographynophoto}
```

About 105 words with markers. Notes:
- The B.Sc. and M.Sc. years are completion dates from the CV ("Oct 2012 – Nov 2015" and
  "Oct 2018 – Jan 2021"). The CV gives the M.Sc. institution as "Technical University of Vienna".
  Its official English name is "TU Wien", so both are given. Keep one.
- The CV does not name the faculty of the B.Sc. It says only "University of Prishtina".
  [CONFIRM: add "Faculty of Electrical and Computer Engineering" if that is right.]
- Ph.D. candidacy at the University of Prishtina comes from the task brief. The PhD concept document
  is signed "MSc. Ilir Osmanaj" but does not state an enrolment year or program.
- The research interests come from the PhD concept ("Towards Validated Agentic API Red Teaming:
  Multi-Agent Architectures, End-to-End Exploit Verification, and Adaptive Learning") and from the
  topic of this paper. The CV has no "research interests" section.
- Left out on purpose, but available in the CV if wanted: the co-inventor patent "Conversational
  Persuasion Systems and Methods" (the CV gives no patent number, so [CONFIRM: number] if added).

### Shqiperim Krasniqi

```latex
\begin{IEEEbiographynophoto}{Shqiperim Krasniqi}
received the [CONFIRM: B.Sc.] degree in [CONFIRM: field] from [CONFIRM: institution], in
[CONFIRM: year], and the [CONFIRM: M.Sc.] degree in [CONFIRM: field] from [CONFIRM: institution], in
[CONFIRM: year]. Krasniqi is currently pursuing the Ph.D. degree [CONFIRM: field/program] with the
[CONFIRM: Faculty of Electrical and Computer Engineering,] University of Prishtina, Kosovo.
[CONFIRM: current position and employer, if any.] Krasniqi's research interests include
[CONFIRM: research interests]. [CONFIRM: IEEE membership grade, if any; otherwise delete]
\end{IEEEbiographynophoto}
```

This is a skeleton. **I found no public source for this author**, so nothing can be filled in:
- No ORCID record matched (ORCID public API search on the given name "Shqiperim").
- Crossref has no works under the name.
- Web searches for "Shqiperim Krasniqi" and "Shqipërim Krasniqi" returned only one unrelated
  person (a LinkedIn profile in New York, United States, in construction estimating). It is clearly
  not this author, and none of it was used.
- The author is not listed on kosovacyber.team.
- The uni-pr.edu sites are behind a Cloudflare challenge and could not be read (see "Gaps").

Only the Ph.D. student status at the University of Prishtina comes from the task brief. The author
needs to supply everything else.

### Kastriot Fetahaj

```latex
\begin{IEEEbiographynophoto}{Kastriot Fetahaj}
received the bachelor's degree in computer science from the University of Prishtina, Kosovo, in
[CONFIRM: 2019], and the master's degree in computer science from AAB College, Prishtina, Kosovo, in
2021 [CONFIRM]. Fetahaj is a Coach of the Kosova Cyber Team, the national initiative that selects and
trains young cybersecurity talent for the European Cyber Security Challenge, and is currently Lead
Cybersecurity Engineer at [CONFIRM: Ptera; earlier sources give NOEXIS]. Fetahaj holds the PECB
ISO/IEC 27032 Lead Cybersecurity Manager and ISO/IEC 27001 Lead Auditor certifications
[CONFIRM: still current]. Fetahaj's research interests include [CONFIRM: offensive security, red
teaming, and capture-the-flag competitions with AI-assisted players].
[CONFIRM: IEEE membership grade, if any; otherwise delete]
\end{IEEEbiographynophoto}
```

About 110 words with markers. Notes:
- The degrees come only from a Toptal profile, which looks several years old. It gives the bachelor's
  as "2009 to 2019" with no completion year marked, and the master's as "AAB College ... 2021".
  Confirm both and the exact degree names (e.g., B.Sc./M.Sc.).
- The current employer is unclear. kosovacyber.team (current) gives "Lead CyberSecurity Engineer @
  Ptera". A BSides Prishtina LinkedIn post and the older Toptal profile give NOEXIS (Toptal: "Quality
  Assurance and Security Lead", 2020 to present). A web search summary of the LinkedIn profile names
  The Daily Wire. Ask the author which one is current, and whether it should appear at all, since the
  paper gives Kosova Cyber Team as the affiliation.
- The research interests are inferred, not stated by any source. They are based on the DEF CON 34
  AI Village poster "Don't Block — Bifurcate" (Fetahaj, Kosova Cyber Team; with R. Shala and
  B. Rexha) on fake-flag traps in CTFs, and on a BSides Prishtina talk about a hardware tool for
  physical red-team engagements (known only from a search-result snippet of a LinkedIn post, which
  could not be opened). Hence the CONFIRM marker.

### Blerim Rexha

```latex
\begin{IEEEbiographynophoto}{Blerim Rexha}
(Member, IEEE) received the Dipl.-Ing. degree [CONFIRM: in electrical and computer engineering] from
the Faculty of Electrical and Computer Engineering, University of Prishtina, Kosovo, in 1994, and the
Ph.D. degree in data and web service security from the Institute of Computer Technology, Vienna
University of Technology, Austria, in 2004. During a decade-long tenure in Austria, Rexha worked with
several technology companies, including Siemens AG, Vienna. Rexha is currently a Full Professor with
the Faculty of Electrical and Computer Engineering, University of Prishtina, and Head Coach of the
Kosova Cyber Team. Rexha's research interests include data and web service security, cybersecurity,
digital certificates and electronic identity, and e-government [CONFIRM].
\end{IEEEbiographynophoto}
```

About 108 words. Notes:
- The Ph.D., the Siemens AG detail and the Full Professor position are taken almost word for word from
  Rexha's own bio in two IEEE Access papers from 2025 (sources R1 and R2).
- "(Member, IEEE)": shown in the January 2025 IEEE Access paper (R2), but not in the March 2025 one
  (R1). [CONFIRM: membership is current in 2026 and the grade is Member.]
- Dipl.-Ing. year and institution: from ORCID ("Dipl. Ing (MSc)", Faculty of Electrical and Computer
  Engineering, University of Pristina, 1989–1994). ORCID does not give the field, hence the CONFIRM
  marker. ORCID also gives the Dr. techn. as 1996–2004 at the Institute of Computer Technology, which
  matches the IEEE bios.
- ORCID gives "Full professor" with employment from 2007. It is not clear whether 2007 is the start of
  the professorship or of the employment, so no year is stated in the bio.
- The research interests come from a third-party index (AD Scientific Index) plus the topics of
  Rexha's ORCID works (X.509 certificates and smart cards, national eID, e-government, web and cloud
  security, e-voting privacy). The IEEE bios give only teaching areas ("data, computer, and internet
  security"), so the interests need confirming.
- Pronouns: the IEEE Access bios use "He". Surnames are used here anyway, to match the other bios.

---

## 2. Proposed `\address` lines

```latex
\address[1]{Faculty of Electrical and Computer Engineering, University of Prishtina, 10000 Prishtina, Kosovo (e-mail: ilir.osmanaj@student.uni-pr.edu; shqiperim.krasniqi2@student.uni-pr.edu; blerim.rexha@uni-pr.edu)}
\address[2]{Kosova Cyber Team, [CONFIRM: street address, or omit], 10000 Prishtina, Kosovo [CONFIRM: postal code] (e-mail: kastriot.fetahaj@kosova-cyber-team.com [CONFIRM: domain, see below])}
```

Address 1 (University of Prishtina):
- The faculty name and postal code follow Rexha's own published IEEE Access affiliations: "Faculty
  of Electrical and Computer Engineering, University of Prishtina, 10000 Pristina, Kosovo" (R2) and
  "Faculty of Electrical and Computer Engineering, University of Pristina, 10000 Pristina, Kosovo"
  (R1). Pick one spelling (Prishtina or Pristina) and use it throughout. The university's English name
  is "University of Prishtina", and official documents add "Hasan Prishtina". FIEK is the Albanian
  abbreviation (Fakulteti i Inxhinierisë Elektrike dhe Kompjuterike).
- Street: **not confirmed.** fiek.uni-pr.edu and uni-pr.edu return a Cloudflare "Just a moment..."
  challenge to automated requests, so no official contact page could be read. IEEE Access's own 2025
  papers by this group give no street, so the line above follows them. If a street is wanted,
  [CONFIRM: street address of FIEK from fiek.uni-pr.edu]. I did not use any unverified street name.

Address 2 (Kosova Cyber Team):
- **No street address or postal code is published.** The official site kosovacyber.team lists only
  "Based in: Prishtina, Kosova". The postal code 10000 is Prishtina's general code (used in the IEEE
  Access affiliations above and in the CERT listings for Prishtina). It is not specific to this team.
  Options: (a) leave out the street, "Kosova Cyber Team, 10000 Prishtina, Kosovo"; or (b) if the team
  is hosted at FIEK (its 2026 onboarding was held in the FIEK main auditorium, according to a LinkedIn
  post seen only as a search snippet), use the FIEK address. [CONFIRM with Fetahaj/Rexha.]
- **Email domain warning:** the team's public website is `kosovacyber.team`, and its listed contact
  address is on that domain. `kosova-cyber-team.com` has no DNS A or MX records (checked with `dig`,
  2026-12-18), and an HTTP request to it failed with "ENOTFOUND". Mail to
  kastriot.fetahaj@kosova-cyber-team.com may bounce. [CONFIRM: Fetahaj's correct e-mail address.]

---

## 3. Sources

| # | Fact | Source |
|---|------|--------|
| O1 | Osmanaj: B.Sc. in Computer Engineering, University of Prishtina, Oct 2012 – Nov 2015 | `~/Downloads/Ilir Osmanaj CV.pdf`, `~/Downloads/Ilir_Osmanaj_CV.pdf`, `~/Downloads/Ilir Osmanaj Resume.pdf` (all three agree) |
| O2 | Osmanaj: M.Sc. in Data Science, Technical University of Vienna, Oct 2018 – Jan 2021 | same three files |
| O3 | Osmanaj: Head of AI Engineering, Jupus GmbH, Cologne, Germany, Apr 2025 – present | `Ilir Osmanaj CV.pdf`, `Ilir_Osmanaj_CV.pdf` (the Resume is older and does not list it) |
| O4 | Osmanaj: CTO & Co-Founder, Dante AI (2023–2025); Engineering Manager – Python, Keyo Inc.; Machine Learning Engineer, Zoovu | same CV files |
| O5 | Osmanaj: research topic (agentic API red teaming, multi-agent architectures, end-to-end exploit verification, continual learning); "MSc. Ilir Osmanaj" | `~/Downloads/Phd_Concept_Ilir_Osmanaj.pdf` |
| O6 | Osmanaj: Ph.D. candidate, University of Prishtina | task brief (no document found that states it) |
| K1 | Krasniqi: Ph.D. student, University of Prishtina | task brief only; no public source found |
| F1 | Fetahaj: Coach, Kosova Cyber Team; "Lead CyberSecurity Engineer @ Ptera" | https://kosovacyber.team/ |
| F2 | Fetahaj: affiliation "Kosova Cyber Team" on the DEF CON 34 AI Village poster "Don't Block — Bifurcate" (with R. Shala, B. Rexha) | https://aivillage.org/posters/dont-block-bifurcate/ |
| F3 | Fetahaj: Bachelor's in Computer Science, Universiteti i Prishtinës (2009–2019); Master's in Computer Science, AAB College (2021); PECB ISO/IEC 27032 Lead Cybersecurity Manager, ISO/IEC 27001 Lead Auditor; QA and Security Lead, NOEXIS (2020–) | https://www.toptal.com/developers/resume/kastriot-fetahaj |
| F4 | Fetahaj: "lead cybersecurity engineer" at NOEXIS; BSides Prishtina talk on a hardware tool for physical red teaming | https://www.linkedin.com/posts/bsidesprishtina_today-we-would-like-to-introduce-kastriot-activity-6922214995195756544-ItiI (search-result snippet only; LinkedIn blocks fetching) |
| R1 | Rexha: Ph.D. in data and web service security, Institute of Computer Technology, Vienna University of Technology, 2004; Full Professor, FIEK, University of Pristina; decade in Austria incl. Siemens AG, Vienna; affiliation line "Faculty of Electrical and Computer Engineering, University of Pristina, 10000 Pristina, Kosovo" | A. Musa, K. Vishi, E. Martiri, B. Rexha, *IEEE Access* 13 (2025), https://doi.org/10.1109/ACCESS.2025.3551095 (open-access PDF, author bio and affiliation read) |
| R2 | Rexha: same bio, with "(Member, IEEE)"; affiliation line "Faculty of Electrical and Computer Engineering, University of Prishtina, 10000 Pristina, Kosovo" | R. Thaqi, B. Krasniqi, A. Mazrekaj, B. Rexha, *IEEE Access* 13 (2025), https://doi.org/10.1109/ACCESS.2025.3529636 (open-access PDF read) |
| R3 | Rexha: Dipl. Ing (MSc), FIEK, University of Pristina, 1989–1994; Dr. techn. (PhD), Institute of Computer Technology, Vienna University of Technology, 1996–2004; Full professor, FIEK, University of Prishtina, 2007– | ORCID 0000-0002-3428-7666, https://orcid.org/0000-0002-3428-7666 (public API) |
| R4 | Rexha: research topics (X.509/smart cards, national eID, e-government, web/cloud security, e-voting) | ORCID works list (R3), 32 works |
| R5 | Rexha: research interests "data security, cyber security, digital certificates, e-government, software engineering" (third-party, auto-generated) | https://adscientificindex.com/scientist/blerim-rexha/4489821/ (search-result summary only) |
| R6 | Rexha: Head Coach, Kosova Cyber Team; the team is "the national initiative that selects, trains and sends Kosova's best young cybersecurity talent" (to ECSC); "Based in: Prishtina, Kosova" | https://kosovacyber.team/ |
| A1 | FIEK name and 10000 postal code | R1, R2 (affiliation lines) |
| A2 | Kosova Cyber Team: no street address published | https://kosovacyber.team/ |
| A3 | kosova-cyber-team.com has no DNS A/MX records | `dig` and WebFetch, 2026-12-18 |

## 4. Gaps (could not be read)

- https://fiek.uni-pr.edu/ and https://blerimrexha.uni-pr.edu/ (Rexha's staff site, which may list
  interests and a CV) both return HTTP 403 behind a Cloudflare challenge. A person with a browser can
  open them and resolve the FIEK street address and Rexha's research interests in a few minutes.
- LinkedIn profiles (Fetahaj, Rexha) return HTTP 999 and were not read. Only search snippets were seen.
- Nothing public was found for Shqiperim Krasniqi.
