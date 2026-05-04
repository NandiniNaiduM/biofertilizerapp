# SynCom Biofertilizer Premium App - Dynamic ML + API Version

This version keeps the same premium UI/report structure, but replaces the static rule-only prescription with:

- A trained RandomForest ML model
- Live Open-Meteo geocoding and weather API
- Live SoilGrids pH API
- Dynamic recommendation score/probabilities
- The same premium report layout you liked

## Run

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Optional: retrain model

A trained model is already included. To retrain:

```bash
python train_model.py
```

No API key is required.
