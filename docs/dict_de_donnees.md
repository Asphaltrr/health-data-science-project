| **Colonne**    | **Signification**                          | **Type**                    | **Valeurs**                              |
| -------------- | ------------------------------------------ | --------------------------- | ---------------------------------------- |
| **ID**         | Identifiant du patient                     | numérique (inutile pour ML) | 1,2,3…                                   |
| **target**     | Issue clinique (Cible à prédire)           | catégorielle binaire        | **1 = survie**, **2 = décès**            |
| **age**        | Âge du patient                             | numérique                   | 7–80 ans                                 |
| **gender**     | Sexe                                       | catégorielle                | **1 = femme**, **2 = homme**             |
| **steroid**    | Traitement par stéroïdes                   | binaire                     | **1 = oui**, **2 = non**                 |
| **antivirals** | Traitement antiviral                       | binaire                     | **1 = oui**, **2 = non**                 |
| **fatigue**    | Fatigue clinique                           | binaire                     | **1 = oui**, **2 = non**                 |
| **malaise**    | Malaise                                    | binaire                     | **1 = oui**, **2 = non**                 |
| **anorexia**   | perte d’appétit                            | binaire                     | **1 = oui**, **2 = non**                 |
| **liverBig**   | Foie hypertrophié                          | binaire                     | **1 = oui**, **2 = non**                 |
| **liverFirm**  | Foie dur                                   | binaire                     | **1 = oui**, **2 = non**                 |
| **spleen**     | Rate palpable                              | binaire                     | **1 = oui**, **2 = non**                 |
| **spiders**    | Angiomes cutanés ("spiders")               | binaire                     | **1 = oui**, **2 = non**                 |
| **ascites**    | Présence d’ascite (liquide dans le ventre) | binaire                     | **1 = oui**, **2 = non**                 |
| **varices**    | Varices œsophagiennes                      | binaire                     | **1 = oui**, **2 = non**                 |
| **bili**       | Bilirubine (quantité de pigment biliaire)  | numérique (continu)         | ex : 0.9, 1.2, 3.4                       |
| **alk**        | Phosphatases alcalines (enzyme hépatique)  | numérique                   | ex : 85, 120, 200                        |
| **sgot**       | SGOT/AST (enzyme hépatique)                | numérique                   | ex : 18, 42, 150                         |
| **albu**       | Albumine dans le sang                      | numérique                   | ex : 3.5, 4.0                            |
| **protime**    | Temps de prothrombine (coagulation)        | numérique                   | ex : 10–20, mais parfois ?               |
| **histology**  | Résultat histologique (biopsie)            | binaire                     | **1 = résultat anormal**, **2 = normal** |
