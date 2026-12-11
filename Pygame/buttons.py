import streamlit as st
import random

st.title("Random!")
st.divider()
st.write("Random number:", random.randint(1, 100))

if st.button("🎉 Celebrate!"):
        st.balloons()

if st.button("❄️ Snow!"):
        st.snow()