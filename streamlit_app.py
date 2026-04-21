import streamlit as st
import math
import re

# Page config to hide the top padding usually found in streamlit
st.set_page_config(page_title="Calculator", layout="centered", initial_sidebar_state="collapsed")

# Custom CSS for calculator layout matching
st.markdown("""
<style>
    .stButton>button {
        width: 100%;
        height: 80px;
        font-size: 24px;
        border-radius: 10px;
        background-color: transparent;
        border: 1px solid #333;
        transition: 0.2s;
    }
    .stButton>button:hover {
        background-color: rgba(255, 255, 255, 0.1);
        border: 1px solid #F57C00;
        color: #F57C00;
    }
    .display-formula {
        font-size: 24px;
        text-align: right;
        color: #aaaaaa;
        min-height: 35px;
        padding-right: 15px;
    }
    .display-result {
        font-size: 48px;
        text-align: right;
        color: #ffffff;
        min-height: 70px;
        padding-right: 15px;
        margin-bottom: 20px;
    }
    /* Hide Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# Initialize state variables
if "formula" not in st.session_state:
    st.session_state.formula = ""
if "result" not in st.session_state:
    st.session_state.result = "0"
if "should_reset" not in st.session_state:
    st.session_state.should_reset = False

def safe_evaluate(expr):
    """Evaluates the mathematical expression safely"""
    if not expr:
        return ""
    try:
        # Prevent dangerous builtins
        allowed_names = {"math": math}
        # Replace symbols for evaluation
        eval_expr = expr.replace("×", "*").replace("÷", "/").replace("^", "**")
        
        # Handle custom replacements like percentages and square root
        # A simple regex for percent (e.g., 50% -> 50/100)
        eval_expr = re.sub(r'([0-9.]+)%', r'(\1/100)', eval_expr)
        
        # Handle root: √9 -> math.sqrt(9)
        # This is basic, might need a more robust parser for nested roots
        while "√" in eval_expr:
            eval_expr = re.sub(r'√([0-9.]+)', r'math.sqrt(\1)', eval_expr)
        
        compiled_code = compile(eval_expr, "<string>", "eval")
        res = eval(compiled_code, {"__builtins__": {}}, allowed_names)
        
        # Formatting
        if isinstance(res, float) and res.is_integer():
            return str(int(res))
        
        # Format to 8 decimal places max to avoid floating point issues
        formatted_res = f"{res:.8f}".rstrip('0').rstrip('.')
        return formatted_res
    except Exception:
        return "Error"

def handle_click(val):
    if st.session_state.should_reset and val not in ["+", "-", "×", "÷", "%", "^"]:
        st.session_state.formula = ""
        st.session_state.should_reset = False
    elif st.session_state.should_reset:
        st.session_state.formula = st.session_state.result
        st.session_state.should_reset = False

    if val == "C":
        st.session_state.formula = st.session_state.formula[:-1]
    elif val == "AC":
        st.session_state.formula = ""
        st.session_state.result = "0"
    elif val == "=":
        res = safe_evaluate(st.session_state.formula)
        st.session_state.result = str(res)
        st.session_state.should_reset = True
    else:
        st.session_state.formula += val
        
    # Update real-time result if not empty and not ending in operator
    if st.session_state.formula and not st.session_state.formula[-1] in ["+", "-", "×", "÷", "^", ".", "√"]:
        realtime_res = safe_evaluate(st.session_state.formula)
        if realtime_res != "Error":
             st.session_state.result = str(realtime_res)

# Displays
st.markdown(f'<div class="display-formula">{st.session_state.formula if st.session_state.formula else " "}</div>', unsafe_allow_html=True)
st.markdown(f'<div class="display-result">{st.session_state.result}</div>', unsafe_allow_html=True)

# Define buttons layout matching Android `view_calculator.xml`
# Rows:
# 1: %, ^, √, ÷
# 2: 7, 8, 9, ×
# 3: 4, 5, 6, -
# 4: 1, 2, 3, +
# 5: 0, ., C/AC, =

buttons = [
    [("%", "%"), ("^", "^"), ("√", "√"), ("÷", "÷")],
    [("7", "7"), ("8", "8"), ("9", "9"), ("×", "×")],
    [("4", "4"), ("5", "5"), ("6", "6"), ("-", "-")],
    [("1", "1"), ("2", "2"), ("3", "3"), ("+", "+")],
    [("0", "0"), (".", "."), ("AC" if not st.session_state.formula else "C", "AC" if not st.session_state.formula else "C"), ("=", "=")]
]

for row in buttons:
    cols = st.columns(4)
    for i, (label, val) in enumerate(row):
        with cols[i]:
            if st.button(label, key=label+str(i), use_container_width=True):
                handle_click(val)
                st.rerun()

