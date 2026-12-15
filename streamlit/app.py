#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Holiday Greeting QR Code Generator
A Streamlit app for creating and reading holiday greeting QR codes
"""

import sys
import os

# Ensure the app's directory is in the Python path for local module imports
# This is required for Streamlit Cloud where the working directory may differ
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st

# Import configuration
from config import THEME_ICONS, PAGE_CONFIG, CSS_STYLES

# Import tab modules
from tabs import create_tab, scan_tab, examples_tab, batch_tab, about_tab, view_page, demo_tab, funnel_tab

# Import internationalization
from i18n import init_language, get_text as _, get_language_selector

# Which tab to open
from utils.navigation import initial_tab, visible_tabs

# Import and start keepalive daemon for dependent services
from keepalive_daemon import start_keepalive_daemon
start_keepalive_daemon()

# Set page configuration
st.set_page_config(**PAGE_CONFIG)

# Initialize language support
init_language()

# Apply custom CSS
st.markdown(CSS_STYLES, unsafe_allow_html=True)

# Check if this is a view request (from QR code scan) - handle before main app
try:
    query_params = st.query_params
    tab_param = query_params.get('tab', 'create')
    # Read _tab param set by JavaScript tab click tracking
    tracked_tab = query_params.get('_tab')
except:
    # Fallback for older Streamlit versions
    query_params = st.experimental_get_query_params()
    tab_param = query_params.get('tab', ['create'])[0]
    tracked_tab = query_params.get('_tab', [None])[0]

# Show mobile-friendly greeting view if tab=view
if tab_param == "view":
    view_page.render()
    st.stop()


def _remember_tab() -> None:
    """on_change for the main tabs: remember the active tab key and put it in the URL."""
    active_label = st.session_state.get("main_tabs")
    label_to_key = st.session_state.get("main_tabs_label_to_key", {})
    active_key = label_to_key.get(active_label)
    if active_key is None:
        return
    st.session_state.main_tab_key = active_key
    st.query_params["tab"] = active_key
    if "_tab" in st.query_params:
        del st.query_params["_tab"]


def main():
    """Main application"""

    # Sidebar
    with st.sidebar:
        # Language selector at the top
        get_language_selector()

        st.markdown("---")

        st.title(_("app.sidebar.title"))
        st.write(_("app.sidebar.tagline"))
        st.markdown(_("app.sidebar.greener"))

        st.markdown("---")

        st.write(_("app.sidebar.support.title"))
        st.write(_("app.sidebar.support.text"))
        st.link_button(_("common.buttons.buy_coffee"), "https://www.paypal.com/ncp/payment/NUQG396UTFRMG")

        st.markdown("---")

        # Batch tab toggle
        # Auto-enable if URL has tab=batch parameter or _tab=batch
        default_show_batch = tab_param == "batch" or tracked_tab == "batch"
        show_batch = st.checkbox(
            _("app.sidebar.batch_checkbox"),
            value=default_show_batch,
            help=_("app.sidebar.batch_help")
        )

    # Tab labels by stable key; the Marketing Funnel tab always shows
    label_by_key = {
        "demo": _("app.tabs.demo"),
        "create": _("app.tabs.create"),
        "scan": _("app.tabs.scan"),
        "examples": _("app.tabs.examples"),
        "funnel": "📈 Marketing Funnel",
        "batch": _("app.tabs.batch"),
        "about": _("app.tabs.about"),
    }

    visible = visible_tabs(show_batch)
    labels = [label_by_key[key] for key in visible]
    remembered = st.session_state.get("main_tab_key")
    default_key = initial_tab(st.query_params, visible, remembered=remembered)
    st.session_state["main_tabs_label_to_key"] = {label_by_key[key]: key for key in visible}
    tabs = st.tabs(
        labels,
        default=label_by_key[default_key],
        key="main_tabs",
        on_change=_remember_tab,
    )

    # Render by key, so a hidden Batch tab never shifts the others
    renderers = {
        "demo": demo_tab.render,
        "create": create_tab.render,
        "scan": scan_tab.render,
        "examples": examples_tab.render,
        "funnel": funnel_tab.render,
        "batch": batch_tab.render,
        "about": about_tab.render,
    }
    for tab, key in zip(tabs, visible):
        with tab:
            renderers[key]()


if __name__ == "__main__":
    main()
