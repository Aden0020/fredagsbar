import os
from urllib.parse import quote

import httpx
import streamlit as st

API_URL = os.environ.get("API_URL", "http://127.0.0.1:5001")


def call_api(method, path, **kwargs):
    """Sends a request. Returns the response, or None after showing an error."""
    try:
        response = httpx.request(method, API_URL + path, timeout=2, **kwargs)
        response.raise_for_status()
        return response
    except httpx.ConnectError:
        st.error("Kan ikke få forbindelse til API'et. Kører det?")
    except httpx.TimeoutException:
        st.error("API'et svarer for langsomt. Prøv igen.")
    except httpx.HTTPStatusError as e:
        try:
            message = e.response.json()["error"]
        except (ValueError, KeyError):
            message = "Ukendt fejl"
        st.error(f"Fejl {e.response.status_code}: {message}")
    except httpx.RequestError:
        st.error("Noget gik galt i kommunikationen med API'et.")
    return None


def done(message):
    # Save the message and rerun, so the overview is fetched again
    st.session_state["message"] = message
    st.rerun()


st.title("Fredagsbarens events")

st.sidebar.text_input("Mit navn", key="name")
name = st.session_state["name"].strip()

if "message" in st.session_state:
    st.success(st.session_state.pop("message"))

response = call_api("GET", "/events")
if response is None:
    st.stop()
events = response.json()

st.header("Oversigt")
rows = []
for event in events:
    signed_up = len(event["participants"])
    rows.append({
        "Titel": event["title"],
        "Dato": event["date"],
        "Tilmeldte": signed_up,
        "Ledige pladser": event["capacity"] - signed_up,
    })
st.dataframe(rows, hide_index=True)

st.header("Tilmeld og afmeld")
if events:
    events_by_id = {event["id"]: event for event in events}
    event_id = st.selectbox(
        "Vælg event",
        list(events_by_id),
        format_func=lambda i: f"{events_by_id[i]['title']} ({events_by_id[i]['date']})",
    )
    event = events_by_id[event_id]
    st.write("Deltagere:", ", ".join(event["participants"]) or "Ingen endnu")

    is_full = len(event["participants"]) >= event["capacity"]
    if is_full:
        st.info("Eventet er fuldt.")
    if not name:
        st.info("Skriv dit navn i sidebaren for at tilmelde eller afmelde dig.")

    left, right = st.columns(2)
    if left.button("Tilmeld", disabled=is_full or not name):
        if call_api("POST", f"/events/{event_id}/signups", json={"name": name}):
            done(f"{name} er tilmeldt {event['title']}")
    if right.button("Afmeld", disabled=not name):
        if call_api("DELETE", f"/events/{event_id}/signups/{quote(name, safe='')}"):
            done(f"{name} er afmeldt {event['title']}")
else:
    st.write("Der er ingen events endnu.")

st.header("Opret event")
with st.form("create_event"):
    title = st.text_input("Titel")
    event_date = st.date_input("Dato")
    capacity = st.number_input("Antal pladser", min_value=1, value=10, step=1)
    if st.form_submit_button("Opret event"):
        new_event = {"title": title, "date": event_date.isoformat(), "capacity": int(capacity)}
        if call_api("POST", "/events", json=new_event):
            done(f"Eventet '{title}' er oprettet")
