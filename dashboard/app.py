"""Démo : les cours du secteur aident-ils à prévoir l'action NextEra Energy ?"""

import json
from datetime import date
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

DEMO = Path(__file__).resolve().parent.parent / "demo"
NAMES = {
    "moyenne_passee": "Moyenne passée",
    "regression_lineaire": "Régression linéaire",
    "foret_aleatoire": "Forêt aléatoire",
}
BLUE, INK, MUTED, GRID = "#257de0", "#191919", "#666666", "#e6e6e6"


def pct(value: float, digits: int = 1, sign: bool = False) -> str:
    text = f"{100 * value:{'+' if sign else ''}.{digits}f}"
    return text.replace(".", ",").replace("-", "−") + " %"


def verdict(models: dict) -> tuple[str, str]:
    learned = {k: models[k] for k in ("regression_lineaire", "foret_aleatoire")}
    winners = [NAMES[k].lower() for k, m in learned.items() if m["gain_ic95"][0] > 0]
    if winners:
        return (
            "Oui, un peu.",
            (
                f"Sur le passé testé, ce modèle fait mieux que « le cours ne bouge pas » : "
                f"{', '.join(winners)}."
            ),
        )
    return (
        "Non, pas de façon fiable.",
        (
            "Aucun modèle testé ne fait clairement mieux que la prévision la plus simple : "
            "« le cours ne bouge pas »."
        ),
    )


def base_layout(fig: go.Figure, height: int) -> go.Figure:
    fig.update_layout(
        height=height,
        margin={"l": 55, "r": 15, "t": 40, "b": 45},
        plot_bgcolor="#ffffff",
        paper_bgcolor="#ffffff",
        font={"color": MUTED, "size": 14},
        separators=", ",
        legend={"orientation": "h", "y": 1.02, "yanchor": "bottom", "x": 0},
    )
    fig.update_xaxes(gridcolor=GRID, zeroline=False)
    fig.update_yaxes(gridcolor=GRID, zeroline=False)
    return fig


def gain_chart(models: dict) -> go.Figure:
    keys = list(NAMES)[::-1]
    gains = [100 * models[k]["gain_vs_reference"] for k in keys]
    lows = [100 * models[k]["gain_ic95"][0] for k in keys]
    highs = [100 * models[k]["gain_ic95"][1] for k in keys]
    fig = go.Figure(
        go.Scatter(
            x=gains,
            y=[NAMES[k] for k in keys],
            mode="markers",
            marker={"size": 12, "color": BLUE, "line": {"width": 2, "color": "#ffffff"}},
            error_x={
                "type": "data",
                "symmetric": False,
                "array": [h - g for h, g in zip(highs, gains)],
                "arrayminus": [g - low for g, low in zip(gains, lows)],
                "color": BLUE,
                "thickness": 2,
                "width": 0,
            },
            customdata=list(zip(lows, highs)),
            hovertemplate="%{y} : %{x:.1f} %<br>Entre %{customdata[0]:.1f} % et "
            "%{customdata[1]:.1f} %<extra></extra>",
        )
    )
    fig.add_vline(x=0, line={"color": MUTED, "width": 1.5, "dash": "6px,4px"})
    fig.add_annotation(
        x=0,
        y=1.0,
        yref="paper",
        yanchor="bottom",
        showarrow=False,
        text="0 % : « le cours ne bouge pas »",
        font={"color": INK, "size": 13},
    )
    fig = base_layout(fig, 270)
    for name, low in zip(keys, lows, strict=True):
        fig.add_annotation(
            x=low,
            y=NAMES[name],
            text=NAMES[name],
            showarrow=False,
            xanchor="left",
            yanchor="bottom",
            yshift=6,
            font={"color": INK, "size": 14},
        )
    fig.update_layout(margin_l=10)
    fig.update_xaxes(ticksuffix=" %", title="Erreur évitée (à droite : meilleur)")
    fig.update_yaxes(showticklabels=False, showgrid=False)
    return fig


def recent_chart(predictions: pd.DataFrame, model: str) -> go.Figure:
    recent = predictions.tail(250)
    fig = go.Figure()
    for column, label, color in (
        ("reel", "Ce qui s'est passé", "#8a8a8a"),
        (model, "Ce que le modèle prévoyait", BLUE),
    ):
        fig.add_scatter(
            x=recent["date"],
            y=100 * recent[column],
            name=label,
            mode="lines",
            line={"color": color, "width": 2},
            hovertemplate="%{y:.1f} %",
        )
    fig = base_layout(fig, 340)
    fig.update_layout(hovermode="x unified")
    fig.update_xaxes(showgrid=False, tickformat="%m/%Y", hoverformat="%d/%m/%Y")
    fig.update_yaxes(ticksuffix=" %", title=None)
    return fig


def main() -> None:
    st.set_page_config(page_title="EnergyStock AI", page_icon="⚡", layout="centered")
    metrics = json.loads((DEMO / "metrics.json").read_text(encoding="utf-8"))
    predictions = pd.read_csv(DEMO / "predictions.csv", parse_dates=["date"])
    models = metrics["modeles"]
    last_day = date.fromisoformat(metrics["fin"])
    best = min(("regression_lineaire", "foret_aleatoire"), key=lambda k: models[k]["rmse"])

    st.title("⚡ EnergyStock AI")
    st.markdown(
        "**Peut-on prévoir l'action NextEra Energy sur cinq jours de bourse, "
        "à partir des cours du secteur de l'énergie ?**"
    )
    answer, detail = verdict(models)
    with st.container(border=True):
        st.subheader(answer)
        st.write(detail)

    period = f"{metrics['debut'][:4]} à {metrics['fin'][:4]}"
    days = f"{metrics['n_jours']:,}".replace(",", " ")
    a, b, c = st.columns(3)
    a.metric("Jours testés", days, help=f"Période : {period}")
    b.metric("Hausse ou baisse bien prévue", pct(models[best]["bon_sens"]))
    c.metric("En disant toujours « hausse »", pct(metrics["part_hausses"]))

    st.subheader("Les modèles font-ils mieux que la prévision la plus simple ?")
    st.plotly_chart(gain_chart(models), theme=None, config={"displayModeBar": False})
    st.caption(
        "Le point montre le résultat, le trait son incertitude (95 %). "
        "Un modèle n'est convaincant que si tout son trait est à droite de zéro."
    )

    st.subheader("Prévision et réalité, sur les 250 derniers jours testés")
    st.plotly_chart(recent_chart(predictions, best), theme=None, config={"displayModeBar": False})
    st.caption(f"Rendement sur cinq jours de bourse. Modèle affiché : {NAMES[best].lower()}.")

    with st.expander("Voir les chiffres"):
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "Modèle": NAMES.get(k, "Le cours ne bouge pas"),
                        "Erreur moyenne (RMSE)": pct(m["rmse"], 2),
                        "Erreur évitée": pct(m["gain_vs_reference"], 1, True)
                        if "gain_vs_reference" in m
                        else "référence",
                        "Hausse ou baisse bien prévue": pct(m["bon_sens"])
                        if "bon_sens" in m
                        else "–",
                    }
                    for k, m in models.items()
                ]
            ),
            hide_index=True,
        )
    with st.expander("Comment le test est fait"):
        st.markdown(
            "- Chaque prévision vient d'un modèle entraîné **seulement sur le passé**.\n"
            "- Cinq périodes successives sont testées, pas une seule choisie après coup.\n"
            "- Les modèles sont comparés à deux prévisions naïves.\n"
            "- Limites : un seul titre étudié, pas de frais de transaction, et seules des "
            "entreprises encore cotées aujourd'hui."
        )
    st.caption(
        f"Données : Yahoo Finance, jusqu'au {last_day:%d/%m/%Y}. Projet de démonstration, "
        "pas un conseil d'investissement. "
        "[Code source](https://github.com/youssoupha-marega/energy-stock-ai)"
        " · [Site de l'auteur](https://www.youssouphamarega.com)"
    )


main()
