# Centrale retailvalidatie v1.0

**Status:** werkende contractvalidator voor vier entiteiten, getest met de gegenereerde SMALL-baseline. Nog geen productieacceptatie of publicatie.

## Invoer

`validate_retail(customers, products, orders, order_items, cfg, max_issues=100)` verwacht iterables van dictionaries, met Python `date`, UTC `datetime` en `Decimal` waar het contract die vereist. De statistische YAML wordt als dictionary doorgegeven.

## Uitvoer

Een dictionary met `passed`, `issues`, `record_counts`, `metrics` en expliciete statusvelden voor nog ontbrekende statistische en reproduceerbaarheidscontroles. `passed` betreft uitsluitend de **geïmplementeerde contractchecks**.

## Controles

- Exacte kolomnamen en verplichte waarden.
- Primaire sleutels en samengestelde sleutel van orderregels.
- Vreemde sleutels tussen Customers/Orders en Products/OrderItems.
- Ten minste één orderregel per order.
- Geldige categorieën, segmenten, kanalen en statussen.
- UTC, toegestane orderperiode en orderdatum niet vóór klantregistratie.
- Decimalen op twee posities, geldige prijzen, kortingen en hoeveelheden.
- Gerealiseerde omzet met afronding per regel en uitsluitend voltooide orders.
- Geregistreerde verdelingsaantallen als diagnostiek.

## Grenzen

- De module materialiseert tabellen in geheugen; LARGE vereist een streamingvariant.
- Verdelingsaantallen zijn diagnostisch; statistische toleranties zijn nog niet vastgesteld.
- Het rapport bevat nog geen onafhankelijke vergelijking van twee runs, hashes of manifesten.
- Bij meer dan `max_issues` fouten wordt het rapport afgekapt.
- De eerste versie is bedoeld voor contractconforme generatoroutput en bekende foutscenario's; willekeurig corrupt Python-objectmateriaal kan nog extra defensieve foutafhandeling vereisen.

## Tests

De integratietests genereren SMALL (300 klanten, 80 producten, 1.000 orders) en toetsen een geldige baseline plus vier foutscenario's: dubbele order-ID, ontbrekende klant, ongeldige korting en order zonder regels.

## Plaatsing in project

- `dataset/validation/retail_validation_v1.py`
- `dataset/tests/test_retail_validation_v1.py`
- `dataset/docs/RETAIL_VALIDATION_DESIGN_v1.0.md`

Voor uitvoering vanuit deze projectstructuur moeten de imports naar een Python-package of expliciete modulepaden worden aangepast. De huidige tests zijn uitgevoerd met de bestanden naast elkaar.
