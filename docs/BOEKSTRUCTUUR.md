# Boekstructuur en inhoudelijke afbakening — Modern Data Platforms

## Missie
*Modern Data Platforms* is een praktische, Nederlandstalige gids voor Data Engineering, Analytics, Machine Learning en AI. Het boek verbindt **hoe** technologie werkt met **waarom** zij bestaat, hoe componenten samenhangen en welke architectuurkeuzes daarachter liggen.

Het boek is zoveel mogelijk **tool-agnostisch**. Open standaarden, interoperabiliteit, portabiliteit, digitale soevereiniteit en beheersing van vendor lock-in zijn terugkerende principes. Open-sourceoplossingen en commerciële platformen, waaronder Microsoft Fabric, worden waar relevant naast elkaar besproken.

## Doelgroep en voorkennis
Data-analisten, data engineers, analytics engineers, BI-specialisten, data scientists, solution architects, softwareontwikkelaars en technische besluitvormers. Enige Python- en SQL-kennis is nuttig, maar het boek is geen programmeertaalhandleiding.

## Leerlijn
**Begrijpen → Toepassen → Operationaliseren → Analyseren → Optimaliseren → Migreren.** Deel VII biedt naslagmateriaal.

| Deel | Centrale vraag | Focus | Afbakening |
|---|---|---|---|
| I — Fundamenten | Waarom werken moderne data-platformen zoals ze werken? | DataFrames, rijen/kolommen, columnar storage, Arrow, vectorisatie, eager/lazy, queryoptimalisatie, basisarchitecturen | Conceptuele uitleg; geen uitgebreide implementatie van ETL/lakehouses |
| II — Modern Data Processing | Hoe verwerken we gegevens praktisch? | Pandas, Polars, DuckDB, selecteren, filteren, aggregaties, joins, datums, nulls, windowfuncties | Praktische API's en bewerkingen; geen diepgaande performancebenchmarking |
| III — Data Engineering | Hoe maken we betrouwbare gegevensstromen en opslagarchitecturen? | Opslagformaten, ETL, incremental loading, CDC, partitionering, lakes/lakehouses, medallion, kwaliteit, orchestration | Operationele implementatie en architectuur, niet opnieuw de fundamentele definities |
| IV — Analytics & Data Science | Hoe maken we betrouwbare inzichten en voorspellingen? | EDA, statistiek, feature engineering, tijdreeksen, segmentatie, aanbevelingen, voorspellen, evaluatie, feature stores, businesswaarde | Doorlopende retailcase; geen onnodige herhaling van Data Engineering |
| V — Performance & Optimization | Hoe maken we oplossingen efficiënt en schaalbaar? | Profiling, geheugen, parallelisme, benchmarking, DuckDB/Polars-optimalisatie, grootschalige patronen | Meetbare optimalisatie; geen herhaling van basis-API's |
| VI — Modernisering & Migratie | Hoe moderniseren we verantwoord? | Migratiepaden, patronen, risico's, validatie, architectuurkeuzes, toekomstige stack | Besluitvorming en gecontroleerde migratie, niet alleen syntaxisvertaling |
| VII — Bijlagen & Referenties | Waar vinden we snel toepasbare referenties? | Cheatsheets, toolkeuze, architectuurkeuze, migratiebeslisbomen, begrippen en bronnen | Compact naslagwerk; R afzonderlijk in Bijlage I |

## Belangrijke grenzen tussen delen
- **I versus II:** Deel I legt lazy execution en columnar storage uit; Deel II laat de praktische toepassing zien.
- **I versus III:** Deel I introduceert ETL, warehouses, lakes en lakehouses conceptueel; Deel III behandelt hun implementatie en beheer.
- **II versus V:** Deel II leert hoe je lazy API's gebruikt; Deel V meet en optimaliseert prestaties.
- **III versus IV:** Deel III levert betrouwbare data; Deel IV gebruikt die voor analyse en modellen.
- **IV hoofdstuk 65 versus 66:** 65 integreert toepassingen tot zakelijke beslissingen; 66 reflecteert op de belangrijkste lessen en leidt Deel V in.
- **VI versus VII:** Deel VI motiveert migratiekeuzes; Deel VII biedt compacte beslis- en referentiehulpmiddelen.

## Doorlopende praktijkcase
De retailcase is de rode draad waar die didactisch past. Hergebruik dezelfde definities en tijdslogica waar mogelijk. Verschillende synthetische datasets uit eerdere hoofdstukken zijn niet automatisch één gezamenlijke, gevalideerde productiecase. Nieuwe cases mogen wanneer het onderwerp dat vereist.

## Technologieperspectief
- Pandas, Polars en DuckDB zijn terugkerende implementatievoorbeelden.
- Microsoft Fabric is een relevant geïntegreerd platformvoorbeeld bij architectuur, opslag, pipelines, governance en analytics.
- Apache Arrow, Parquet, SQL en open interfaces ondersteunen het gesprek over interoperabiliteit.
- Andere tools komen aan bod op basis van relevantie; R heeft een eigen behandeling in Bijlage I.
- Vermijd de suggestie dat één product of leverancier voor alle scenario's de beste keuze is.

## Review- en publicatievolgorde
1. Redactionele standaard en boekstructuur vastleggen.
2. Structuurreview van Deel I en II, met aandacht voor overlap en volgorde.
3. Deel I inhoudelijk reviewen en herschrijven.
4. Deel II inhoudelijk reviewen en herschrijven.
5. Deel III inhoudelijk controleren en redactioneel harmoniseren.
6. Deel IV redactioneel auditen op de inmiddels vastgestelde afspraken.
7. Deel V inhoudelijk reviewen.
8. Deel VI inhoudelijk reviewen.
9. Deel VII en de referenties controleren.
10. Boekbrede eindredactie en technische validatie.

Per deel: **deelstructuur → hoofdstukreview → gerichte herschrijving → technische controle → conclusie → definitieve inleiding**.

## Bron van waarheid
Het actuele voorwoord beschrijft missie en doelgroep. Dit bestand legt de werkafbakening vast; `REDACTIONELE_STANDAARD.md` de redactionele eisen; `REVIEW_CHECKLIST.md` de controlepunten. Bij structurele wijzigingen moeten deze documenten gezamenlijk worden bijgewerkt.
