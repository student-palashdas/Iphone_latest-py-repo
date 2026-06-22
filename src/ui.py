from __future__ import annotations

import streamlit as st


def inject_global_css() -> None:
    st.markdown(
        """
        <style>
        .block-container {
            padding-top: 1.4rem;
            padding-bottom: 2rem;
            max-width: 1480px;
        }
        [data-testid="stSidebar"] {
            background: #090f1a;
            border-right: 1px solid rgba(148, 163, 184, 0.18);
        }
        h1, h2, h3 {
            letter-spacing: 0;
        }
        .hero {
            padding: 24px 26px;
            border: 1px solid rgba(148, 163, 184, 0.18);
            background:
                linear-gradient(135deg, rgba(45, 212, 191, 0.16), rgba(96, 165, 250, 0.08)),
                #0b1220;
            border-radius: 8px;
            margin-bottom: 18px;
        }
        .hero h1 {
            margin: 0;
            font-size: 2.05rem;
            line-height: 1.16;
        }
        .hero p {
            color: #cbd5e1;
            max-width: 980px;
            margin: 10px 0 0 0;
            font-size: 1rem;
        }
        .metric-card {
            min-height: 122px;
            padding: 18px;
            border-radius: 8px;
            border: 1px solid rgba(148, 163, 184, 0.18);
            background: #0f172a;
        }
        .metric-label {
            color: #94a3b8;
            font-size: 0.82rem;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            margin-bottom: 8px;
        }
        .metric-value {
            color: #f8fafc;
            font-size: 1.9rem;
            line-height: 1.1;
            font-weight: 700;
        }
        .metric-note {
            color: #a7f3d0;
            font-size: 0.84rem;
            margin-top: 8px;
        }
        .insight-box {
            padding: 16px 18px;
            border-radius: 8px;
            border: 1px solid rgba(45, 212, 191, 0.24);
            background: rgba(13, 148, 136, 0.08);
            color: #dbeafe;
        }
        .section-chip {
            display: inline-block;
            padding: 6px 10px;
            border-radius: 6px;
            background: rgba(45, 212, 191, 0.12);
            border: 1px solid rgba(45, 212, 191, 0.24);
            color: #99f6e4;
            font-size: 0.78rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-bottom: 10px;
        }
        .stTabs [data-baseweb="tab-list"] {
            gap: 6px;
            flex-wrap: wrap;
        }
        .stTabs [data-baseweb="tab"] {
            background: #111827;
            border-radius: 6px;
            border: 1px solid rgba(148, 163, 184, 0.16);
            padding: 9px 12px;
        }
        .stDataFrame {
            border: 1px solid rgba(148, 163, 184, 0.16);
            border-radius: 8px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def hero() -> None:
    st.markdown(
        """
        <div class="hero">
            <h1>iPhone Model Product Life Cycle Study</h1>
            <p>
               Interactive analytics dashboard for analyzing iPhone model life cycle, sales growth, adoption behavior, and market trends.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def metric_card(label: str, value: str, note: str = "") -> None:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_label(text: str) -> None:
    st.markdown(f'<div class="section-chip">{text}</div>', unsafe_allow_html=True)


def insight(text: str) -> None:
    st.markdown(f'<div class="insight-box">{text}</div>', unsafe_allow_html=True)
