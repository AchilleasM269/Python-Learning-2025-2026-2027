import streamlit as st

st.sidebar.title("Your information")
name = st.sidebar.text_input("What's your name?")
age = st.sidebar.slider("How old are you?", 10, 50, 20)
hobby = st.sidebar.selectbox("What is your favorite hobby?",
["Volleyball", "Football", "Basketball", "Tennis", "Swimming", "Chess"])
emoji = st.sidebar.radio("Choose an emoji",
["😎","🚀","🎮","⚽","🎧" ],
horizontal=True
)
caption = st.sidebar.text_input("Your feeling")



st.title("🪪Your Card")
st.write("Enter your information on the left and watch your card being made")
st.caption(caption)
st.title(f"{emoji}{name}")
col1, col2 = st.columns(2)
col1.metric("Age", age)
col2.metric("Hobby", hobby)
if age < 18:
    st.info(f"In {18-age} years you will become an adult!")
    if st.button("🎉Celebrate!"):
        st.balloons()