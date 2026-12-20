"""
Find out what are the options to display our systems
Find out the most efficient and optimal.
Focus on Performance-Efficiency-Accuracy
Tkinter or streamlit look the best so far Lets start with streamlit if we can
"""
import streamlit as st
st.title("Display Here")
st.write("")
name = st.text_input("Austin Kuykendall","Dev")
points = st.slider("Number of points: ", min_value=10, max_value=20, value=15)
                      
button = st.button("Display Options")
window = st.empty()