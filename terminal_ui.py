#Terminal UI utilities - colored output and formatting
import subprocess
import sys
import os

def fiximports():
    try:
        import colorama
        import termcolor
    except ImportError:
        installimports()

def install_and_import(package):
    try:
        __import__(package)
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
    finally:
        globals()[package] = __import__(package)

def installimports():
    try:
        install_and_import("colorama")
        install_and_import("termcolor")
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", install_and_import("colorama")])
        subprocess.check_call([sys.executable, "-m", "pip", "install", install_and_import("termcolor")])

def bigline_seperator(color):
    fiximports()
    import colorama
    import termcolor
    bigline="------------------------------"
    print(termcolor.colored(bigline, color, attrs=['bold']))
    print(colorama.Style.RESET_ALL, end="")

def coollist(color, datitle="", entrys=[]):
    fiximports()
    import colorama
    import termcolor
    WIDTH = 30
    inner_width = WIDTH - 2
    #top line
    if datitle:
        title_str = f" {datitle} "
        top_inner = title_str.center(inner_width, "─")
    else:
        top_inner = "─" * inner_width
    print(termcolor.colored("┌" + top_inner + "┐", color, attrs=['bold']))

    #main text/entrys
    for text in entrys:
        max_text_len = WIDTH - 4
        display_text = text[:max_text_len]        
        print(termcolor.colored("│ ", color, attrs=['bold']), end="")
        print(display_text.ljust(max_text_len), end="")
        print(termcolor.colored(" │", color, attrs=['bold']))

    #bottom line
    bottom_line = "└" + ("─" * inner_width) + "┘"
    print(termcolor.colored(bottom_line, color, attrs=['bold']))
    print(colorama.Style.RESET_ALL, end="")

def bigline_seperator_words(color, text=""):
    fiximports()
    import colorama
    import termcolor
    WIDTH = 30
    if text:
        text = f" {text} "
        remaining = WIDTH - len(text)
        if remaining < 0:
            line = text[:WIDTH]
        else:
            left = remaining // 2
            right = remaining - left
            line = "-" * left + text + "-" * right
    else:
        line = "-" * WIDTH
    print(termcolor.colored(line, color, attrs=['bold']))
    print(colorama.Style.RESET_ALL, end="")

def error(problem, text2, color, blink):
    fiximports()
    import colorama
    import termcolor
    text1 = ''
    if (blink == True):
        text1 = termcolor.colored('[' + problem + ']', color, attrs=['blink', 'bold']) 
    else:
        text1 = termcolor.colored('[' + problem + ']', color, attrs=['bold']) 
    print(text1, end="") 
    print(colorama.Style.RESET_ALL, end=" ") 
    print(text2)

def error_2(problem, text2, color, blink):
    fiximports()
    import colorama
    import termcolor
    text1 = ''
    if (blink == True):
        text1 = termcolor.colored('[' + problem + ']', color, attrs=['blink', 'bold']) 
    else:
        text1 = termcolor.colored('[' + problem + ']', color, attrs=['bold']) 
    print(text1, end="") 
    print(colorama.Style.RESET_ALL, end=" ") 
    print(text2, end=" ")
    print(text1, end="\n")

def error_3(problem, text2, color, blink):
    fiximports()
    import colorama
    import termcolor
    text1 = ''
    if (blink == True):
        text1 = termcolor.colored('[' + problem + ']', color, attrs=['blink', 'bold']) 
    else:
        text1 = termcolor.colored('[' + problem + ']', color, attrs=['bold']) 
    print(text1, end="") 
    print(colorama.Style.RESET_ALL, end=" ") 
    print(text2, end=" ")
    print(text1, end="")

cmd = lambda x: os.system('cls' if os.name == 'nt' else 'clear') if x == 'clear' else os.system(x) #very clean clear for all cmd/bash types