# Redactionele standaard — Modern Data Platforms

**Status:** leidende projectafspraak voor reviews, herschrijvingen en nieuwe hoofdstukken.

## 1. Redactionele missie
- Schrijf voor data-analisten, data engineers, analytics engineers, BI-specialisten, data scientists, architecten, ontwikkelaars en technische besluitvormers.
- Enige kennis van Python en SQL is nuttig; de nadruk ligt op **concepten, ontwerpprincipes, architectuurkeuzes en praktische toepassing**.
- Leg eerst uit **waarom** iets bestaat en **wanneer** het zinvol is, daarna **hoe** je het implementeert.
- Wees zoveel mogelijk tool-agnostisch: geen impliciete aanbeveling van één leverancier.
- Open standaarden, interoperabiliteit, portabiliteit, digitale soevereiniteit en het beperken van vendor lock-in zijn terugkerende afwegingen.
- Gebruik het voorwoord als inhoudelijk kompas; pas de leerlijn uit `BOEKSTRUCTUUR.md` toe.

## 2. Didactiek en hoofdstukopbouw
- Begin met een herkenbare inhoudelijke vraag of situatie; sluit waar zinvol aan op het voorgaande hoofdstuk.
- Vermijd een standaardparagraaf 'Na dit hoofdstuk kun je ...' of vergelijkbare leerdoelen in de inleiding.
- Definieer nieuwe begrippen vóór gebruik en maak onderscheid tussen verwante concepten.
- Bouw logisch op: probleem → concept → afweging → voorbeeld → resultaat → interpretatie → beperkingen.
- Gebruik de doorlopende retailcase waar passend; forceer die niet bij onderwerpen waarvoor een andere case beter is.
- Herhaal eerdere theorie of code alleen wanneer dat nodig is om het nieuwe onderwerp te begrijpen.
- Benoem aannames, beperkingen, randgevallen, datakwaliteit en relevante risico's.
- Neem waar zinvol een sectie **Veelgemaakte fouten**, een sectie **Best Practices** en een inhoudelijke **Samenvatting** op.
- De lengte en het aantal grafieken of diagrammen volgen de inhoud; er zijn geen vaste aantallen.

## 3. Code en reproduceerbaarheid
- Codevoorbeelden moeten zelfstandig of in de gedocumenteerde volgorde uitvoerbaar zijn.
- Gebruik begrijpelijke namen en **Nederlandstalige commentaarregels** die vooral de bedoeling en belangrijke parameterkeuzes verklaren; geen commentaar op elke triviale regel.
- Maak invoer, uitvoer, benodigde packages en afhankelijkheden duidelijk.
- Gebruik reproduceerbare seeds waar toeval wordt ingezet.
- Toon code en relevante uitvoer; voorkom ruis zoals onbedoelde returnwaarden, lange dumps en tijdelijke artefacten zonder didactische functie.
- Geef voorkeur aan een herkenbare projectstructuur voor bestanden; leg uit wanneer rendering bestanden kan overschrijven.
- Presenteer nooit gesimuleerde waarden als echte waarnemingen of gemeten prestaties.
- Leg na code alleen aanvullende interpretatie uit die niet al in de comments staat.

### Synthetische oefendata: verplichte behandeling
- Introduceer de dataset in één passende **`callout-note`** (informatieve toelichting): fictief karakter, doel, ingebouwde patronen, aannames, beperkingen en eventuele afwijking van echte data.
- **Toon de volledige essentiële datageneratie in het gerenderde hoofdstuk.** Gebruik daarvoor niet `include: false` of `echo: false`.
- Leg in Nederlandstalige codecomments uit waarom verdelingen, parameters, aantallen, tijdsperioden en seeds zijn gekozen.
- Maak duidelijk welke variabelen uitsluitend de simulatie aansturen en niet als modelinput beschikbaar zijn.
- Controleer dat gegenereerde voorbeelden de beoogde analyse daadwerkelijk ondersteunen; vermeld beperkingen van synthetische labels en evaluatie.

## 4. Tool-agnostische uitwerking
- Start met het algemene principe en maak pas daarna een gemotiveerde keuze voor implementatie.
- **Pandas:** algemene Python-dataverwerking en toegankelijke DataFrame-voorbeelden.
- **Polars:** expressies, lazy execution en efficiënte verwerking.
- **DuckDB:** SQL-analyse, joins, Parquet en lokale analytische workloads.
- **Microsoft Fabric:** relevant voorbeeld van een geïntegreerd platform, met aandacht voor architectuur, beheer, governance en interoperabiliteit.
- **Apache Arrow, Parquet en SQL:** belangrijke open technologieën/standaarden waar relevant.
- **scikit-learn:** praktische modeltraining, preprocessing, pipelines en evaluatie.
- **PyTimeTK:** gespecialiseerde tijdreeksbewerkingen wanneer het echt iets toevoegt.
- **Overige tools:** bespreek waar het onderwerp dit vraagt, zonder de hoofdstukken tot producthandleidingen te maken.
- **R:** afzonderlijk behandeld in Bijlage I; noem elders alleen waar functioneel.
- Vergelijk niet automatisch alle tools in ieder hoofdstuk. Vermijd ongefundeerde performance- en productclaims.
- Controleer veranderlijke productinformatie aan de hand van actuele officiële documentatie.

## 5. Visualisaties en diagrammen
- Gebruik **Plotnine als standaard voor statistische grafieken**; andere visualisatiebibliotheken alleen met inhoudelijke reden.
- **Toon de Python-/Plotnine-broncode** en de gerenderde figuur.
- Geef iedere analytische figuur een uniek `fig-`-label en een duidelijke `fig-cap`; verwijs waar nuttig met Quarto-crossreferences.
- Licht uitkomsten toe: wat zien we, wat volgt daar wel en niet uit?
- Gebruik Mermaid voor processen en architecturen, met consistente vormen en kleurconventies:
  - proces: lichtgrijs `#f1f5f9`;
  - opslag: lichtblauw `#dbeafe`;
  - input/output: lichtoranje `#ffedd5`;
  - kwaliteit/controle waar nodig: lichtgroen `#dcfce7`;
  - waarschuwing waar nodig: lichtrood `#fee2e2`.
- **Verberg Mermaid-broncode in gerenderde QMD**, bijvoorbeeld met `%%| echo: false`, maar toon het diagram.
- Beperk herhalende architectuurdiagrammen; ieder diagram moet iets uitleggen.
- Benchmarkgrafieken uitsluitend op werkelijk uitgevoerde, reproduceerbare metingen baseren. Leg meetcondities vast.

## 6. Callouts
Gebruik Quarto-callouts selectief en semantisch:

| Type | Gebruik |
|---|---|
| `callout-note` | Belangrijke uitleg, statistische nuance, introductie synthetische oefendata |
| `callout-tip` | Praktische aanbevelingen en Best Practices |
| `callout-warning` | Valkuilen en risico's |
| `callout-important` | Essentiële randvoorwaarden en beslisprincipes |

- Gebruik bij verwante Best Practices **één gezamenlijke `::: {.callout-tip}`** met een overzichtelijke lijst.
- Zet geen opeenvolgende callouts van hetzelfde type onder elkaar wanneer ze inhoudelijk één geheel vormen.
- Een callout is geen vervanging voor een volledige uitleg of codecommentaar.

## 7. Quarto en tekststijl
- Lever hoofdstukken als `.qmd` met consistente YAML-frontmatter.
- Gebruik `jupyter: modern-data-platforms` voor uitvoerbare Python-hoofdstukken, zonder dit in de hoofdstuktekst te benoemen.
- Houd Python-code zichtbaar, behalve niet-didactische infrastructuur waar verbergen uitdrukkelijk verantwoord is. Essentiële datageneratie blijft altijd zichtbaar.
- Houd koppen, termen, tabellen, captions en interne verwijzingen consequent.
- Schrijf helder Nederlands, met gangbare Engelstalige vaktermen waar dat de herkenbaarheid vergroot; definieer termen bij eerste gebruik.
- Vermijd marketingtaal, absolute kwaliteitslabels en niet-onderbouwde beweringen.
- Schrijf een inhoudelijke samenvatting zonder opnieuw een lijst leerdoelen te presenteren.

## 8. Kwaliteitscontrole en oplevering
- Controleer feitelijke en technische juistheid met relevante primaire documentatie.
- Voer Python-cellen in de bedoelde volgorde uit en controleer resultaten, foutmeldingen en waarschuwingen.
- Render de QMD indien mogelijk en inspecteer tabellen, grafieken, captions, callouts, Mermaid en interne verwijzingen.
- Meld eerlijk of alleen syntaxis, ook runtime, of ook volledige Quarto-render is gecontroleerd.
- Lever het gewijzigde bestand, een beknopt wijzigingsoverzicht en resterende aandachtspunten.
- Gebruik `REVIEW_CHECKLIST.md` als formele acceptatiecontrole.
