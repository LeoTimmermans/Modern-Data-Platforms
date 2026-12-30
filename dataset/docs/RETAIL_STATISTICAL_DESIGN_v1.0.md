# Statistisch generatieontwerp | MDP Retail v1.0

**Status:** voorgestelde synthetische parameters, nog niet geïmplementeerd of empirisch gekalibreerd.  
**Configuratie:** `RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml`  
**Contract:** `RETAIL_DATA_CONTRACT_v1.0.md`  
**Deterministisch algoritme:** `mdp-record-hash-v1`

## 1. Ontwerpfilosofie

De verdelingen zijn **didactische aannames**. Ze zijn niet gebaseerd op echte klantgegevens en mogen niet worden gebruikt als bewijs van werkelijk consumentengedrag. We kiezen interpreteerbare integergewichten, exacte decimalen en benoemde randomvelden. Alle gewichten zijn relatief en worden binnen hun eigen waardenlijst genormaliseerd.

De profielen SMALL, STANDARD en LARGE gebruiken dezelfde canonieke wereld. Statistische regels mogen nooit afhankelijk zijn van de *naam van het gekozen profiel* wanneer ze bestaande records bepalen. Wel zijn in de vorige ontwerpfase indexzones afgesproken voor beschikbare klant- en productpools en het aantal orderregels.

## 2. Verdelingen en rationale

| Variabele | Voorgestelde verdeling | Doel |
|---|---|---|
| Land | NL 70, BE 20, DE 10 | Meerdere landen voor filter- en groepsopgaven |
| Klantsegment | Consumer 75, Business 10, Loyalty 15 | Segmentatie met ongelijk verdeelde groepen |
| Actieve klant | 85% gewicht actief | Statusfilters oefenen |
| Productcategorie | 20/25/25/15/15 | Verschillende categorieën |
| Actief product | 90% gewicht actief | Historische versus actuele status |
| Orderstatus | Completed 92, Cancelled 8 | Omzetdefinitie en uitsluiting annuleringen |
| Kanaal | Webshop 55, Store 20, App 20, Partner 5 | Kanaalvergelijkingen |
| Hoeveelheid | 1..5, gewichten 70/18/7/3/2 | Scheve verdeling van orderaantallen |
| Korting | 0, 5, 10, 15, 20, 30%; gewichten 65/10/12/6/5/2 | Zowel geen korting als kortingsgevallen |

De waarden zijn **ontwerpvoorstellen**, niet statistisch geverifieerde percentages. Als we ze wijzigen, krijgt de statistische configuratie een nieuwe versie.

## 3. Tijdmodel

- Vaste periode: 2023-01-01 (inclusief) tot 2026-01-01 (exclusief), UTC.
- Jaarschaal: 2023=90, 2024=100, 2025=110.
- Maandgewichten januari-december: 75,80,90,95,100,105,95,100,110,115,130,160.
- Weekdaggewichten maandag-zondag: 100,100,105,110,125,135,120.
- Kalenderdaggewicht = jaargewicht × maandgewicht × weekdaggewicht.
- Trek een dag uit de **volledige lijst toegestane kalenderdagen**, met exacte integergewichten. Trek vervolgens een seconde uit 0..86399. De implementatie moet de klantregistratiedatum respecteren.
- De datum van een klantregistratie wordt deterministisch uit 2022-01-01 t/m 2025-12-31 gekozen. Voor orders van een klant vóór diens registratiedatum is geen geldige datum; de generator moet daarom voor de gekozen klant alleen dagen vanaf diens registratiedatum selecteren, of de klantkeuze deterministisch beperken tot al geregistreerde klanten.

**Belangrijk:** de exacte combinatie van klantselectie en datumtrekking wordt vóór implementatie als één deterministisch algoritme vastgelegd. Een herhaalde willekeurige retry-loop zonder maximum is niet toegestaan.

## 4. Klantkeuze en herhaalaankopen

Een order selecteert een klant via een per-order gewogen keuze uit de op die index beschikbare klantpool. Het klantsegment bepaalt het gewicht: Consumer=100, Business=140, Loyalty=190. Dit introduceert meer herhaalaankopen voor bepaalde segmenten zonder stateful simulatie. De selectie moet onafhankelijk blijven van het gekozen profiel.

**Ontwerpgrens:** deze weging garandeert niet dat elk segment of iedere klant een bepaald aantal orders krijgt. De uiteindelijke uitkomst moet worden gecontroleerd, niet achteraf gemanipuleerd.

## 5. Productpopulariteit en aantallen

Producten worden op een stabiele rangorde van product-ID gekozen. Het voorgestelde populariteitsgewicht voor rang `r` is `max(1, floor(10000/r))`. Dit creëert een lange staart. De poolgrootte wordt bepaald door de canonieke orderindexzone, zodat bestaande orderregels niet wijzigen wanneer het profiel groter wordt.

Orderregels per order hebben indexzone-afhankelijke aantalsgewichten (zie YAML). Dit is nodig om de maxima 5/6/8 uit het profielontwerp met prefixconsistentie te verenigen. Binnen iedere zone blijft de verdeling constant, ongeacht welk profiel wordt gegenereerd.

## 6. Prijzen, kortingen en geld

De catalogusprijs wordt per productcategorie uniform in hele centen uit de geconfigureerde band gekozen. Er wordt niet met floats gerekend. Voor versie 1 is de transactieprijs gelijk aan de vastgelegde catalogusprijs; korting wordt uitsluitend via `discount_pct` toegepast.

Netto regelbedrag = `ROUND_HALF_UP(quantity × unit_price_eur × (1 - discount_pct/100), 2)`.

De som van regelbedragen telt alleen mee als omzet wanneer de orderstatus `Completed` is. Retouren en btw zijn niet gemodelleerd.

## 7. Statistische en functionele controles

- Exacte recordaantallen per profiel; alle FK's bestaan.
- Geen orders vóór klantregistratie; orderdatums binnen periode.
- Alle categorieën, kanalen en statussen behoren tot toegestane lijsten.
- Beide statussen en alle kanalen moeten aanwezig zijn in STANDARD en LARGE; MICRO vereist expliciet de afgesproken leergevallen.
- Controleer gerealiseerde verdelingen met een vooraf vastgelegde tolerantie per profiel; **toleranties zijn nog niet vastgesteld**.
- Controleer dat het patroon niet wordt voorgesteld als empirisch gevalideerde werkelijkheid.
- Controleer dezelfde records in SMALL, STANDARD en LARGE, ook bij andere batchgrootte of iteratievolgorde.

## 8. Open punten vóór generatorimplementatie

1. Exacte volgorde van klant- en datumselectie, zodat registratie altijd gerespecteerd wordt.
2. Vastleggen van de gewogen integerselectie in de deterministische basismodule.
3. MICRO-selectie met maximaal 12 klanten, 15 producten en 20 orders.
4. Statistische toleranties per profiel en vastgelegde controle-uitkomsten.
5. Definitieve productnaamcatalogus en precieze selectie van actieve statussen.

**Aanbevolen volgorde:** implementeer eerst de gewogen deterministische keuze en de datumregels, daarna Customers en Products, vervolgens Orders en OrderItems. Publiceer pas wanneer contract-, statistische en profielconsistentietests slagen.
