import os
import asyncio
import subprocess
import streamlit as st
import nest_asyncio
from jinja2 import Environment, FileSystemLoader, select_autoescape

# Reusar tu lógica existente
from app import (
    get_main_page_matches_async,
    normalize_handicap_to_half_bucket_str,
)
from modules.estudio_scraper import (
    obtener_datos_completos_partido,
    format_ah_as_decimal_string_of,
)


def ensure_playwright_installed_once():
    """Descarga Chromium para Playwright la primera vez si falta."""
    try:
        # Directorio por defecto donde Playwright guarda navegadores
        cache_dir = os.path.expanduser("~/.cache/ms-playwright")
        chromium_path = os.path.join(cache_dir, "chromium")
        if os.path.isdir(chromium_path) and os.listdir(chromium_path):
            return
        subprocess.run(["python", "-m", "playwright", "install", "chromium"], check=False)
    except Exception:
        pass


@st.cache_resource(show_spinner=False)
def get_jinja_env():
    return Environment(
        loader=FileSystemLoader("templates"),
        autoescape=select_autoescape(["html", "xml"]),
        enable_async=False,
    )


def render_estudio_html(datos_partido: dict) -> str:
    env = get_jinja_env()
    template = env.get_template("estudio.html")
    # Pasamos la función de formato tal como en Flask
    html = template.render(data=datos_partido, format_ah=format_ah_as_decimal_string_of)
    return html


def main():
    st.set_page_config(page_title="Próximos Partidos", layout="wide")
    nest_asyncio.apply()
    ensure_playwright_installed_once()

    st.title("Próximos Partidos (Streamlit)")
    st.info("Esta vista replica la lógica de la app original.")

    # Filtro de hándicap
    col1, col2 = st.columns([3, 1])
    with col1:
        handicap_filter = st.text_input("Filtrar por hándicap (ej: 0, 0.25, 0.5, 1)", value="")
    with col2:
        apply = st.button("Aplicar filtro")

    # Obtener partidos
    with st.spinner("Cargando próximos partidos..."):
        try:
            async def _fetch():
                return await get_main_page_matches_async(
                    limit=20,
                    offset=0,
                    handicap_filter=handicap_filter if apply and handicap_filter else None,
                )
            try:
                matches = asyncio.run(_fetch())
            except RuntimeError:
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    matches = loop.run_until_complete(_fetch())
                else:
                    matches = loop.run_until_complete(_fetch())
        except Exception as e:
            st.error(f"No se pudieron cargar los partidos: {e}")
            matches = []

    if not matches:
        st.warning("No se encontraron partidos o el scraper no devolvió datos.")
        return

    # Opciones de hándicap normalizadas
    try:
        opts = sorted({
            normalize_handicap_to_half_bucket_str(m.get("handicap"))
            for m in matches if normalize_handicap_to_half_bucket_str(m.get("handicap")) is not None
        }, key=lambda x: float(x))
    except Exception:
        opts = []

    if opts:
        st.caption("Hándicaps disponibles: " + ", ".join(opts))

    # Tabla sencilla de partidos
    st.subheader("Lista de partidos")
    for m in matches:
        with st.container(border=True):
            top = st.columns([2, 3, 2, 2, 2])
            top[0].markdown(f"**{m['time']}**")
            top[1].markdown(f"**{m['home_team']}** vs **{m['away_team']}**")
            top[2].markdown(f"AH: `{m['handicap']}`")
            top[3].markdown(f"O/U: `{m['goal_line']}`")
            show_estudio = top[4].button("Ver estudio", key=f"study_{m['id']}")

            if show_estudio:
                with st.spinner("Obteniendo análisis completo del partido..."):
                    data = obtener_datos_completos_partido(m["id"]) or {}
                if isinstance(data, dict) and data.get("error"):
                    st.error(f"Error: {data.get('error')}")
                else:
                    html = render_estudio_html(data)
                    st.components.v1.html(html, height=1200, scrolling=True)


if __name__ == "__main__":
    main()
