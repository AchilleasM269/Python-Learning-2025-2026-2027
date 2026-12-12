import streamlit as st
import random

st.title("🍔What will I eat today?")
st.write("You can't choose what to eat? Let the app choose for you!")

text = st.text_input("Enter your choices(One in each line!)")

options = []

for line in text.split("\n"):
    if line.strip() != "":
        options.append(line.strip())

if st.button("Choose for me🎲"):
    choice = random.choice(options)
    st.success(f"Today you will eat {choice}!")