# Agentinstructies voor Modern Data Platforms

## Doel
Werk aan een conceptgedreven, praktisch en zoveel mogelijk tool-agnostisch Nederlandstalig boek over moderne dataplatformen. Het voorwoord (`index.qmd` of de actuele bron) en `docs/BOEKSTRUCTUUR.md` bepalen doel, doelgroep en leerlijn.

## Verplichte documenten
Lees vóór een inhoudelijke wijziging:
1. `docs/REDACTIONELE_STANDAARD.md` (normatieve redactionele afspraken).
2. `docs/BOEKSTRUCTUUR.md` (afbakening en samenhang).
3. `docs/REVIEW_CHECKLIST.md` (acceptatiecriteria).
4. Het betreffende hoofdstuk en waar nodig aangrenzende hoofdstukken.

Bij tegenstrijdigheid: vraag de auteur om een keuze; verander niet stilzwijgend de uitgangspunten. De actuele expliciete opdracht van de auteur gaat voor oudere redactionele voorkeuren.

## Werkwijze
1. Bepaal de functie van het hoofdstuk in de leerlijn en controleer overlap.
2. Maak een inhoudelijke review: juistheid, didactiek, voorbeelden, architectuurafwegingen en actualiteit.
3. Stel bij een reviewopdracht een gericht verbeterplan voor. Herschrijf pas wanneer daarom gevraagd wordt.
4. Behoud goedgekeurde onderdelen; beperk onnodige herstructurering.
5. Bouw reproduceerbare voorbeelden. Gebruik geen verzonnen benchmarkresultaten of fictieve data zonder expliciete aanduiding.
6. Toon synthetische datageneratie met Nederlandstalige uitleg en een passende `callout-note`.
7. Toon Python- en Plotnine-code; verberg uitsluitend Mermaid-broncode. Voeg bij grafieken een `fig-`-label en `fig-cap` toe.
8. Controleer bronclaims bij actuele of gespecialiseerde onderwerpen tegen betrouwbare documentatie.
9. Voer code uit, render de QMD waar mogelijk, inspecteer grafieken en diagrammen, en herstel fouten.
10. Lever de gevraagde QMD op en rapporteer eerlijk welke controles zijn uitgevoerd en welke niet.

## Belangrijke verboden
- Geen standaardleerdoelen zoals 'Na dit hoofdstuk kun je ...' in inleidingen.
- Geen uitleg over de Jupyter/Quarto-kernel in hoofdstuktekst.
- Geen `include: false` of `echo: false` op essentiële synthetische datageneratie.
- Geen zichtbare Mermaid-broncode in de gerenderde uitvoer.
- Geen aaneengesloten callouts van hetzelfde type voor verwante tips: combineer ze.
- Geen verplicht gebruik van een tool of grafiek wanneer dat didactisch niets toevoegt.
- Geen claims dat code of Quarto volledig getest is wanneer alleen syntaxis is gecontroleerd.

## Acceptatie
Gebruik `docs/REVIEW_CHECKLIST.md`. Markeer elk criterium als **Voldaan**, **Niet voldaan**, **Niet van toepassing** of **Nog niet gecontroleerd**. Meld blokkades expliciet. Een hoofdstuk is pas technisch gevalideerd als de relevante code en render daadwerkelijk zijn gecontroleerd.
