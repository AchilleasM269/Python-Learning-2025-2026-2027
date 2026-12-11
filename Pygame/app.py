import streamlit as st

st.title("The Name Program")
st.divider()

name = st.text_input("What's your name?")

if name:
    st.write(f"Hello {name}!")
else:
    st.write("Please enter your name")