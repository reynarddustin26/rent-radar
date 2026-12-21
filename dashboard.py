import os
from urllib.parse import quote_plus

import gspread
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

STATUSES = ["New", "Draft ready", "Shortlisted", "Enquired", "Inspection booked", "Rejected"]

st.set_page_config(page_title="Rent Radar", page_icon="🏠", layout="wide")


@st.cache_resource
def worksheet():
    """Opens the sheet: Streamlit secrets when deployed, your local files otherwise."""
    load_dotenv()
    try:
        gc = gspread.service_account_from_dict(dict(st.secrets["gcp_service_account"]))
        sheet_id = st.secrets["SHEET_ID"]
    except Exception:
        gc = gspread.service_account(filename="credentials/service_account.json")
        sheet_id = os.environ["SHEET_ID"]
    return gc.open_by_key(sheet_id).sheet1


@st.cache_data(ttl=300)  # re-reads the sheet at most every 5 minutes
def load_listings() -> pd.DataFrame:
    df = pd.DataFrame(worksheet().get_all_records())
    df["row"] = df.index + 2  # the sheet row number, used to save status changes
    df["score"] = pd.to_numeric(df["score"], errors="coerce")
    df["weekly_rent"] = pd.to_numeric(df["weekly_rent"], errors="coerce")
    return df


def badge(score) -> str:
    if pd.isna(score):
        return "⚪ not scored"
    colour = "🟢" if score >= 70 else "🟡" if score >= 50 else "🔴"
    return f"{colour} {int(score)}/100"


df = load_listings()
st.title("🏠 Rent Radar")

with st.sidebar:
    st.header("Filters")
    text = st.text_input("Search address")
    all_suburbs = sorted(df["suburb"].unique())
    suburbs = st.multiselect("Suburbs", all_suburbs, default=all_suburbs)
    max_rent = st.slider("Max rent ($ per week)", 300, 1500, 850, step=25)
    min_score = st.slider("Min score", 0, 100, 0, step=5)
    statuses = st.multiselect("Status", STATUSES, default=STATUSES[:-1])  # hides Rejected
    sort = st.radio("Sort by", ["Best score", "Cheapest"])
    if st.button("Refresh from sheet"):
        st.cache_data.clear()
        st.rerun()

view = df[
    df["suburb"].isin(suburbs)
    & (df["weekly_rent"].isna() | (df["weekly_rent"] <= max_rent))
    & (df["score"].fillna(0) >= min_score)
    & df["status"].isin(statuses)
]
if text:
    in_address = view["address"].astype(str).str.contains(text, case=False, regex=False)
    in_clean = view["clean_address"].astype(str).str.contains(text, case=False, regex=False)
    view = view[in_address | in_clean]
if sort == "Best score":
    view = view.sort_values("score", ascending=False, na_position="last")
else:
    view = view.sort_values("weekly_rent", na_position="last")

c1, c2, c3 = st.columns(3)
c1.metric("Listings shown", len(view))
c2.metric("Drafts ready", int((view["status"] == "Draft ready").sum()))
c3.metric("Cheapest", f"${int(view['weekly_rent'].min())}" if view["weekly_rent"].notna().any() else "-")

cols = st.columns(2)
for i, (_, l) in enumerate(view.iterrows()):
    with cols[i % 2].container(border=True):
        st.subheader(l["clean_address"] or l["address"])
        st.markdown(f"**{l['price']}** · {l['beds']} bed · {l['baths']} bath · "
                    f"{l['parking']} car · {badge(l['score'])}")
        if l["summary"]:
            st.caption(l["summary"])

        address = l["clean_address"] or l["address"]
        find, maps, right = st.columns(3)
        find.link_button("Find on Domain", "https://www.google.com/search?q="
                         + quote_plus(f"{address} site:domain.com.au"), use_container_width=True)
        maps.link_button("Map", "https://www.google.com/maps/search/?api=1&query="
                         + quote_plus(address), use_container_width=True)
        current = l["status"] if l["status"] in STATUSES else "New"
        new_status = right.selectbox("Status", STATUSES, index=STATUSES.index(current),
                                     key=f"status-{l['row']}", label_visibility="collapsed")
        if new_status != current:
            worksheet().update_acell(f"K{l['row']}", new_status)
            st.cache_data.clear()
            st.rerun()

        if l["enquiry_draft"]:
            with st.expander("✉️ Enquiry draft"):
                st.code(l["enquiry_draft"], language=None, wrap_lines=True)
                st.caption("Copy it (icon at the top right), replace [NAME] and [PHONE], "
                           "then paste it into the listing's enquiry form.")

if view.empty:
    st.info("No listings match these filters.")