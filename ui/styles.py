"""Custom CSS styling for the Intelligent Puzzle Solver Streamlit interface."""

import streamlit as st


CUSTOM_CSS = """
<style>
.main-header {
    background: linear-gradient(135deg, #0f172a 0%, #1e293b 55%, #0f766e 100%);
    padding: 1.4rem 1.8rem;
    border-radius: 14px;
    color: #f8fafc;
    margin-bottom: 1.2rem;
    border: 1px solid rgba(148, 163, 184, 0.25);
}
.main-header h1 {
    margin: 0;
    font-size: 1.9rem;
    font-weight: 700;
}
.main-header p {
    margin: 0.45rem 0 0 0;
    color: #cbd5e1;
    font-size: 0.98rem;
}
.puzzle-grid {
    display: grid;
    gap: 8px;
    background: #0f172a;
    padding: 12px;
    border-radius: 12px;
    width: fit-content;
    margin: 0.5rem auto;
    border: 2px solid #334155;
}
.puzzle-tile {
    width: 64px;
    height: 64px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.35rem;
    font-weight: 700;
    border-radius: 8px;
    background: #1e293b;
    color: #f8fafc;
    border: 1px solid #475569;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.25);
}
.puzzle-tile.correct {
    background: #065f46;
    border-color: #10b981;
    color: #ecfdf5;
}
.puzzle-tile.blank {
    background: #020617;
    border: 1px dashed #475569;
    color: transparent;
    box-shadow: none;
}
.sudoku-table {
    border-collapse: collapse;
    margin: 0.5rem auto;
    background: #0f172a;
    border: 3px solid #94a3b8;
}
.sudoku-cell {
    width: 40px;
    height: 40px;
    text-align: center;
    vertical-align: middle;
    font-size: 1.05rem;
    font-weight: 600;
    border: 1px solid #334155;
    color: #e2e8f0;
}
.sudoku-cell.given {
    background: #1e293b;
    color: #f8fafc;
    font-weight: 800;
}
.sudoku-cell.solved {
    background: #0f172a;
    color: #38bdf8;
}
.sudoku-cell.active-assign {
    background: #065f46;
    color: #ecfdf5;
}
.sudoku-cell.active-backtrack {
    background: #7f1d1d;
    color: #fee2e2;
}
.sudoku-cell.border-right {
    border-right: 3px solid #94a3b8;
}
.sudoku-cell.border-bottom {
    border-bottom: 3px solid #94a3b8;
}
.metric-note {
    font-size: 0.82rem;
    color: #94a3b8;
    margin-top: 0.25rem;
}
</style>
"""


def inject_custom_css() -> None:
    """Inject application-wide CSS into the active Streamlit page."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
