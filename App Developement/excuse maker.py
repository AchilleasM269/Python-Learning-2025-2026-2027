import streamlit as st
import random

st.title("📖Excuses about your Homework!")
st.write("Didn't do your homework? Type the button and watch an excuse being created!")

excuses = ["My brother sold my homework on eBay", "A seagull stole my notebook right out of my hands", "I accidentally submitted it to the wrong teacher in a parallel universe", "My dog ate it and then threw up a worse version", "I did it but it was written in invisible ink", "My homework got abducted by aliens who wanted to study human education", "I left it in my pocket and it went through the washing machine and came out as confetti", "My cat filed it under 'taxes' and now it's gone forever", "I wrote it on a banana and then got hungry", "My little sister used it as a ransom note", "I completed it in a dream but forgot to bring it back with me", "My homework joined a circus and left no forwarding address", "I was framed by my own pencil which refused to write", "The wifi ate it", "My grandma used it to wrap a fish", "I did it perfectly but a ghost erased it out of jealousy", "I was about to start but a pigeon landed on my window and we had a very deep conversation", "My printer declared independence and stopped taking orders", "I put it in a safe place so safe that even I can't find it", "My homework went on vacation to the Bahamas without telling me", "I was too busy being the main character in a documentary about my own life"]

if st.button("Generate🖥️"):
    choice = random.choice(excuses)
    st.success(choice)