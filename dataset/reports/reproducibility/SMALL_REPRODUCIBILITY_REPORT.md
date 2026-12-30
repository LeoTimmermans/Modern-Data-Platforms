# SMALL-reproduceerbaarheidstest | MDP Retail

**Status:** GESLAAGD voor geteste criteria

Twee afzonderlijke Python-processen genereerden onafhankelijk dezelfde SMALL-dataset in het geheugen. Er zijn **geen Parquet-bestanden of release-manifesten gepubliceerd**.

## Uitgevoerde controles

| Controle | Resultaat |
|---|---|
| Twee onafhankelijke processen | PASS |
| Alle records canoniek identiek | PASS |
| Alle vier tabelhashes identiek | PASS |
| Recordaantallen identiek | PASS |
| Zakelijke aggregaties identiek | PASS |
| Statistische verdelingen identiek | PASS |
| Contractcontrole A | PASS |
| Contractcontrole B | PASS |

## Aantallen

| Entiteit | Records |
|---|---:|
| customers | 300 |
| order_items | 1,872 |
| orders | 1,000 |
| products | 80 |

## Hashes (SHA-256 van canonieke JSON-records)

| Onderdeel | SHA-256 |
|---|---|
| customers | `f5d5b437bee7559b83f00fd990a9e35948af81649b0854bd536993f7864fe700` |
| order_items | `f4e701158bfbce7353e8a482cd6b33bca4906fa3436f06aa3462c78f781805f2` |
| orders | `6fec2d5157b93a2a8314201c0ded31d6cb9161138bacdc7fedd4be3fa1909dd4` |
| products | `c2dfd3134a4717f4661c6f518f4e28b9a0c5b7ffb9ed3e10c16261a3926324aa` |
| Alle records | `37b024287a69eda763107f08a9d60c2a2f077f63a0b6658723cf47ffc7b193a2` |

## Zakelijke aggregaties

| Metriek | Waarde |
|---|---|
| cancelled_orders | 78 |
| channel_counts | {'App': 238, 'Partner': 51, 'Store': 205, 'Webshop': 506} |
| completed_orders | 922 |
| discount_cases | {'positive': 660, 'zero': 1212} |
| realized_revenue_eur | 646206.97 |

## Statistische verdelingen

De volgende aantallen zijn exact gelijk tussen beide uitvoeringen. Ze zijn **nog niet getoetst aan statistische tolerantiegrenzen**.

### category

Books: 13, Clothing: 16, Electronics: 17, Home: 16, Sports: 18

### channel

App: 238, Partner: 51, Store: 205, Webshop: 506

### country

BE: 54, DE: 19, NL: 227

### discount_pct

0.00: 1212, 10.00: 224, 15.00: 120, 20.00: 98, 30.00: 38, 5.00: 180

### quantity

1: 1283, 2: 386, 3: 120, 4: 53, 5: 30

### segment

Business: 30, Consumer: 219, Loyalty: 51

### status

Cancelled: 78, Completed: 922

## Grenzen en vervolgstappen

- De test bewijst determinisme voor deze configuratie, Python-omgeving en SMALL-omvang; niet automatisch voor andere softwareversies.
- De hashes zijn berekend over canonieke JSON-representaties in geheugen, niet over gepubliceerde Parquet-bestanden.
- De validatiemodule voert nog geen formele statistische tolerantietoets uit.
- Onafhankelijke generaties zijn vergeleken, maar andere batchgroottes, parallelle uitvoering en LARGE zijn nog niet getest.
- Dit document is een **proefrapport**, geen officieel release-manifest.

## Bronbestanden

- `SMALL_RUN_A.json` en `SMALL_RUN_B.json` bevatten de volledige controle-uitkomsten, tabelhashes en verdelingsaantallen.
- `run_small_reproducibility.py` bevat het reproduceerbare testproces.
