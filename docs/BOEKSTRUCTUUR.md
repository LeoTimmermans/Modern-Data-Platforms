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

## Vastgestelde doelindeling van Deel I en Deel II

**Status:** redactioneel vastgestelde doelstructuur na de structuurreviews. Dit is **nog niet** de actuele indeling van `_quarto.yml`; bestaande QMD-bestanden blijven behouden totdat de herschrijvingen en controles zijn afgerond. De nummering hieronder is een **volgnummer binnen het deel**, niet de definitieve globale boeknummering of bestandsnaam.

### Deel I — Fundamenten van moderne dataverwerking

**Doel:** begrijpen waarom moderne data-engines en data-architecturen werken zoals ze werken. Theorie en verklarende diagrammen staan centraal; uitgebreide API-voorbeelden en operationele implementatie volgen later.

| Volgorde | Doelhoofdstuk | Bestaande bronnen | Redactionele actie |
|---|---|---|---|
| Inleiding | Fundamenten van moderne dataverwerking | `01_fundamenten.qmd` | Aanpassen aan de nieuwe leerlijn, definitief na hoofdstukreviews |
| 1 | DataFrames en gegevensstructuren | `01.01_dataframe.qmd`, `01.02_Series.qmd` | Samenvoegen; logische tabellen, datatypes, index/Series, DataFrames en **Tidy Data** behandelen: één variabele per kolom, één observatie per rij en één type observationele eenheid per tabel; onderscheid met fysieke opslag en andere geschikte gegevensvormen toelichten |
| 2 | Row-oriented en Columnar Storage | `01.03_rijen_vs_kolommen.qmd`, `01.04_columnar_storage.qmd` | Samenvoegen; fysieke versus logische opslag en afwegingen uitleggen |
| 3 | Apache Arrow en gegevensuitwisseling | `01.05_apache_arrow.qmd` | Behouden en verdiepen; geheugenrepresentatie, buffers, nulls, zero-copy en verschil met Parquet |
| 4 | Vectorisatie en efficiënte verwerking | `01.06_vectorisatie.qmd` | Behouden en aanscherpen; vectorized API, gecompileerde uitvoering, SIMD en parallelisme onderscheiden |
| 5 | Eager, Lazy Execution en Query Optimization | `01.07_eager_execution.qmd`, `01.08_lazy_execution.qmd`, `01.09_query_optimizers.qmd` | Samenvoegen; logisch/fysiek queryplan en optimizerregels verbinden |
| 6 | Fundamenten van moderne data-architecturen | `01.10_etl.qmd`, `01.11_data_warehouses.qmd`, `01.12_data_lakes.qmd`, `01.13_lakehouse_architectuur.qmd` | Samenvoegen; ETL/ELT, warehouse, lake, lakehouse conceptueel vergelijken |
| Conclusie | De fundamenten verbinden | `01.15_samenvatting.qmd`, `01.99_conclusie.qmd` | Samenvoegen tot één inhoudelijke afsluiting en overgang naar Deel II |

**Verplaatsing:** `01.14_werkomgeving.qmd` verhuist inhoudelijk naar het eerste inhoudelijke hoofdstuk van Deel II. Verwijder de oorspronkelijke bron pas nadat de verplaatsing is gevalideerd.

**Grenzen:** geen uitgebreide Pandas/Polars/DuckDB-API-handleiding (Deel II), geen operationele ETL- of lakehouse-inrichting (Deel III) en geen reproduceerbare prestatiebenchmarks als hoofdonderwerp (Deel V).

### Deel II — Modern Data Processing met Pandas, Polars en DuckDB

**Doel:** dezelfde bewerkingsconcepten praktisch leren toepassen, met gemotiveerde voorbeelden in Pandas, Polars en DuckDB. Microsoft Fabric en andere tools komen aan bod waar ze het onderwerp verhelderen, niet als verplichte vierde implementatie.

| Volgorde | Doelhoofdstuk | Bestaande bron | Redactionele actie |
|---|---|---|---|
| Inleiding | Modern Data Processing met Pandas, Polars en DuckDB | `02_modern_data_processing_pandas_polars_duckdb.qmd` | Herzien; correcte verwijzing naar Deel I en uitgangspunten voor toolkeuze |
| 1 | De Werkomgeving voor Modern Data Processing | `01.14_werkomgeving.qmd` | Overnemen uit Deel I; virtuele omgeving, dependencies, notebooks, Quarto, lokaal/cloud |
| 2 | Data Laden | `02.01-loading-data.qmd` | Behouden; bestandsinvoer, schema's en lazy scans |
| 3 | Data Inspecteren | `02.02-inspecting-data.qmd` | Behouden; structuur, typen en eerste kwaliteitscontrole |
| 4 | Ontbrekende Data en Nullwaarden | `02.12-ontbrekende-data-en-null-waarden.qmd` | Naar voren verplaatsen; nullsemantiek vóór de overige bewerkingen |
| 5 | Kolommen Selecteren | `02.03-selecting-columns.qmd` | Behouden; projection en relatie met pushdown |
| 6 | Rijen Filteren | `02.04-filtering-rows.qmd` | Behouden; predicates en nullgedrag |
| 7 | Sorteren en Rangordes | `02.05-sorting-and-ranking.qmd` | Behouden; sortering, gelijke waarden en Top-N |
| 8 | Kolommen Maken | `02.06-creating-columns.qmd` | Behouden; expressies, conversies en voorwaardelijke logica |
| 9 | Aggregaties | `02.07-aggregaties.qmd` | Behouden; datasetbrede aggregaties zonder uitgebreide GroupBy-herhaling |
| 10 | Groeperen | `02.08-groeperen.qmd` | Behouden; GroupBy en meerdere aggregaties, voortbouwend op hoofdstuk 9 |
| 11 | Joins en Relaties | `02.09-joins-en-relaties.qmd` | Behouden; sleutels, cardinaliteit, validatie en joinsoorten |
| 12 | Data Herstructureren | `02.13-data-herstructureren.qmd` | Direct na joins plaatsen; **Tidy Data praktisch toepassen** via wide-to-long, long-to-wide, melt, pivot/unpivot, meerdere variabelen in kolomnamen en controle van unieke observaties; ook nested data behandelen |
| 13 | String Operaties | `02.10-string-operaties.qmd` | Behouden; teksttransformaties en reguliere expressies |
| 14 | Datum en Tijd Operaties | `02.11-datum-tijd-operaties.qmd` | Behouden; datatypes, tijdzones en tijdvensters |
| 15 | Window Functies | `02.14-window-functies.qmd` | Behouden; verschil met aggregaties, frames, ranking, lag/lead |
| 16 | Lazy Execution in de praktijk | `02.15-lazy-api-en-performance.qmd` | Hernoemen; scans, queryplannen, pushdown en materialisatie; benchmarking naar Deel V |
| Conclusie | Conclusie van Deel II | `02.99_conclusie.qmd` | Herzien; de praktische leerlijn verbinden met Deel III |

**Afspraken voor de uitwerking:**
- Gebruik waar passend een kleine, consistente synthetische retaildataset (`Customers`, `Orders`, `OrderLines`, `Products`), met zichtbare generatie, Nederlandstalige codecomments en een informatieve `callout-note`.
- Leg per bewerking eerst het concept uit, daarna de relevante implementaties en hun afwegingen. Niet elke tool hoeft even uitgebreid aan bod te komen.
- Houd aggregaties en groeperen afzonderlijk, maar voorkom dubbele uitleg.
- Beperk performance tot het begrijpen en gebruiken van lazy execution; systematische profiling en benchmarking horen bij Deel V.

### Doorlopende afspraak: Tidy Data

- **Deel I, DataFrames en gegevensstructuren:** introduceer Tidy Data als algemeen concept voor de logische organisatie van analytische gegevens. Behandel expliciet de drie principes: elke variabele een kolom, elke observatie een rij, elk type observationele eenheid een afzonderlijke tabel. Koppel dit aan *grain*, sleutels en schema's.
- **Deel II, Data Herstructureren:** laat met dezelfde kleine dataset zien hoe een niet-tidy brede tabel wordt omgezet naar een tidy lange tabel en wanneer de omgekeerde transformatie nuttig is. Gebruik passende voorbeelden in Pandas, Polars en DuckDB.
- **Nuance:** Tidy Data is geen verplicht fysiek opslagformaat en niet voor elke output de meest geschikte vorm. Draaitabellen, rapportages en model-featurematrices kunnen bewust een andere representatie vragen.
- **Afbakening:** de principes worden in Deel I uitgelegd; de transformaties en controles volgen in Deel II. Voorkom dubbele conceptuele uitleg.

### Implementatie en wijzigingsbeheer

1. Deze doelindeling is de basis voor de inhoudelijke hoofdstukreviews van Deel I, daarna Deel II.
2. Stel bij samenvoegingen een inhoudsmapping op: behoud goede tekst, code, diagrammen en verwijzingen uit alle bronhoofdstukken.
3. Maak nieuwe of herziene QMD-bestanden **zonder de oorspronkelijke bestanden meteen te verwijderen**.
4. Pas `_quarto.yml`, bestandsnamen, hoofdstukverwijzingen en globale nummering pas aan zodra de nieuwe hoofdstukken klaar en gerenderd zijn.
5. Controleer de overgangen I → II → III en de afbakening met Deel V opnieuw bij de boekbrede eindredactie.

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
