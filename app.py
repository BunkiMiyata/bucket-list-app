import streamlit as st
import pandas as pd
from datetime import datetime, date, timedelta
from repositories import SQLiteRepository

# --- Configuration & Setup ---
st.set_page_config(page_title="Bucket List", page_icon="📝", layout="wide")

# Initialize Repository
if 'repo' not in st.session_state:
    st.session_state.repo = SQLiteRepository()

# Constants
USER_ID = "local-user" # Fixed for v0

# --- Helper Functions ---
def days_until_due(due_date_str):
    due = datetime.fromisoformat(due_date_str).date()
    today = date.today()
    delta = (due - today).days
    return delta

def get_status_color(delta, status):
    if status == 'done':
        return "green"
    if delta < 0:
        return "red"
    if delta <= 7:
        return "orange"
    return "blue"

# --- Sidebar ---
with st.sidebar:
    st.header("Filters & Sort")
    
    filter_status = st.radio("Show", ["All", "Todo", "Done"])
    sort_by = st.radio("Sort By", ["Due Date (Asc)", "Created Date (Desc)"])
    
    search_query = st.text_input("Search", placeholder="Title or Note...")
    
    st.divider()
    st.caption(f"Mode: Local (SQLite)")

# --- Main Area ---
st.title("🪣 Bucket List")

# Add New Item Form
with st.expander("➕ Add New Item", expanded=False):
    with st.form("add_item_form", clear_on_submit=True):
        col1, col2 = st.columns([2, 1])
        new_title = col1.text_input("Title", placeholder="Travel to Mars")
        new_due_date = col2.date_input("Due Date", min_value=date.today())
        new_note = st.text_area("Note", placeholder="Details/Plans...")
        
        submitted = st.form_submit_button("Add to List")
        if submitted:
            if not new_title:
                st.error("Title is required!")
            else:
                st.session_state.repo.add_item(
                    user_id=USER_ID,
                    title=new_title,
                    due_date=new_due_date.isoformat(),
                    note=new_note
                )
                st.success("Item added!")
                st.rerun()

# --- List Items ---
items = st.session_state.repo.get_items(USER_ID)

# Filtering
if filter_status == "Todo":
    items = [i for i in items if i['status'] == 'todo']
elif filter_status == "Done":
    items = [i for i in items if i['status'] == 'done']

if search_query:
    q = search_query.lower()
    items = [i for i in items if q in i['title'].lower() or (i['note'] and q in i['note'].lower())]

# Sorting
if sort_by == "Due Date (Asc)":
    items.sort(key=lambda x: x['due_date'])
else:
    items.sort(key=lambda x: x['created_at'], reverse=True)

# Display Cards
for item in items:
    with st.container(border=True):
        c1, c2, c3 = st.columns([0.1, 0.7, 0.2])
        
        # Checkbox for status
        is_done = item['status'] == 'done'
        if c1.checkbox("", value=is_done, key=f"check_{item['id']}"):
            if not is_done:
                st.session_state.repo.update_item(item['id'], status='done')
                st.rerun()
        else:
             if is_done:
                st.session_state.repo.update_item(item['id'], status='todo')
                st.rerun()

        # Title and Details
        days_left = days_until_due(item['due_date'])
        color_code = get_status_color(days_left, item['status'])
        
        if color_code == "red":
            status_text = f":red[**OVERDUE ({abs(days_left)} days from {item['due_date']})**]"
        elif color_code == "orange":
            status_text = f":orange[**Due in {days_left} days ({item['due_date']})**]"
        elif color_code == "green":
             status_text = f":green[**Done**]"
        else:
            status_text = f"Due: {item['due_date']} ({days_left} days left)"

        c2.markdown(f"### {item['title']}")
        c2.caption(status_text)
        if item['note']:
            c2.text(item['note'])
            
        # Actions (Edit/Delete)
        with c3:
            if st.button("🗑️", key=f"del_{item['id']}", help="Delete"):
                st.session_state[f"confirm_del_{item['id']}"] = True
                
            if st.session_state.get(f"confirm_del_{item['id']}"):
                 st.warning("Sure?")
                 if st.button("Yes", key=f"yes_del_{item['id']}"):
                     st.session_state.repo.delete_item(item['id'])
                     del st.session_state[f"confirm_del_{item['id']}"]
                     st.rerun()

        # Edit Expander
        with st.expander("Edit Details"):
            with st.form(f"edit_{item['id']}"):
                e_title = st.text_input("Title", value=item['title'])
                e_date = st.date_input("Due Date", value=datetime.fromisoformat(item['due_date']).date())
                e_note = st.text_area("Note", value=item['note'] or "")
                
                if st.form_submit_button("Update"):
                    st.session_state.repo.update_item(
                        item['id'],
                        title=e_title,
                        due_date=e_date.isoformat(),
                        note=e_note
                    )
                    st.rerun()
