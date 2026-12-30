# Deterministisch generatiealgoritme | MDP Retail v1.0

**Status:** technisch algoritmeontwerp met uitvoerbare deterministische basisfuncties; **geen volledige datasetgenerator**.  
**Normatieve basis:** `RETAIL_DATA_CONTRACT_v1.0.md`, `RETAIL_DATASET_PROFILES_v1.0.yaml`.  
**Referentiecode:** `retail_determinism_v1.py`; tests: `test_retail_determinism_v1.py`.

## 1. Reproduceerbaarheidsniveau

We eisen (1) identieke logische records bij dezelfde configuratie, (2) onafhankelijkheid van generatievolgorde, (3) onveranderde bestaande records bij profielvergroting, (4) exact decimale financiële berekeningen. Byte-identieke Parquet-bestanden zijn een **aparte** eis waarvoor serializer en versies moeten worden vastgepind.

## 2. Stabiele randomafleiding: `mdp-record-hash-v1`

Gebruik niet één muterende globale RNG. Iedere willekeurige beslissing krijgt een sleutel:

`["mdp-record-hash-v1", master_seed, entity, record_id, field, draw]`

1. Serialiseer deze lijst naar UTF-8 JSON met `ensure_ascii=False`, `separators=(',', ':')`, zonder extra witruimte. Sleutelonderdelen zijn case-sensitive.
2. Bereken SHA-256 over de bytes.
3. Neem de eerste acht digestbytes als unsigned 64-bit integer, big endian.
4. Voor een keuze uit `n` mogelijkheden gebruik rejection sampling met `limit = 2**64 - (2**64 % n)` en herhaal met `draw + 1` wanneer de waarde >= limit is.
5. Indexeer een **stabiel geordende** lijst met `value % n`.
6. Voor een fractie in [0,1): deel het 64-bit integer exact door `2**64` in decimale rekenkunde.

**Waarom deze methode?** Elke beslissing is adresseerbaar met een record-ID en veldnaam. Het toevoegen van een andere kolom of een extra record verschuift bestaande randomtrekkingen niet. Dit is een ontwerp voor reproduceerbaarheid, **niet** voor cryptografische geheimhouding of privacy.

**Compatibiliteit:** de eerder voorgestelde `PCG64` in de YAML is hiermee **vervangen als normatieve bron van recordwaarden**. De definitieve configuratie moet `bit_generator: null` en `algorithm: mdp-record-hash-v1` opnemen, of PCG64 uitsluitend voor expliciet niet-normatieve simulaties reserveren. Gebruik beide algoritmen niet door elkaar voor dezelfde records.

## 3. Entiteitsgeneratie in vaste logische volgorde

### Customers

- Genereer canonieke ID's `C00000001` enzovoort op basis van klantindex.
- Kies land en segment via benoemde velden `country` en `segment` en versiebeheerde lijsten.
- Bepaal `registration_date` via een afzonderlijk, gespecificeerd datumalgoritme; houd rekening met de orderperiode.
- Bepaal `active` op de vaste referentiedatum. De status is geen willekeurige eigenschap die per profiel mag veranderen.

### Products

- Genereer `P000001` enzovoort.
- Kies categorie uit een vaste lijst en productnaam via een versiebeheerde naamcatalogus of deterministisch sjabloon.
- Bereken de catalogusprijs met exact vastgelegde prijsschalen, daarna `Decimal(12,2)`.
- Bepaal `active` op de referentiedatum.

### Orders

- Genereer `O0000000001` enzovoort.
- Wijs de klant toe via een **indexafhankelijke pool** die in SMALL, STANDARD en LARGE dezelfde ID voor dezelfde order oplevert:
  - orderindex 1..1000: klanten 1..300;
  - orderindex 1001..50000: klanten 1..12000;
  - orderindex 50001..2000000: klanten 1..250000.
- Kies status en kanaal uit de vastgelegde lijsten, met afzonderlijke veldsleutels.
- Genereer `order_date` deterministisch binnen de contractperiode en niet vóór de registratiedatum van de gekozen klant.

### OrderItems

- Bepaal het aantal regels op basis van order-ID en veld `item_count`:
  - orderindex 1..1000: 1..5;
  - 1001..50000: 1..6;
  - 50001..2000000: 1..8.
- Maak `line_number` 1..N en gebruik voor elke regel de sleutel `order_id + ':' + line_number`.
- Kies `product_id` met een indexafhankelijke pool:
  - orderindex 1..1000: producten 1..80;
  - 1001..50000: producten 1..500;
  - 50001..2000000: producten 1..3000.
- Genereer hoeveelheid, transactieprijs en korting met **eigen** benoemde velden en stabiele regels.
- Gebruik `ROUND_HALF_UP` per regel na korting; bereken omzet alleen over `Completed`.

De precieze statistische verdelingen, prijscatalogus, klantregistratiedatums en kansgewichten moeten vóór de volledige generatorrelease worden gespecificeerd. Het deterministische algoritme legt de **bron van willekeur** vast, niet automatisch de zakelijke verdeling.

## 4. Profielen en MICRO

SMALL, STANDARD en LARGE zijn prefixes van dezelfde canonieke orderreeks. Alle bestaande orders en orderregels moeten in een groter profiel bytegelijk zijn op **canoniek geserialiseerd recordniveau**. Nieuwe klant- en productrecords mogen worden toegevoegd zonder bestaande te wijzigen.

MICRO is geen prefixgarantie: kies twintig orders met een deterministische selectieprocedure uit een vastgelegde kandidaatpool. Selecteer op expliciete leergevallen: herhaalklant, meerdere regels, annulering, korting, nul korting en meerdere kanalen. Publiceer een `micro_selection.json` met geselecteerde order-ID's en een manifest met de bijbehorende klanten/producten. De beoogde limieten van 12 klanten, 15 producten en maximaal vier regels per order zijn harde selectievoorwaarden; als de kandidaatpool geen oplossing biedt, moet de generatie falen en niet stilzwijgend records veranderen.

## 5. Datavalidatie

De generator mag pas een release publiceren na:

- Schema-, PK-, FK-, null- en waardebereikcontroles.
- Controle dat elke order minimaal één regel heeft.
- Controle dat elke orderdatum binnen de periode en na klantregistratie valt.
- Controle van exact decimale omzet en afronding.
- Controle dat identieke records onafhankelijk zijn van generatievolgorde en parallelle partitiegrenzen.
- Vergelijking van SMALL-records met STANDARD/LARGE en STANDARD met LARGE.
- Herhaaltest op twee schone uitvoeringen met identieke dependency-lockfile.
- Vastlegging van SHA-256 checksums van canonieke records en gepubliceerde bestanden.

## 6. Manifest en versiebeheer

Per release: contractversie, configuratieversie, algoritmeversie, seed, profiel, scenario, tijdsperiode, configuratiehash, dependency-lockhash, recordaantallen, schemafingerprints, aggregaties, canonieke-recordhashes, bestandschecksums en testresultaten. Een wijziging in algoritme of veldafleiding vereist een nieuwe datasetrelease en expliciete impactanalyse.

## 7. Teststrategie

De meegeleverde tests bewijzen de basisprimitieven: herhaalbaarheid, volgorde-onafhankelijkheid, veldisolatie, prefixstabiliteit op primitiefniveau, geldige indexbereiken en financiële afronding. **Ze bewijzen nog niet dat de volledige retaildataset voldoet**, want de entiteitsgenerator en de exacte verdelingen zijn nog niet geïmplementeerd.

### Volgende implementatiestap

1. Pas de YAML aan naar de definitieve hash-gebaseerde algoritme-ID.
2. Definieer de statistische parametercatalogus en datum-/prijsregels.
3. Bouw de vier entiteitsgeneratoren met deze basisprimitieven.
4. Implementeer contracttests, profielconsistentietests en manifesten.
5. Genereer eerst een beperkte testrelease en publiceer pas na alle controles.
