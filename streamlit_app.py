import streamlit as st
from pathlib import Path

st.set_page_config(
    page_title="Trading App",
    page_icon="📊",
    layout="wide"
)

from Trading_App import app as trading_app
from CAPM_Return import app as capm_app


def read_file_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except Exception:
        return "Could not read file: " + str(path)


P = Path(__file__).parent


def render_home():
    st.title("Trading Guide App 📊")
    st.header("We provide the Greatest platform for you to collect all information prior to investing in stocks.")
    st.image("app.png")
    st.markdown("### We provide the following services:")


def render_raw_file(filename: str):
    p = P / filename
    content = read_file_text(p)
    st.subheader(f"Contents of {filename}")
    st.code(content, language="python")


pages = {
    "Home": render_home,
    "Trading App": lambda: trading_app(),
    "CAPM Return": lambda: capm_app(),
    "Show Trading_App.py (source)": lambda: render_raw_file("Trading_App.py"),
    "Show CAPM_Return.py (source)": lambda: render_raw_file("CAPM_Return.py"),
    "Show capm_functions.py (source)": lambda: render_raw_file("capm_functions.py"),
}


st.sidebar.title("Navigation")
choice = st.sidebar.selectbox("Go to", list(pages.keys()))

pages[choice]()
