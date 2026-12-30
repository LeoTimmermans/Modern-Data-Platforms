# Retail quota generation v2.0 (ontwerp)

**Status:** concept, niet bevroren. **Contract:** RETAIL_DATA_CONTRACT_v1.0 blijft leidend. **Compatibiliteit:** generator v1 en zijn baseline blijven ongewijzigd.

## Doel en afbakening
Voor vijf categorische velden worden aantallen per *volledig canoniek blok* exact bepaald. Overige verdelingen blijven probabilistisch. Dit is een synthetische engineeringkeuze, geen claim over werkelijke retailverdelingen.

## Normatief algoritme
1. Laad de bestaande statistische configuratie en de v2-distributieconfiguratie. Valideer categorieën, unieke namen, niet-negatieve gehele gewichten, som > 0 en stabiele categorievolgorde. De `source`-sleutels worden bij integratie gecontroleerd tegen de daadwerkelijke YAML-structuur; ontbrekende of afwijkende paden zijn een configuratiefout.
2. Verdeel elke entiteit in vaste indexblokken. Voor orders: indices 1–1000, 1001–2000, enz. Customers: 300; Products: 80. De blokgrootte is versiegebonden.
3. Bereken per volledig blok van grootte N en gewicht w_i de rationale ideale quota N*w_i/sum(w). Neem de gehele delen en verdeel de resterende plaatsen aan de grootste restfracties, met configuratievolgorde als tie-breaker.
4. Maak per record in het volledige blok een SHA-256-rangsleutel. Encodeer de velden `[algorithm, master_seed, entity, field, block_index, record_id]` als UTF-8 met per veld een vier-byte big-endian lengteprefix. Sorteer op de 32 ruwe hashbytes, vervolgens op de canonieke record-ID als UTF-8 bytes.
5. Wijs de eerste q_1 records de eerste categorie toe, daarna q_2, enzovoort. Sla de mapping niet afhankelijk van iteratievolgorde op. Voor meerdere velden wordt de veldnaam in de hash meegenomen.
6. Voor gedeeltelijke blokken: genereer de mapping alsof het volledige blok bestaat en neem uitsluitend de benodigde records. Herbereken nooit quota op basis van de actuele profielgrootte.
7. Maak vervolgens de overige velden met bestaande deterministische functies; valideer datakwaliteit en de relevante verdelingen.

## SMALL-voorbeeld
Bij 1000 orders en kanaalgewichten 55:20:20:5: Webshop 550, Store 200, App 200, Partner 50. Exacte aantallen gelden voor het volledige blok, niet noodzakelijk voor een prefix van bijvoorbeeld 100 orders.

## Reproduceerbaarheid en profielconsistentie
Een gegeven record-ID behoudt bij identieke algoritmeversie, seed, configuratie en blokgrootte dezelfde categoriewaarde. Uitbreiding met volledige blokken verandert bestaande records niet. Een prefix van een volledig blok is eveneens stabiel, maar kan afwijken van de doelpercentages. MICRO is een expliciete ID-selectie; selectiecriteria en IDs moeten worden vastgelegd en zijn niet automatisch een prefix.

De exacte blokquota kunnen niet tegelijk voor *iedere* willekeurige prefix gelden zonder aanvullende beperkingen. Een wijziging van gewichten, categorievolgorde, blokgrootte, seed, ID-regels of hashing is een nieuwe generator-/datasetversie. Een exacte quota-garantie impliceert geen onafhankelijkheid van de categorietoewijzingen binnen een blok.

## Integratie
Voeg een aparte `retail_quota_v2.py` toe; overschrijf de v1-modules niet. Integreer toewijzing in Customers, Products en Orders, vóór publicatie. De YAML hierboven is een contractspecificatie; de werkelijke statistische configuratiestructuur moet tijdens implementatie worden gecontroleerd. Test gecombineerde velden, nulgewichten, tie-breakers en blokkruisingen. Dezelfde financiële omzetdefinitie en referentiële regels blijven gelden.

## Acceptatie
- Volledige blokken: exact de berekende aantallen, afwijking 0.
- Gedeeltelijke blokken: exacte overeenkomst met de vastgelegde volledige-blokmapping voor dezelfde record-ID's, niet met proportionele quota.
- Herhaalbaarheid, volgordeonafhankelijkheid, prefixconsistentie en onafhankelijkheid van batchindeling.
- Contractvalidatie, onafhankelijke omzetberekening en alle overige verplichte statistische controles slagen.
- Manifest bevat configuratie- en broncodeversie, canonieke serialisatie, aantallen en checksums.

## Open ontwerpbesluiten
De bronpaden van status-, land-, segment- en categoriewegingen moeten aan de bestaande YAML worden getoetst. Ook moet worden bepaald of 300/80 als vaste blokgroottes voor Customers/Products bij alle profielen wenselijk blijven. Pas na tests en expliciete goedkeuring bevriezen.
