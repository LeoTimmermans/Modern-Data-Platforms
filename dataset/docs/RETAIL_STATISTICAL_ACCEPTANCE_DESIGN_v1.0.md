# Statistische acceptatiecriteria | MDP Retail v1.0

**Status:** vooraf geformuleerde engineering-acceptatiecriteria; de statistische toetsmodule is nog niet geïmplementeerd.  
**Configuratie:** `RETAIL_STATISTICAL_ACCEPTANCE_v1.0.yaml`  
**Afhankelijkheden:** Retail Data Contract v1.0, statistische parameters v1.0 en deterministisch algoritme v1.

## 1. Wat betekent acceptatie?

Een datasetrelease krijgt uitsluitend het oordeel **ACCEPTED** als:

1. Alle verplichte contractcontroles slagen.
2. De reproduceerbaarheidstests voor het betreffende profiel slagen.
3. Alle verplichte leergevallen of aanwezigheidseisen slagen.
4. Alle voor het profiel toepasselijke statistische frequentiecontroles slagen.
5. Alle overige verplichte conditionele controles zijn geïmplementeerd en geslaagd.
6. Het manifest, de versies en de controle-uitkomsten zijn vastgelegd.

Een ontbrekende verplichte controle betekent **NOT READY**, niet PASS. Een fout betekent FAIL. Diagnostische metingen mogen worden gerapporteerd maar tellen niet als bewijs van statistische acceptatie.

## 2. Marginale categorische verdelingen

Voor variabelen met een directe, constante gewichtentabel vergelijken we de geobserveerde fractie `q_i` met de doelkans `p_i = weight_i / sum(weights)`.

**Ontwerpgrens:**

`|q_i - p_i| <= max(0.03, 3 * sqrt(p_i * (1-p_i) / n))`

Hier is `n` het aantal records waarop de variabele betrekking heeft. De vaste ondergrens is **3 procentpunten**. De term met de wortel is gebaseerd op de standaardafwijking van een steekproeffractie bij een binomiaal model. Dit is een pragmatische **engineeringgrens**, geen formeel 99,7%-betrouwbaarheidsinterval en geen gezamenlijke hypothesetoets over alle categorieën. De binomiale standaardfout veronderstelt een passende onafhankelijke Bernoulli-benadering; bij afhankelijke of conditionele selecties is de formule niet zonder meer geldig. Zie NIST: https://www.itl.nist.gov/div898/handbook//eda/section3/eda366i.htm en de uitleg over steekproeffracties: https://ecampusontario.pressbooks.pub/introstats/chapter/6-3-sampling-distribution-of-the-sample-proportion/.

De grenzen zijn **voorstellen** en mogen niet achteraf worden verruimd omdat een specifieke run niet slaagt. Bij een mislukking onderzoeken we eerst of de generator, doelverdeling of steekproefomvang de oorzaak is.

### Direct te toetsen verdelingen

| Variabele | Populatie | Doelverdeling | Type controle |
|---|---|---|---|
| Land | Customers | NL 70 / BE 20 / DE 10 | Frequentie |
| Segment | Customers | Consumer 75 / Business 10 / Loyalty 15 | Frequentie |
| Actieve klant | Customers | 85 / 15 | Frequentie |
| Categorie | Products | Electronics 20 / Home 25 / Clothing 25 / Sports 15 / Books 15 | Frequentie |
| Actief product | Products | 90 / 10 | Frequentie |
| Status | Orders | Completed 92 / Cancelled 8 | Frequentie |
| Kanaal | Orders | Webshop 55 / Store 20 / App 20 / Partner 5 | Frequentie |
| Hoeveelheid | OrderItems | 1..5, gewichten 70/18/7/3/2 | Frequentie |
| Korting | OrderItems | 0/5/10/15/20/30%, gewichten 65/10/12/6/5/2 | Frequentie |

Een categorie met een verwacht aantal onder 5 mag niet automatisch als ontbrekend patroon worden afgekeurd; hiervoor is de normale benadering beperkt. Een chi-kwadraattoets kan als aanvullende diagnostiek dienen wanneer de verwachte aantallen voldoende groot zijn, maar vervangt niet de afgesproken acceptatiegrenzen. NIST bespreekt het gebruik van verwachte aantallen van minimaal vijf als vuistregel: https://www.itl.nist.gov/div898/handbook//prc/section2/prc211.htm.

## 3. Verschillen per profiel

**MICRO:** geen statistische frequentietoets. De selectie is bewust gecureerd en moet twintig orders, maximaal twaalf klanten en vijftien producten bevatten, met herhaalklant, multi-item order, annulering, korting, geen korting en meerdere kanalen. De aanwezigheid wordt deterministisch gecontroleerd.

**SMALL:** frequentietoetsen voor de direct geconfigureerde marginale verdelingen. Verplichte aanwezigheid van voltooide en geannuleerde orders, korting en geen korting, herhaalklant en multi-item order. Zeldzame categorieën zijn niet afzonderlijk verplicht als het verwachte aantal kleiner dan vijf is.

**STANDARD en LARGE:** dezelfde frequentietoetsen, plus aanwezigheid van alle verkoopkanalen en productcategorieën. De strakkere grens bij grotere `n` volgt automatisch uit de formule, tot de ondergrens van drie procentpunten.

## 4. Conditionele en samengestelde patronen

Deze mogen **niet** tegen eenvoudige globale percentages worden vergeleken:

- **Orderregels per order:** het doel verschilt per canonieke orderindexzone (1..1000, 1001..50000, 50001..2000000). Vergelijk per zone met de daar geconfigureerde gewichten.
- **Klantselectie:** de uiteindelijke segmentverdeling onder orders volgt niet rechtstreeks uit de segmentgewichten. De kandidaatselectie en de bestaande klantenpopulatie beïnvloeden het resultaat. Bereken de theoretische conditionele verwachting vanuit het daadwerkelijk geïmplementeerde algoritme, of markeer de toets als niet gereed.
- **Productpopulariteit:** de kans op een product hangt af van de toegestane pool per orderindexzone en de ranggewichten. Vergelijk per zone met de genormaliseerde gewichten.
- **Tijdspatronen:** jaar-, maand- en weekdaggewichten werken samen; de klantregistratiedatum beperkt de toegestane kalenderdagen. Bepaal daarom de verwachte kalenderverdeling conditioneel op de gekozen klanten en hun registratieperioden.
- **Omzet:** is geen voorgeschreven willekeurige verdeling. Controleer de exacte zakelijke berekening, niet een verzonnen omzetgemiddelde.

De conditionele toetsen moeten vóór een officiële release worden geïmplementeerd. Tot die tijd hebben ze status **NOT IMPLEMENTED**, ook als de baseline technisch correct is.

## 5. Statistische rapportage

Per categorie worden vastgelegd: `n`, verwacht aandeel, waargenomen aantal, waargenomen aandeel, absolute afwijking in procentpunten, berekende tolerantie en PASS/FAIL/NOT_APPLICABLE. Per conditioneel patroon ook de segmentatie- of zoneparameters. Het rapport bevat de gebruikte configuratiehash en algoritmeversie.

Een generator mag niet automatisch opnieuw draaien met een andere seed totdat de gewenste statistische uitkomst ontstaat. Dat zou selectie op acceptatie-uitkomst zijn. Een afkeuring leidt tot onderzoek, gedocumenteerde correctie en een nieuwe versie of expliciet herhaalde test met ongewijzigde regels.

## 6. Open acceptatiepunten

1. De huidige centrale validator rapporteert frequenties maar toetst nog geen statistische grenzen.
2. De conditionele verwachtingen voor klantselectie, productpopulariteit en tijdpatronen moeten uit de generator worden afgeleid.
3. De MICRO-fixture moet nog worden vastgelegd.
4. De cross-profile- en parallelle reproduceerbaarheidstests moeten nog worden uitgevoerd.
5. Er is nog geen release-manifest of Parquet-publicatie.

**Besluit:** deze specificatie is een ontwerp voor de volgende toetsimplementatie, niet een verklaring dat SMALL statistisch geaccepteerd is.
