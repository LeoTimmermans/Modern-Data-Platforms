# Modern Data Platforms | Retail Data Contract v1.0

**Status:** Vastgesteld kerncontract; generatorconfiguratie nog niet vastgesteld  
**Contractversie:** 1.0.0  
**Domein:** Synthetische retailcase  
**Reikwijdte:** Customers, Products, Orders, OrderItems  
**Bron:** Gezamenlijk ontwerpbesluit na inventarisatie van de boekvoorbeelden  

> Dit contract specificeert de beoogde dataset, niet een reeds gerealiseerde of gevalideerde dataset. Een release mag pas `conform v1.0.0` heten wanneer de verplichte controles slagen.

## 1. Principes

- Eén logische retailwereld voor alle boekdelen, met reproduceerbare profielen.
- Geen persoonlijk identificeerbare echte gegevens; alle records zijn synthetisch.
- Tabellen zijn logisch gescheiden; een afgeleid overzicht is geen nieuwe bronentiteit.
- Identificaties zijn stabiele, niet-lege strings, uniek binnen hun entiteit.
- Tijden zijn UTC; geldbedragen zijn EUR exclusief btw.
- Decimalen worden exact berekend, niet met binaire floating-point als normatieve bron.
- Baseline-data voldoet aan alle regels; foutscenario's worden afzonderlijk gepubliceerd.

## 2. Tabellen en kolommen

`NOT NULL` betekent verplicht. `PK` betekent primaire sleutel, `FK` verwijst naar een bestaande rij.

### Customers (één rij per klant)

| Kolom | Logisch type | Verplichting | Regel |
|---|---|---|---|
| customer_id | string | PK, NOT NULL | Uniek, niet leeg, onveranderlijk binnen release |
| country | string(2) | NOT NULL | ISO 3166-1 alpha-2, hoofdletters; toegestane landen in configuratie |
| segment | string | NOT NULL | Waarde uit versiebeheerde segmentlijst |
| registration_date | date | NOT NULL | Geldige kalenderdatum |
| active | boolean | NOT NULL | Actuele status op de referentiedatum van de dataset |

### Products (één rij per product)

| Kolom | Logisch type | Verplichting | Regel |
|---|---|---|---|
| product_id | string | PK, NOT NULL | Uniek, niet leeg |
| product_name | string | NOT NULL | Niet leeg na trimmen |
| category | string | NOT NULL | Waarde uit versiebeheerde categorielijst |
| unit_price_eur | decimal(12,2) | NOT NULL | Catalogusprijs exclusief btw, >= 0 |
| active | boolean | NOT NULL | Actuele productstatus op referentiedatum |

### Orders (één rij per bestelling)

| Kolom | Logisch type | Verplichting | Regel |
|---|---|---|---|
| order_id | string | PK, NOT NULL | Uniek, niet leeg |
| customer_id | string | FK, NOT NULL | Verwijst naar Customers.customer_id |
| order_date | timestamp UTC | NOT NULL | Tijdzonebewust, eenduidig UTC |
| status | string | NOT NULL | Completed of Cancelled |
| channel | string | NOT NULL | Webshop, Store, App of Partner |

### OrderItems (één rij per orderregel)

| Kolom | Logisch type | Verplichting | Regel |
|---|---|---|---|
| order_id | string | PK-deel, FK, NOT NULL | Verwijst naar Orders.order_id |
| line_number | integer | PK-deel, NOT NULL | >= 1; uniek binnen order |
| product_id | string | FK, NOT NULL | Verwijst naar Products.product_id |
| quantity | integer | NOT NULL | >= 1 |
| unit_price_eur | decimal(12,2) | NOT NULL | Vastgelegde verkoopprijs per eenheid exclusief btw, >= 0 |
| discount_pct | decimal(5,2) | NOT NULL | Van 0.00 tot 100.00 inclusief |

**Samengestelde primaire sleutel:** `(order_id, line_number)`.

## 3. Relaties en cardinaliteiten

- Customers 1 -> 0..N Orders; iedere order heeft precies één klant.
- Orders 1 -> 1..N OrderItems; iedere order heeft minimaal één regel, ook indien geannuleerd.
- Products 1 -> 0..N OrderItems; iedere orderregel heeft precies één product.
- Er zijn in v1.0.0 geen Payments-, Returns- of Deliveries-tabellen.

## 4. Zakelijke berekeningen

Alle rekenstappen gebruiken decimalen. De normatieve afronding is **ROUND_HALF_UP op twee decimalen per orderregel**, na toepassing van de korting.

- `bruto_regelbedrag_eur = quantity * unit_price_eur`
- `netto_regelbedrag_eur = round_half_up(bruto_regelbedrag_eur * (1 - discount_pct / 100), 2)`
- `orderbedrag_eur = som(netto_regelbedrag_eur)` voor alle regels van één order
- `gerealiseerde_omzet_eur = som(orderbedrag_eur)` uitsluitend voor Orders.status = `Completed`
- `aantal_voltooide_orders = count(Orders)` met status `Completed`
- `gemiddelde_orderwaarde_eur = gerealiseerde_omzet_eur / aantal_voltooide_orders`; bij nul orders is de waarde `NULL`, niet nul.

**Catalogusprijs versus transactieprijs:** Products.unit_price_eur is de actuele catalogusprijs in de dataset. OrderItems.unit_price_eur is de vastgelegde historische transactieprijs; latere cataloguswijzigingen mogen oude orderregels niet wijzigen.

**Retouren:** niet gemodelleerd in v1.0.0. Gerealiseerde omzet is daarom omzet vóór eventuele retourcorrecties; noem deze metriek niet netto-omzet-na-retouren.

## 5. Datakwaliteitscontroles (verplicht)

1. Schema en logische types komen overeen met dit contract.
2. Alle verplichte velden zijn niet-null; verplichte strings zijn niet leeg.
3. PK's zijn uniek; alle FK's bestaan in hun doeltabel.
4. Elke order heeft minimaal één orderregel.
5. `line_number` is positief en uniek per order (opeenvolgende nummers zijn niet verplicht).
6. Hoeveelheden, prijzen en kortingen voldoen aan de vastgelegde grenzen.
7. Statussen, kanalen, segmenten, categorieën en landen voldoen aan de afgesproken lijsten.
8. Alle tijdstempels zijn UTC; kalenderdatums zijn geldig.
9. Geldbedragen en omzet volgen de voorgeschreven afronding en statusfiltering.
10. Geen scenariofouten in de baseline; iedere foutvariant heeft een afzonderlijke scenario-ID en verwachte testuitkomst.

## 6. Reproduceerbaarheid en publicatie

Iedere gepubliceerde datasetrelease heeft een manifest met minimaal:

- contractversie, datasetversie en generatorversie;
- broncodecommit of equivalente onveranderlijke bronreferentie;
- master seed, benoemde randomstreams en generatoralgoritme;
- profiel, scenario-ID, alle generatieparameters en referentiedatum;
- Python- en dependencyversies plus lockfile-identificatie;
- bestandsformaten, serialisatie-instellingen en sorteervolgorde;
- recordaantallen, schemafingerprints, checksums en validatieresultaten;
- vastgelegde controle-aggregaties voor de zakelijke berekeningen.

**Acceptatie:** dezelfde vastgelegde omgeving en configuratie levert dezelfde logische records en controle-aggregaties. Byte-identieke output wordt alleen gegarandeerd als de serializer en bestandsinstellingen eveneens vastliggen.

## 7. Configuratie die vóór datasetrelease verplicht moet worden ingevuld

Deze keuzes veranderen het kernschema niet, maar moeten als versiebeheerde configuratie worden vastgelegd voordat een generatorrelease wordt geaccepteerd:

1. De toegestane landen, klantsegmenten en productcategorieën.
2. De referentiedatum en het toegestane orderdatumbereik.
3. De aantallen en onderlinge samenhang voor MICRO, SMALL, STANDARD en LARGE.
4. De generatieregels en verdelingen, inclusief stabiele randomstreams.
5. Het beleid voor orderdatum versus klantregistratie en productbeschikbaarheid.
6. Eventuele foutscenario's en hun verwachte kwaliteitsmeldingen.

**Expliciet uitgesloten:** retouren, betalingen, leveringsevenementen, btw-afwikkeling, meerdere valuta en echte persoonsgegevens. Toevoeging vereist een nieuwe contractversie of een apart uitbreidingscontract.

## 8. Wijzigingsbeheer

- Correcties zonder semantische of schematische wijziging: patchversie.
- Achterwaarts compatibele optionele uitbreiding: minorversie, na impactanalyse.
- Wijziging van kolommen, sleutels, betekenis, grain, afronding of omzetdefinitie: majorversie.
- Een gepubliceerde datasetrelease wordt nooit stilzwijgend overschreven.

## 9. ER-diagram

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : plaatst
    ORDERS ||--|{ ORDER_ITEMS : bevat
    PRODUCTS ||--o{ ORDER_ITEMS : omvat

    CUSTOMERS {
        string customer_id PK
        string country
        string segment
        date registration_date
        boolean active
    }
    PRODUCTS {
        string product_id PK
        string product_name
        string category
        decimal unit_price_eur
        boolean active
    }
    ORDERS {
        string order_id PK
        string customer_id FK
        timestamp order_date
        string status
        string channel
    }
    ORDER_ITEMS {
        string order_id PK,FK
        int line_number PK
        string product_id FK
        int quantity
        decimal unit_price_eur
        decimal discount_pct
    }
```

**Status van dit document:** kerncontract v1.0.0 vastgelegd. De datasetgenerator en de concrete profielconfiguraties zijn nog niet vastgesteld of geïmplementeerd.
