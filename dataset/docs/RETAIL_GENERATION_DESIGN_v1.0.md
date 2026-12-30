# Ontwerp datasetprofielen en generatieconfiguratie v1.0

**Status:** ontwerp voor implementatie, nog geen generator of gevalideerde datarelease.  
**Contract:** `RETAIL_DATA_CONTRACT_v1.0.md` (contractversie 1.0.0)  
**Configuratie:** `RETAIL_DATASET_PROFILES_v1.0.yaml`

## 1. Doel en ontwerpbeslissingen

De vier profielen delen dezelfde vier entiteiten en zakelijke regels. MICRO is een doelbewust geselecteerde, handmatig controleerbare doorsnede; SMALL, STANDARD en LARGE worden op basis van een canonieke wereld opgebouwd. Een profiel is een **versieerbare publicatie**, niet een onafhankelijke willekeurige wereld.

| Profiel | Klanten | Producten | Orders | Orderregels per order | Gebruik |
|---|---:|---:|---:|---|---|
| MICRO | 12 | 15 | 20 | 1-4 | Begrippen, joins, controleerbare output |
| SMALL | 300 | 80 | 1.000 | 1-5 | ETL, kwaliteitscontroles, oefenopgaven |
| STANDARD | 12.000 | 500 | 50.000 | 1-6 | Analytics, modellering, migratie |
| LARGE | 250.000 | 3.000 | 2.000.000 | 1-8 | Schaal- en performancetests |

Aantallen zijn **ontwerpdoelen**, geen gemeten of al gegenereerde datasets. De maxima voor orderregels zijn profielspecifiek. Er zijn geen gegarandeerde prestaties of bestandsgroottes.

## 2. Canonieke wereld en consistente profielen

1. Generatie vindt plaats vanuit stabiele entiteits-ID's en benoemde randomstreams; vermijd één globale RNG die bij iedere extra trekking alle latere records verschuift.
2. De orderreeks is canoniek en stabiel. SMALL bevat orders 1..1.000; STANDARD orders 1..50.000; LARGE orders 1..2.000.000.
3. Dezelfde order-ID moet in ieder groter profiel dezelfde zakelijke waarden en orderregels hebben. **Dit vereist één gedeeld generatiebeleid voor het aantal orderregels**; de profielspecifieke maxima in de YAML zijn daarom *doelgrenzen voor nieuwe orders*, niet toegestaan om bestaande orderregels te wijzigen. De implementatie moet deze spanning oplossen door een canoniek maximum van 5 voor orders 1..1.000 en 6 voor orders 1.001..50.000 en 8 voor latere orders.
4. Klant- en productverwijzingen mogen alleen verwijzen naar entiteiten die in het gekozen profiel bestaan. Om dit met stabiele prefixes te combineren, gebruiken orders in de eerste 1.000 posities alleen klant-ID's 1..300 en product-ID's 1..80; de volgende orders mogen grotere pools gebruiken. Zo blijven de records gelijk in grotere profielen.
5. MICRO is een expliciete **curated fixture**, niet noodzakelijk een prefix. De geselecteerde orders moeten naar de meegeleverde 12 klanten en 15 producten verwijzen. Indien nodig worden de canonieke IDs behouden en zijn de sleutels niet aaneengesloten.
6. De datasetgenerator mag geen profielen afzonderlijk randomizen. Elke output moet aantoonbaar uit dezelfde canonieke definitie voortkomen.

**Ontwerpwaarschuwing:** als SMALL, STANDARD en LARGE verschillende verdelingen voor bestaande orderposities gebruiken, vervalt prefixconsistentie. Daarom moet het generatiemodel de entiteitsafhankelijke poolgroottes en overgangen expliciet testen.

## 3. Tijdsperiode en semantiek

- Orderperiode: 2023-01-01 (inclusief) tot 2026-01-01 (exclusief), in UTC.
- Referentiedatum voor `active`: 2026-01-01.
- Een order mag niet vóór de registratiedatum van de klant liggen.
- Producten die in orderregels voorkomen moeten op de orderdatum verkoopbaar zijn; het kerncontract heeft nog geen introductiedatum, dus de generator borgt dit intern of introduceert in een toekomstige contractversie een expliciete geldigheidsperiode.
- De actuele `active`-vlag mag historische orders niet ongeldig maken.

## 4. Financiële generatie

- Valuta: EUR, prijzen exclusief btw.
- `Products.unit_price_eur`: actuele catalogusprijs.
- `OrderItems.unit_price_eur`: historisch vastgelegde transactieprijs.
- `discount_pct`: twee decimalen, 0..100.
- Omzet volgt exact het vastgestelde contract, inclusief `ROUND_HALF_UP` per orderregel en uitsluiting van `Cancelled`.
- Het model bevat geen retouren, betalingen of btw-berekeningen. Die worden niet impliciet gesimuleerd als bestaande entiteiten.

## 5. Synthetische patronen: eerst specificeren, dan coderen

Voorstel voor generatorparameters die in een volgende iteratie met exacte functies en grenswaarden worden ingevuld:

| Patroon | Ontwerpdoel | Vereiste documentatie |
|---|---|---|
| Bestelvolume | Verschil per maand/weekdag | Formule, parameters, referentiedatum |
| Klantfrequentie | Herhaalaankopen en scheve verdeling | Verdeling, cap, stream-ID |
| Productpopulariteit | Sommige producten vaker besteld | Wegingsfunctie, categorie-effect |
| Orderstatus | Voltooide en geannuleerde orders | Kansfunctie en eventuele afhankelijkheden |
| Kanaal | Webshop, Store, App, Partner | Kansverdeling en eventuele tijdseffecten |
| Kortingen | Mix van nul en positieve kortingen | Verdeling en afrondingsregel |

Geen van deze patronen mag als empirisch retailgedrag worden gepresenteerd. Exacte percentages of parameters zijn **nog niet vastgesteld** en mogen niet door de implementatie stilzwijgend worden gekozen.

## 6. Randomgeneratie en determinisme

- Master seed: `20261229` als voorstel voor deze ontwerpversie.
- Bitgenerator: `PCG64`.
- Streams: `customers`, `products`, `orders`, `order_items`, `prices`, `discounts`, `statuses`.
- De generator moet benoemde streams afleiden via een gedocumenteerde stabiele hash-/seedprocedure, niet via Python's procesafhankelijke `hash()`.
- Voor prefixstabiliteit is **per-record determinisme** nodig: record-ID en stream-ID zijn onderdeel van de afleiding. Alleen één seed per tabel is niet voldoende.
- Tests moeten dezelfde records opleveren bij herhaling, een andere generatievolgorde en een groter profiel.
- Softwareversies, RNG-algoritme en serialisatieinstellingen worden vastgepind bij release.

## 7. Foutscenario's

De baseline bevat geen bewuste contractschendingen. Scenario's worden als afgeleide variant met eigen ID, manifest en verwachte mislukte kwaliteitscontrole gepubliceerd. Eerste kandidaten: dubbele ordersleutel, ontbrekende klantverwijzing en ongeldige korting. De baseline blijft onveranderd.

## 8. Publicatie en controles

Iedere datasetrelease bevat:

- `customers.parquet`, `products.parquet`, `orders.parquet`, `order_items.parquet`;
- een manifest met versies, configuratie, seed/streams, aantallen, checksums, verwachte aggregaties en controles;
- een kleine CSV-preview indien nodig voor beginners;
- validatie van PK/FK, grain, waardenbereik, datumregels, omzet, profielconsistentie en reproduceerbaarheid.

**Acceptatiecriteria:**

1. Alle baselinekwaliteitsregels slagen.
2. Herhaalde generatie met dezelfde vastgelegde omgeving levert identieke logische records.
3. SMALL-records blijven ongewijzigd in STANDARD en LARGE; STANDARD-records blijven ongewijzigd in LARGE.
4. MICRO-fixture heeft de voorgeschreven leergevallen en correcte verwijzingen.
5. Manifesten, checksums en controle-aggregaties zijn aanwezig.
6. Geen gepubliceerd bestand wordt stilzwijgend overschreven.

## 9. Nog open vóór implementatie

- Exacte statistische verdelingen en parameters.
- Formele afleiding van per-record randomstreams.
- Vastlegging van de concrete MICRO-recordselectie.
- Keuze van software-/serializer-versies en checksummethode.
- Beoordeling of de voorgestelde aantallen voldoende zijn voor alle bestaande boekhoofdstukken.

**Aanbevolen vervolgstap:** ontwerp het algoritme en de deterministische tests, implementeer daarna eerst STANDARD en leid de overige profielen af volgens dezelfde canonieke wereld.
