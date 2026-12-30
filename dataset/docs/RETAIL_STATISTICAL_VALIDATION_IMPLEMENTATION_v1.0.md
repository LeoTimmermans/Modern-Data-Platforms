# Implementatie statistische toetsmodule v1.0

**Status:** eerste uitvoerbare module, geen officiële datasetacceptatie.

## Bestanden

- `retail_statistical_validation_v1.py`: implementatie van `evaluate_statistical(...)`.
- `test_retail_statistical_validation_v1.py`: unit tests.
- `RETAIL_STATISTICAL_ACCEPTANCE_v1.0.yaml`: normatieve voorgestelde acceptatiecriteria.

## Uitgevoerde toetsen

1. Negen marginale categorische verdelingen op basis van de statistische YAML.
2. Afwijking in procentpunten ten opzichte van doelgewichten.
3. Tolerantie `max(0.03, 3*sqrt(p*(1-p)/n))` per categorie.
4. Detectie van onverwachte categorieën en ontbrekende waarnemingen.
5. Zoneafhankelijke verdeling van het aantal orderregels per order.
6. Verplichte aanwezigheid van didactische patronen per profiel.
7. Gestructureerd resultaat met `PASS`, `FAIL`, `NOT_APPLICABLE` en `NOT_IMPLEMENTED`.

## Belangrijke grenzen

- Deze toets vervangt **niet** de centrale contractvalidator. De twee modules moeten gezamenlijk worden uitgevoerd.
- Conditionele klantselectie, productpopulariteit, tijdsverdeling, cross-profile-vergelijking en onafhankelijke omzetherberekening zijn nog `NOT_IMPLEMENTED`.
- `release_accepted` blijft daarom bewust `False` en `release_status` wordt `NOT_READY` tenzij een geïmplementeerde toets faalt, dan `FAIL`.
- De tests gebruiken een expliciete, synthetische unit-testfixture. De eerdere SMALL-run is **niet opnieuw getoetst** in deze uitvoering, omdat de generatorbronbestanden en de volledige in-memory dataset niet beschikbaar waren in de huidige uitvoeromgeving.
- Voor een formele SMALL-toets moeten de eerdere generatorbestanden en statistische configuratie samen met deze module in het project aanwezig zijn.

## Projectlocaties

```text
dataset/
├── validation/
│   └── retail_statistical_validation_v1.py
├── tests/
│   └── test_retail_statistical_validation_v1.py
├── config/
│   └── RETAIL_STATISTICAL_ACCEPTANCE_v1.0.yaml
└── docs/
    └── RETAIL_STATISTICAL_VALIDATION_IMPLEMENTATION_v1.0.md
```

## Gebruik

```python
import yaml
from retail_statistical_validation_v1 import evaluate_statistical

with open('dataset/config/RETAIL_STATISTICAL_PARAMETERS_v1.0.yaml') as f:
    parameters = yaml.safe_load(f)
with open('dataset/config/RETAIL_STATISTICAL_ACCEPTANCE_v1.0.yaml') as f:
    acceptance = yaml.safe_load(f)

report = evaluate_statistical(
    customers, products, orders, order_items,
    parameters, acceptance, profile='SMALL'
)
print(report['release_status'])
```

De `customers`, `products`, `orders` en `order_items` zijn hier de eerder gegenereerde Python-records. Voor deze module zijn geen Parquet-bestanden nodig.
