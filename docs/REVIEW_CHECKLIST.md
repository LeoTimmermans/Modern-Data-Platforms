# Review- en acceptatiechecklist — Modern Data Platforms

**Hoofdstuk:** …  
**Reviewer:** …  
**Versie/datum:** …  
**Type:** structuurreview / inhoudelijke review / redactionele audit / technische validatie

## Statussen
Gebruik per criterium: **Voldaan (V)**, **Niet voldaan (N)**, **Niet van toepassing (NVT)** of **Nog niet gecontroleerd (NG)**. Een niet-uitgevoerde render is **NG**, niet V.

## 1. Inhoud en samenhang
- [ ] Doel van het hoofdstuk past bij `BOEKSTRUCTUUR.md`.
- [ ] Concepten, formules en voorbeelden zijn inhoudelijk correct.
- [ ] Begrippen worden gedefinieerd vóór gebruik.
- [ ] De uitleg volgt probleem → concept → afweging → toepassing → interpretatie.
- [ ] Overlap met aangrenzende hoofdstukken is gecontroleerd.
- [ ] Aannames, beperkingen en relevante risico's zijn benoemd.
- [ ] Toolkeuzes zijn gemotiveerd; concepten blijven centraal.
- [ ] Open standaarden, interoperabiliteit en architectuurafwegingen komen aan bod waar relevant.
- [ ] Microsoft Fabric en andere platformen zijn passend meegenomen, niet geforceerd.

## 2. Didactiek en redactie
- [ ] De inleiding introduceert de inhoud zonder standaardleerdoelen.
- [ ] De praktijkcase is herkenbaar en ondersteunt het onderwerp.
- [ ] Code en resultaten worden geïnterpreteerd.
- [ ] Geen onnodige herhaling, lange opsommingen of overbodige diagrammen.
- [ ] Sectie Veelgemaakte fouten is aanwezig waar relevant.
- [ ] Sectie Best Practices is aanwezig waar relevant, in één gezamenlijke `callout-tip`.
- [ ] Andere callouts zijn passend gebruikt en niet onnodig gestapeld.
- [ ] De samenvatting geeft de belangrijkste inhoudelijke inzichten.
- [ ] Terminologie, hoofdstukverwijzingen en taalgebruik zijn consistent.

## 3. Code en datasets
- [ ] Alle benodigde imports en afhankelijkheden zijn bekend.
- [ ] Python-code is zichtbaar en heeft zinvolle Nederlandstalige comments.
- [ ] Belangrijke parameters, keuzes en randgevallen zijn toegelicht.
- [ ] Synthetische data zijn als fictief aangeduid in een `callout-note`.
- [ ] Essentiële synthetische datageneratie is zichtbaar, niet verborgen met `include: false` of `echo: false`.
- [ ] Seed, verdelingen, aannames en ingebouwde patronen zijn verklaard.
- [ ] Geen gesimuleerde cijfers gepresenteerd als echte metingen.
- [ ] Tijdslekkage en preprocessinglekkage zijn gecontroleerd waar relevant.
- [ ] Bestandslocaties, neveneffecten en outputs zijn begrijpelijk.
- [ ] Onbedoelde notebookuitvoer is verwijderd.

## 4. Visualisaties en Quarto
- [ ] Statistische grafieken gebruiken standaard Plotnine, of afwijking is gemotiveerd.
- [ ] Grafiekcode is zichtbaar.
- [ ] Iedere figuur heeft een uniek `fig-`-label en een `fig-cap`.
- [ ] Grafieken zijn leesbaar, correct en inhoudelijk toegelicht.
- [ ] Mermaid gebruikt de afgesproken vormen en kleuren.
- [ ] Mermaid-broncode is verborgen, het diagram zichtbaar.
- [ ] YAML-frontmatter en Quarto-instellingen zijn correct.
- [ ] De kernel wordt niet in de hoofdstuktekst besproken.
- [ ] Interne links en kruisverwijzingen werken.

## 5. Technische validatie
- [ ] Python-syntaxis gecontroleerd.
- [ ] Alle relevante Python-cellen daadwerkelijk uitgevoerd.
- [ ] Uitkomsten gecontroleerd op plausibiliteit en consistentie.
- [ ] Geen onverwachte fouten of waarschuwingen.
- [ ] Quarto-render uitgevoerd.
- [ ] Gerenderde grafieken, tabellen, callouts en diagrammen visueel gecontroleerd.
- [ ] Reproduceerbaarheid bij opnieuw uitvoeren gecontroleerd.
- [ ] Eventuele ontbrekende tooling of niet-uitgevoerde controles gerapporteerd.

## 6. Beoordeling
Geef desgewenst per criterium een score van 1–10, met een korte onderbouwing:

| Aspect | Score | Toelichting |
|---|---:|---|
| Inhoudelijke juistheid | | |
| Didactiek | | |
| Praktische toepasbaarheid | | |
| Codekwaliteit | | |
| Visualisaties | | |
| Tool-agnosticiteit | | |
| Architectuurperspectief | | |
| Redactionele consistentie | | |
| Samenhang | | |

## 7. Opleverbesluit
- **Status:** gereed / gereed met aandachtspunten / herziening nodig.
- **Belangrijkste wijzigingen:** …
- **Niet uitgevoerde controles:** …
- **Openstaande fouten/risico's:** …
- **Bestandsnaam herziene QMD:** …
