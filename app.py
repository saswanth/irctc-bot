from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from src.irctc_agent.dataset_agent import DatasetIRCTCAgent

st.set_page_config(page_title="IRCTC Dataset Agent", page_icon=":train:", layout="wide")


@st.cache_resource
def get_agent() -> DatasetIRCTCAgent:
    return DatasetIRCTCAgent("Railway Ticket Confirmation.csv")


def render_overview(agent: DatasetIRCTCAgent) -> None:
    overview = agent.global_overview()
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Records", overview["total_records"])
    c2.metric("Confirmed", overview["confirmed_records"])
    c3.metric("Overall Confirmation Rate", f"{overview['overall_confirmation_rate']:.1%}")


def render_global_charts(agent: DatasetIRCTCAgent) -> None:
    st.subheader("Dataset Insights")
    status_df = agent.status_distribution()
    class_df = agent.class_confirmation_rate()
    quota_df = agent.quota_confirmation_rate()

    col1, col2 = st.columns(2)
    with col1:
        fig_status = px.pie(status_df, names="Status", values="Count", title="Current Status Distribution")
        st.plotly_chart(fig_status, use_container_width=True)
    with col2:
        fig_class = px.bar(
            class_df,
            x="Class of Travel",
            y="Confirmation Rate",
            title="Confirmation Rate by Class",
            text=class_df["Confirmation Rate"].map(lambda x: f"{x:.0%}"),
        )
        fig_class.update_yaxes(tickformat=".0%")
        st.plotly_chart(fig_class, use_container_width=True)

    fig_quota = px.bar(
        quota_df,
        x="Quota",
        y="Confirmation Rate",
        title="Confirmation Rate by Quota",
        text=quota_df["Confirmation Rate"].map(lambda x: f"{x:.0%}"),
    )
    fig_quota.update_yaxes(tickformat=".0%")
    st.plotly_chart(fig_quota, use_container_width=True)


def render_pnr_analysis(agent: DatasetIRCTCAgent, pnr: str) -> None:
    result = agent.run(pnr)
    st.success(result.summary)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Passengers", result.statistics.total_passengers)
    c2.metric("Confirmed", result.statistics.confirmed_count)
    c3.metric("RAC", result.statistics.rac_count)
    c4.metric("Waiting", result.statistics.waiting_count)

    st.caption(f"Expected confirmation rate for similar journeys: {result.trend.average_confirmation_rate:.1%}")

    similar = agent.similar_records(pnr, limit=20)
    st.subheader("Similar Journeys")
    st.dataframe(similar, use_container_width=True)

    st.subheader("Selected PNR Record")
    row_df = pd.DataFrame([result.raw_response])
    st.dataframe(row_df, use_container_width=True)


def main() -> None:
    agent = get_agent()

    st.title("IRCTC Dataset AI Agent")
    st.caption("Scaffolded to use Railway Ticket Confirmation.csv")

    with st.sidebar:
        st.header("PNR Lookup")
        sample_options = agent.pnr_options(200)
        selected = st.selectbox("Choose sample PNR", options=[""] + sample_options)
        manual = st.text_input("Or enter PNR", value="")
        run_btn = st.button("Analyze", type="primary", use_container_width=True)

    render_overview(agent)
    render_global_charts(agent)

    query_pnr = (manual or selected).strip()
    if run_btn and query_pnr:
        try:
            render_pnr_analysis(agent, query_pnr)
        except Exception as exc:
            st.error(str(exc))
    elif run_btn:
        st.warning("Please select or enter a PNR.")


if __name__ == "__main__":
    main()
