# MDP Retail SMALL v2 | Referentiedataset

**Status:** READY & ARCHIVED (lokaal). **Externe publicatie:** niet uitgevoerd.  
**Reikwijdte:** SMALL v2. STANDARD en LARGE zijn uitsluitend via gerichte grensproeven onderzocht.

## 1. Locaties binnen het Quarto-project

- Dataset: `dataset/releases/mdp-retail-small-v2/`
- Release-manifest: `dataset/releases/mdp-retail-small-v2/manifest.json`
- Archief: `dataset/archives/mdp-retail-small-v2-approved.zip`
- Archiefchecksum: `dataset/archives/mdp-retail-small-v2-approved.zip.sha256`
- Acceptatiebewijs: `dataset/reports/acceptance/`
- Generatorcode: `dataset/generators/`
- Configuratie: `dataset/config/`

## 2. Entiteiten

| Entiteit | Records | Primaire sleutel | Belangrijkste velden |
|---|---:|---|---|
| Customers | 300 | `customer_id` | `country`, `segment`, `registration_date`, `active` |
| Products | 80 | `product_id` | `product_name`, `category`, `unit_price_eur`, `active` |
| Orders | 1.000 | `order_id` | `customer_id`, `order_date`, `status`, `channel` |
| OrderItems | 1.872 | (`order_id`, `line_number`) | `product_id`, `quantity`, `unit_price_eur`, `discount_pct` |

Relaties: `orders.customer_id → customers.customer_id`; `order_items.order_id → orders.order_id`; `order_items.product_id → products.product_id`.

## 3. Reproduceerbaarheid

- Master seed: `20261229`.
- Customers/Products/OrderItems: v2-entiteitsgeneratoren.
- Orders: `generate_orders_v2_fixed()` voor de gecorrigeerde segmentselectie.
- De v1-generatoren en oorspronkelijke v1-baseline blijven ongewijzigd.
- Herhaal de generatie en vergelijk zowel canonieke records als de Parquet-checksums uit het release-manifest. Byte-identieke Parquet-uitvoer kan ook afhangen van writer-/libraryversies.

## 4. Normatieve configuraties

- `RETAIL_DATASET_PROFILES_v1.1.yaml`
- `RETAIL_DISTRIBUTION_CONTROL_v2.0.yaml`
- `RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml`
- `RETAIL_STATISTICAL_ACCEPTANCE_v1.0.yaml`

De acceptatie-YAML is **nieuw normatief vastgesteld**, niet teruggevonden als historisch origineel. Gebruik de exacte SHA-256-waarden in `manifest.json` en het goedkeuringsrecord.

## 5. Acceptatie en herkomst

- Centrale contractvalidatie: PASS.
- Statistische marginale en zonecontroles: 45 PASS, 0 FAIL.
- Klantselectie per segment: PASS.
- Productpopulariteit: PASS.
- Conditionele kalendercontrole (maand, weekdag, jaar): PASS.
- Onafhankelijke omzetherberekening: PASS.
- Reproduceerbaarheid tussen Python-processen: PASS.
- STANDARD-prefixgrens en LARGE-grens (order 50.001): PASS.
- Formele goedkeuring: Leo Timmermans, 2026-12-30T14:00:17.293207+00:00.
- Centrale release-gate: READY.
- Lokale Parquet-verpakking en ZIP-archief: VERIFIED.

### Archiefintegriteit

SHA-256 `mdp-retail-small-v2-approved.zip`:

`1755ecb06b2108779d79a1c1fb81e1428882bcd93da6485ca4e1f86475a5d195`

Controleer bij distributie opnieuw de SHA-256 en behoud het oorspronkelijke archief als referentie.

## 6. Gebruik in het boek

Deze dataset is geschikt als gedeelde synthetische retailreferentie voor oefeningen met:

- DataFrames, joins en sleutelrelaties.
- Parquet, Arrow en kolomgerichte opslag.
- SQL, DuckDB, Pandas en Polars.
- ETL/ELT, datakwaliteit en validatie.
- Omzetanalyses, segmentatie en tijdreeksverkenning.

**Belangrijk:** koppeling aan specifieke hoofdstukken moet afzonderlijk worden geverifieerd aan de hand van de actuele Quarto-bronbestanden. Geen echte persoonsgegevens; gewichten zijn synthetische ontwerpaannames.

## 7. Beperkingen en releasebeheer

- Alleen SMALL v2 is formeel vrijgegeven.
- STANDARD/LARGE zijn niet volledig gegenereerd of statistisch geaccepteerd.
- Lokale ZIP met checksum is controleerbaar, maar niet automatisch WORM-/onveranderlijke opslag.
- Geen externe publicatie of permanente downloadlocatie vastgesteld.
- Overschrijf de goedgekeurde release niet; maak voor wijzigingen een nieuwe versie en doorloop de acceptatie opnieuw.
