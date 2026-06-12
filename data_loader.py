# data_loader.py
import pandas as pd
import streamlit as st


@st.cache_data(show_spinner=False)
def load_all_files(files):
    """
    Load exported plot data Excel files.

    Required columns:
        axis | curve | x | y
    """
    all_files_data = []

    for f in files:
        df = pd.read_excel(f)

        required_cols = {"axis", "curve", "x", "y"}
        if not required_cols.issubset(df.columns):
            raise ValueError(
                f"{f.name} is not a valid exported plot data file"
            )

        all_files_data.append(
            {
                "name": f.name.replace(".xlsx", ""),
                "df": df,
            }
        )

    return all_files_data
