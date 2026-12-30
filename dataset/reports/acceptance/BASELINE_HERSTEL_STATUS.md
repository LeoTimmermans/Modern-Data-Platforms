# Baselineherstel: verificatiestatus

De gebruiker heeft de originele deterministische basis, entiteitsgeneratoren, transactiegenerator, contractvalidator en statistische YAML aangeleverd. De broncode van de originele modules is gelezen.

## Vergelijking op broncodeniveau
- De oorspronkelijke randomafleiding gebruikt `mdp-record-hash-v1`, seed `20261229`, JSON-compacte sleutel en de eerste 64 bits van SHA-256. De reconstructie gebruikt dezelfde afleiding.
- De veldnamen, ID-opmaak, indexzones, gewogen klantselectie, kalenderkeuze, productrangweging en kortingstrekkingen lijken op broncodeniveau overeen te komen.
- De gereconstrueerde module bevat een eigen `canonical()` en `digest()`. De oorspronkelijke SMALL-run gebruikte mogelijk een andere canonicalizer; de oorspronkelijke rijdata en het oorspronkelijke uitvoerscript zijn hier niet als verifieerbare uitvoer beschikbaar.

## Vastgesteld
- Eerder gerapporteerde originele hash: `37b024287a69eda763107f08a9d60c2a2f077f63a0b6658723cf47ffc7b193a2`.
- Gereconstrueerde hash: `297e21bd04dc3384cdc53057dc26f391891af0cc3f18504c0169e666b05499b2`.
- Beide eerdere rapporten tonen 300 klanten, 80 producten, 1000 orders, 1872 orderregels en EUR 646206.97 omzet.
- Een gelijke aggregatie of broncodegelijkenis bewijst geen gelijke records.

## Nodige verificatie
`compare_original_small.py` genereert beide varianten met dezelfde configuratie, vergelijkt alle velden per primaire sleutel en berekent de hash van de originele records met dezelfde canonicalizer als de reconstructie. Het script is syntactisch gecontroleerd, maar nog niet uitgevoerd met de originele modules omdat deze niet als lokale uitvoerbare bestanden aanwezig zijn.

Als de veldvergelijking nul verschillen toont maar de oorspronkelijke hash afwijkt, onderzoek het originele `run_small_reproducibility.py` en de serialisatieregels. Als er veldverschillen zijn, rapporteer de eerste afwijkingen en de betreffende generatorfunctie.

**Release: NOT READY.**
