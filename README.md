# ⚡ EnergyStock AI

**Peut-on prévoir l'action NextEra Energy sur cinq jours de bourse, à partir des cours du secteur de l'énergie ?**

**Réponse : non, pas de façon fiable.** Sur 5 485 jours testés, de 2005 à 2026, aucun modèle ne fait clairement mieux que la prévision la plus simple : « le cours ne bouge pas ».

### 👉 [Voir la démo en ligne](https://energystock-ai-336f6ab6fc72.herokuapp.com/)

[![Page de la démo : la réponse, trois chiffres clés et la comparaison des modèles](docs/images/demo.png)](https://energystock-ai-336f6ab6fc72.herokuapp.com/)

## Le problème et la solution

- **Le problème :** Un modèle peut sembler bon et ne rien apporter. Comment le savoir avant de lui faire confiance ?
- **La solution :** Une démo compare des modèles à la prévision la plus simple, sur 5 485 jours de bourse.
- **Le résultat :** Aucun modèle ne fait clairement mieux. Le projet le dit dès la première ligne.

## Pourquoi ce résultat est utile

Un modèle peut sembler bon tant qu'on ne le compare à rien. Ici, la forêt aléatoire prévoit bien la hausse ou la baisse 55,9 % du temps. Cela paraît encourageant, mais répondre « hausse » tous les jours donne 57,2 %.

Le projet montre comment vérifier une idée avant d'investir du temps ou de l'argent dedans.

| Prévision | Erreur moyenne (RMSE) | Erreur évitée | Incertitude (95 %) |
|---|---|---|---|
| Le cours ne bouge pas (référence) | 3,16 % | – | – |
| Moyenne passée | 3,15 % | +0,9 % | −0,01 à +1,9 % |
| Forêt aléatoire | 3,17 % | −0,1 % | −3,7 à +3,3 % |
| Régression linéaire | 3,18 % | −1,1 % | −7,6 à +4,4 % |

« Erreur évitée » : baisse de l'erreur quadratique par rapport à la référence.

## Côté produit

- **Pour qui :** une personne qui suit des titres d'énergie et se demande si un modèle peut l'aider à choisir lesquels regarder.
- **Décision éclairée :** faut-il se fier à ces prévisions ? La page répond dès la première ligne, puis montre les preuves.
- **Écarté volontairement :** les signaux « acheter » ou « vendre », car les résultats ne les justifient pas.

## Comment ça marche

```mermaid
flowchart LR
    A[Yahoo Finance] --> B[Collecte] --> C[Variables] --> D[Test sur le passé]
    D --> E[Page de démo]
    D --> F[Modèle final] --> G[API]
    D --> H[Suivi MLflow]
```

- **Données :** cours quotidiens depuis 2000 de 17 entreprises d'énergie. Une dix-huitième est écartée automatiquement, car son historique est trop incomplet.
- **Variables :** rendements récents du secteur, moyennes mobiles, RSI, volume et jour de la semaine.
- **Test :** cinq périodes successives. Chaque modèle n'apprend que sur le passé, avec cinq jours d'écart avant la période testée.
- **Incertitude :** calculée en tirant au hasard des blocs de 20 jours (bootstrap), car les périodes de cinq jours se chevauchent.

Outils : Python, Kedro, scikit-learn, MLflow, FastAPI, Streamlit, Evidently, Docker, GitHub Actions.

## Essayer

Avec Python 3.12 :

```bash
git clone https://github.com/youssoupha-marega/energy-stock-ai.git
cd energy-stock-ai
pip install -r requirements.txt
streamlit run dashboard/app.py
```

Ou avec Docker :

```bash
docker build -t energystock-ai .
docker run -p 8501:8501 energystock-ai
```

La page s'ouvre sur http://localhost:8501.

<details>
<summary>Refaire tous les calculs, lancer l'API et les tests</summary>

```bash
pip install -r requirements-dev.txt
kedro run                              # collecte, test et entraînement
pytest                                 # tests
python monitoring/drift_report.py      # rapport de dérive des données
uvicorn energystock_ai.api.main:app --app-dir src   # API : http://localhost:8000/docs
```

Les chiffres peuvent changer un peu : Yahoo Finance ajoute des jours et ajuste parfois l'historique.

</details>

## Limites

- Un seul titre étudié et un seul horizon.
- Seules des entreprises encore cotées aujourd'hui sont incluses.
- Les variables viennent uniquement des cours : ni nouvelles, ni résultats financiers, ni météo.
- La démo affiche des résultats enregistrés, pas une prévision en direct.

Projet de démonstration. Il ne constitue pas un conseil d'investissement.

---

Youssoupha Marega · [Site](https://www.youssouphamarega.com) · [GitHub](https://github.com/youssoupha-marega) · [LinkedIn](https://linkedin.com/in/youssoupha-marega) · [Licence MIT](LICENSE)
