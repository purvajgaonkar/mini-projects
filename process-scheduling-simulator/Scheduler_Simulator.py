# Defining Python Source Code Encodings
'''
    #! /usr/bin/env python
    This is a shebang; it tells the program loader that this script
    is executed with python, so you don't have to type python before running
    the .py file.
    In Unix-like operating systems, when a text file has a shebang, it is 
    interpreted as an executable file.
'''
########################## IMPORTS ###########################
import sys
import matplotlib

matplotlib.use("TkAgg")  # specify the backend, "TkAgg" for Matplotlib
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from random import seed, randint

from Scheduler_Functions import *

try:
    from tkinter import *
except ImportError:
    from Tkinter import *

try:
    import tkinter.ttk as ttk
    py3 = 1
except ImportError:
    import ttk
    py3 = 0

####################### End of IMPORTS ###########################

########################### GUI Initiating Functions ###########################
def create_window():
    global root, top
    root = Tk()  # create a tkinter window
    set_Tk_var()  # set GUI variables
    top = MainFrame(root)  # build the main GUI

    Initiate_GanttChart()
    # Set some default limits on the subplot
    subplot.set_ylim(0, 10)
    subplot.set_xlim(0, 100)
    subplot.set_yticks([5])
    subplot.set_yticklabels([1])

    top.TextBox_OP.configure(state='normal')
    top.TextBox_OP.delete('1.0', 'end')
    top.TextBox_OP.insert('1.0', "Welcome to our scheduler simulator :D, please choose an algorithm from above.")
    top.TextBox_OP.configure(state='disabled')

    root.mainloop()  # start the main event loop

def set_Tk_var():
    global selected_algorithm   # Radiobutton variable for selected scheduling algorithm
    global processes_count      # Number of processes input from user via spinbox
    global AvgTime              # Average Waiting Time (StringVar)
    global AvgTAT               # Average Turnaround Time (StringVar)

    selected_algorithm = StringVar()
    selected_algorithm.set("0")

    AvgTime = StringVar()
    AvgTime.set('0.0')
    
    AvgTAT = StringVar()
    AvgTAT.set('0.0')

    processes_count = StringVar()
    processes_count.set('1')

    global bool
    bool = IntVar()
    bool.set(0)

######################## End of GUI Initiating Functions #######################

#########################     Simulator Functions     ##########################
processes_list = list()

def Preparing_Simulation():
    print(selected_algorithm.get())
    global processes_list
    Processes_Count = int(processes_count.get())

    if selected_algorithm.get() == 'FCFS':
        Arrival_Times, Burst_Times = Ask_For_and_Get_Input('FCFS')
        avg_wait, avg_turn, processes_list = FCFS(Processes_Count, Arrival_Times, Burst_Times)
        print(processes_list)
    elif selected_algorithm.get() == 'Preemptive_Priority':
        Arrival_Times, Burst_Times, Priorities = Ask_For_and_Get_Input('Preemptive_Priority')
        avg_wait, avg_turn, processes_list = Preemptive_Priority(Processes_Count, Arrival_Times, Burst_Times, Priorities)
        print(processes_list)
    elif selected_algorithm.get() == 'P_NP':
        Arrival_Times, Burst_Times, Priorities = Ask_For_and_Get_Input('P_NP')
        avg_wait, avg_turn, processes_list = P_NP(Processes_Count, Arrival_Times, Burst_Times, Priorities)
        print(processes_list)
    elif selected_algorithm.get() == 'SJF_Non_Preemptive':
        Arrival_Times, Burst_Times = Ask_For_and_Get_Input('SJF_Non_Preemptive')
        avg_wait, avg_turn, processes_list = SJF_Non_Preemptive(Processes_Count, Arrival_Times, Burst_Times)
        print(processes_list)
    elif selected_algorithm.get() == 'SJF_Preemptive':
        Arrival_Times, Burst_Times = Ask_For_and_Get_Input('SJF_Preemptive')
        avg_wait, avg_turn, processes_list = SJF_Preemptive(Processes_Count, Arrival_Times, Burst_Times)
        print(processes_list)
    elif selected_algorithm.get() == 'RR':
        Arrival_Times, Burst_Times, Quantum = Ask_For_and_Get_Input('RR')
        avg_wait, avg_turn, processes_list = RoundRobin(Processes_Count, Arrival_Times, Burst_Times, Quantum)
        print(processes_list)

    # Set the GUI StringVars for average waiting and turnaround times
    AvgTime.set("{}".format(avg_wait))
    AvgTAT.set("{}".format(avg_turn))


def Ask_For_and_Get_Input(algorithm):
    Processes_Count = int(processes_count.get())
    if algorithm in ['FCFS', 'SJF_Non_Preemptive', 'SJF_Preemptive']:
        Arrival_Times = []
        Burst_Times = []
        for i in range(Processes_Count):
            top.TextBox_OP.configure(state='normal')
            top.TextBox_OP.delete('1.0', 'end')
            top.TextBox_OP.insert('1.0', 
                "Enter Arrival Time for process {} and press Enter:".format(i + 1))
            top.TextBox_OP.configure(state='disabled')
            top.TextBox_OP.wait_variable(bool)
            Arrival_Times.append(top.TextBox_IP.get('1.0', 'end').strip())
            top.TextBox_IP.configure(state='normal')
            top.TextBox_IP.delete('1.0', 'end')
        for i in range(Processes_Count):
            top.TextBox_OP.configure(state='normal')
            top.TextBox_OP.delete('1.0', 'end')
            top.TextBox_OP.insert('1.0', 
                "Enter Burst Time for process {} and press Enter:".format(i + 1))
            top.TextBox_OP.configure(state='disabled')
            top.TextBox_OP.wait_variable(bool)
            Burst_Times.append(top.TextBox_IP.get('1.0', 'end').strip())
            top.TextBox_IP.configure(state='normal')
            top.TextBox_IP.delete('1.0', 'end')
        top.TextBox_OP.configure(state='normal')
        top.TextBox_OP.delete('1.0', 'end')
        top.TextBox_OP.insert('1.0', "Click on Run Simulation")
        top.TextBox_OP.configure(state='disabled')
        for i in range(Processes_Count):
            Arrival_Times[i] = int(Arrival_Times[i])
            Burst_Times[i] = int(Burst_Times[i])
        return Arrival_Times, Burst_Times
    elif algorithm in ['Preemptive_Priority', 'P_NP']:
        Arrival_Times = []
        Burst_Times = []
        Priorities = []
        for i in range(Processes_Count):
            top.title("Scheduler Simulator")
            top.TextBox_OP.configure(state='normal')
            top.TextBox_OP.delete('1.0', 'end')
            top.TextBox_OP.insert('1.0', 
                "Enter Arrival Time for process {} and press Enter:".format(i + 1))
            top.TextBox_OP.configure(state='disabled')
            top.TextBox_OP.wait_variable(bool)
            Arrival_Times.append(top.TextBox_IP.get('1.0', 'end').strip())
            top.TextBox_IP.configure(state='normal')
            top.TextBox_IP.delete('1.0', 'end')
        for i in range(Processes_Count):
            top.TextBox_OP.configure(state='normal')
            top.TextBox_OP.delete('1.0', 'end')
            top.TextBox_OP.insert('1.0', 
                "Enter Burst Time for process {} and press Enter:".format(i + 1))
            top.TextBox_OP.configure(state='disabled')
            top.TextBox_OP.wait_variable(bool)
            Burst_Times.append(top.TextBox_IP.get('1.0', 'end').strip())
            top.TextBox_IP.configure(state='normal')
            top.TextBox_IP.delete('1.0', 'end')
        for i in range(Processes_Count):
            top.TextBox_OP.configure(state='normal')
            top.TextBox_OP.delete('1.0', 'end')
            top.TextBox_OP.insert('1.0', 
                "Enter Priority for process {} (0 is highest) and press Enter:".format(i + 1))
            top.TextBox_OP.configure(state='disabled')
            top.TextBox_OP.wait_variable(bool)
            Priorities.append(top.TextBox_IP.get('1.0', 'end').strip())
            top.TextBox_IP.configure(state='normal')
            top.TextBox_IP.delete('1.0', 'end')
        top.TextBox_OP.configure(state='normal')
        top.TextBox_OP.delete('1.0', 'end')
        top.TextBox_OP.insert('1.0', "Click on Run Simulation")
        top.TextBox_OP.configure(state='disabled')
        for i in range(Processes_Count):
            Arrival_Times[i] = int(Arrival_Times[i])
            Burst_Times[i] = int(Burst_Times[i])
            Priorities[i] = int(Priorities[i])
        return Arrival_Times, Burst_Times, Priorities
    elif algorithm == 'RR':
        Arrival_Times = []
        Burst_Times = []
        for i in range(Processes_Count):
            top.TextBox_OP.configure(state='normal')
            top.TextBox_OP.delete('1.0', 'end')
            top.TextBox_OP.insert('1.0', 
                "Enter Arrival Time for process {} and press Enter:".format(i + 1))
            top.TextBox_OP.configure(state='disabled')
            top.TextBox_OP.wait_variable(bool)
            Arrival_Times.append(top.TextBox_IP.get('1.0', 'end').strip())
            top.TextBox_IP.configure(state='normal')
            top.TextBox_IP.delete('1.0', 'end')
        for i in range(Processes_Count):
            top.TextBox_OP.configure(state='normal')
            top.TextBox_OP.delete('1.0', 'end')
            top.TextBox_OP.insert('1.0', 
                "Enter Burst Time for process {} and press Enter:".format(i + 1))
            top.TextBox_OP.configure(state='disabled')
            top.TextBox_OP.wait_variable(bool)
            Burst_Times.append(top.TextBox_IP.get('1.0', 'end').strip())
            top.TextBox_IP.configure(state='normal')
            top.TextBox_IP.delete('1.0', 'end')
        top.TextBox_OP.configure(state='normal')
        top.TextBox_OP.delete('1.0', 'end')
        top.TextBox_OP.insert('1.0', "Enter Quantum and press Enter:")
        top.TextBox_OP.configure(state='disabled')
        top.TextBox_OP.wait_variable(bool)
        Quantum = top.TextBox_IP.get('1.0', 'end').strip()
        Quantum = int(Quantum)
        top.TextBox_IP.configure(state='normal')
        top.TextBox_IP.delete('1.0', 'end')
        top.TextBox_OP.configure(state='normal')
        top.TextBox_OP.delete('1.0', 'end')
        top.TextBox_OP.insert('1.0', "Click on Run Simulation")
        top.TextBox_OP.configure(state='disabled')
        for i in range(Processes_Count):
            Arrival_Times[i] = int(Arrival_Times[i])
            Burst_Times[i] = int(Burst_Times[i])
        return Arrival_Times, Burst_Times, Quantum
    

def Initiate_GanttChart():
    global subplot, gantt_chart
    gantt_chart = plt.Figure()  # create an empty chart
    subplot = gantt_chart.add_subplot(111)
    canvas = FigureCanvasTkAgg(gantt_chart, root)
    canvas.get_tk_widget().place(relx=0.337, rely=0.054, relheight=0.795, relwidth=0.64)
    subplot.set_ylabel('Process ID')
    subplot.set_xlabel('Time')
    toolbarFrame = Frame(root)
    toolbarFrame.place(relx=0.337, rely=0.054, relheight=0.05, relwidth=0.64)
    toolbar = NavigationToolbar2Tk(canvas, toolbarFrame)
    toolbar.update()

def Draw_GanttChart(processes_list):
    # Build a list of execution segments for each process.
    Start_and_Duration = []  # list of lists of tuples (start, duration)
    Processes_Count = int(processes_count.get())
    max_end = 0  # will hold the maximum end time among all segments
    for i in range(Processes_Count):
        segments = []
        j = 1
        # Check for multiple segments per process.
        while f'Start time {j}' in processes_list[i] and f'End time {j}' in processes_list[i]:
            # Round off the start and end times just to be safe
            s = round(processes_list[i][f'Start time {j}'])
            e = round(processes_list[i][f'End time {j}'])
            segments.append((s, e - s))
            if e > max_end:
                max_end = e
            j += 1
        Start_and_Duration.append(segments)
    print(Start_and_Duration)

    # Start drawing the Gantt chart.
    Initiate_GanttChart()
    subplot.set_yticks(range(Processes_Count))
    subplot.set_yticklabels(range(1, Processes_Count + 1))
    
    # Forced x-axis to have 1-unit spacing
    subplot.set_xlim(0, max_end + 5)
    subplot.set_xticks(range(0, max_end + 6))

    colors = ['red', 'blue', 'green', 'purple', 'black', 'grey', 'cyan', 'magenta']
    for i in range(len(Start_and_Duration)):
        seed(randint(0, 100))
        color = colors[randint(0, 7)]
        subplot.broken_barh(Start_and_Duration[i], (i, 0.5), facecolors=color)



################### End of Simulator Functions ####################

##########################  Buttons Functions  ###########################
def Run_Simulation(b):
    top.TextBox_OP.configure(state='normal')
    top.TextBox_OP.delete('1.0', 'end')
    top.TextBox_OP.insert('1.0', "To start a new simulation, re-choose an algorithm again")
    top.TextBox_OP.configure(state='disabled')
    global processes_list
    Draw_GanttChart(processes_list)

def Return_button_pressed(b):
    bool.set(0)

def Radiobutton_FCFS(b):
    selected_algorithm.set("FCFS")
    Preparing_Simulation()

def Radiobutton_Preemptive_Priority(b):
    selected_algorithm.set("Preemptive_Priority")
    Preparing_Simulation()

def Radiobutton_P_NP(b):
    selected_algorithm.set("P_NP")
    Preparing_Simulation()

def Radiobutton_SJF_Non_Preemptive(b):
    selected_algorithm.set("SJF_Non_Preemptive")
    Preparing_Simulation()

def Radiobutton_SJF_Preemptive(b):
    selected_algorithm.set("SJF_Preemptive")
    Preparing_Simulation()

def Radiobutton_RR(b):
    selected_algorithm.set("RR")
    Preparing_Simulation()

def Exit(b):
    root.destroy()

#################### End of Buttons Functions #########################

########################### MainFrame Class ############################
class MainFrame:
    def __init__(self, top=None):
        _bgcolor = '#d9d9d9'
        _fgcolor = '#000000'
        _compcolor = '#d9d9d9'
        _ana1color = '#d9d9d9'
        _ana2color = '#ececec'
        font11 = "-family {Segoe UI} -size 12 -weight normal -slant roman -underline 0 -overstrike 0"
        self.style = ttk.Style()
        if sys.platform == "win32":
            self.style.theme_use('winnative')
        self.style.configure('.', background=_bgcolor)
        self.style.configure('.', foreground=_fgcolor)
        self.style.configure('.', font="TkDefaultFont")
        self.style.map('.', background=[('selected', _compcolor), ('active', _ana2color)])

        top.geometry("802x557+250+104")
        top.minsize(120, 1)
        top.maxsize(2970, 881)
        top.resizable(0, 0)
        # Updated title without the Urdu text.
        top.title("Scheduler Simulator")
        top.configure(background="#000655", highlightbackground="#d9d9d9", highlightcolor="black", cursor="top_left_arrow")

        # Number of Processes Label Frame
        self.Labelframe2 = LabelFrame(top, text='Number of Processes', relief='groove', background="#d9d9d9", foreground="black")
        self.Labelframe2.place(relx=0.013, rely=0.018, relheight=0.081, relwidth=0.264)

        # Scheduling Algorithm Label Frame
        self.Labelframe1 = LabelFrame(top, text='Scheduling Algorithm', relief='groove', background="#d9d9d9", foreground="black")
        self.Labelframe1.place(relx=0.013, rely=0.108, relheight=0.279, relwidth=0.264)

        # Processes Information Label Frame
        self.Labelframe3 = LabelFrame(top, text='Processes Information', relief='groove', background="#d9d9d9", foreground="black")
        self.Labelframe3.place(relx=0.012, rely=0.395, relheight=0.458, relwidth=0.262)

        # Gantt Chart Label Frame
        self.Labelframe4 = LabelFrame(top, text='Gantt Chart', relief='groove', background="#d9d9d9", foreground="black")
        self.Labelframe4.place(relx=0.324, rely=0.018, relheight=0.853, relwidth=0.661)

        # Average Waiting Time Label Frame
        self.Labelframe5 = LabelFrame(top, text='Average Waiting Time', relief='groove', background="#d9d9d9", foreground="black")
        self.Labelframe5.place(relx=0.324, rely=0.88, relheight=0.099, relwidth=0.187)

        # Average Waiting Time Label
        self.AvgTime_Label = Label(self.Labelframe5, background="#ffffff", foreground="#000000", textvariable=AvgTime)
        self.AvgTime_Label.place(relx=0.067, rely=0.364, height=31, width=130)

        # Average Turnaround Time Label Frame
        self.Labelframe6 = LabelFrame(top, text='Average Turnaround Time', relief='groove', background="#d9d9d9", foreground="black")
        self.Labelframe6.place(relx=0.524, rely=0.88, relheight=0.099, relwidth=0.187)

        # Average Turnaround Time Label
        self.AvgTAT_Label = Label(self.Labelframe6, background="#ffffff", foreground="#000000", textvariable=AvgTAT)
        self.AvgTAT_Label.place(relx=0.067, rely=0.364, height=31, width=130)

        # Run Simulation Button
        self.Run_Button = Button(top, text='Run Simulation', background="#d9d9d9", foreground="#000000")
        self.Run_Button.place(relx=0.087, rely=0.88, height=54, width=97)
        self.Run_Button.bind('<Button-1>', Run_Simulation)

        # Exit Button
        self.Exit_Button = Button(top, text='Exit', background="#d9d9d9", foreground="#000000")
        self.Exit_Button.place(relx=0.865, rely=0.88, height=54, width=97)
        self.Exit_Button.bind('<Button-1>', Exit)

        # Radiobuttons for Scheduling Algorithms
        self.Radiobutton1 = Radiobutton(self.Labelframe1, text='First Come, First Serve', variable=selected_algorithm, value="FCFS", background="#d9d9d9", foreground="#000000", justify='left')
        self.Radiobutton1.place(relx=0.043, rely=0.129, relheight=0.168, relwidth=0.7)
        self.Radiobutton1.bind('<ButtonRelease-1>', Radiobutton_FCFS)

        self.Radiobutton2 = Radiobutton(self.Labelframe1, text='Priority (Preemptive)', variable=selected_algorithm, value="Preemptive_Priority", background="#d9d9d9", foreground="#000000", justify='left')
        self.Radiobutton2.place(relx=0.048, rely=0.258, relheight=0.161, relwidth=0.657)
        self.Radiobutton2.bind('<ButtonRelease-1>', Radiobutton_Preemptive_Priority)

        self.Radiobutton3 = Radiobutton(self.Labelframe1, text='Priority (Non-Preemptive)', variable=selected_algorithm, value="P_NP", background="#d9d9d9", foreground="#000000", justify='left')
        self.Radiobutton3.place(relx=0.043, rely=0.387, relheight=0.161, relwidth=0.8)
        self.Radiobutton3.bind('<ButtonRelease-1>', Radiobutton_P_NP)

        self.Radiobutton4 = Radiobutton(self.Labelframe1, text='Shortest Job First', variable=selected_algorithm, value="SJF_Non_Preemptive", background="#d9d9d9", foreground="#000000", justify='left')
        self.Radiobutton4.place(relx=0.048, rely=0.516, relheight=0.161, relwidth=0.562)
        self.Radiobutton4.bind('<ButtonRelease-1>', Radiobutton_SJF_Non_Preemptive)

        self.Radiobutton5 = Radiobutton(self.Labelframe1, text='Shortest Remaining Time First', variable=selected_algorithm, value="SJF_Preemptive", background="#d9d9d9", foreground="#000000", justify='left')
        self.Radiobutton5.place(relx=0.043, rely=0.645, relheight=0.161, relwidth=0.895)
        self.Radiobutton5.bind('<ButtonRelease-1>', Radiobutton_SJF_Preemptive)

        self.Radiobutton6 = Radiobutton(self.Labelframe1, text='Round-Robin', variable=selected_algorithm, value="RR", background="#d9d9d9", foreground="#000000", justify='left')
        self.Radiobutton6.place(relx=0.048, rely=0.774, relheight=0.161, relwidth=0.471)
        self.Radiobutton6.bind('<ButtonRelease-1>', Radiobutton_RR)

        # Processes count Spinbox
        self.Spinbox = Spinbox(self.Labelframe2, from_=1.0, to=100.0, textvariable=processes_count, background="white", foreground="black")
        self.Spinbox.place(relx=0.143, rely=0.444, relheight=0.422, relwidth=0.69)

        # Processes Information Text Boxes
        self.TextBox_OP = Text(self.Labelframe3, background="white", foreground="black", font="-family {Segoe UI} -size 10", state='disabled', wrap="word")
        self.TextBox_OP.place(relx=0.029, rely=0.01, relheight=0.25, relwidth=0.952)

        self.TextBox_IP = Text(self.Labelframe3, background="white", foreground="black", font="-family {Segoe UI} -size 11", wrap="word")
        self.TextBox_IP.place(relx=0.029, rely=0.275, relheight=0.682, relwidth=0.952)
        self.TextBox_IP.bind("<Return>", Return_button_pressed)

        # Separator
        self.Separator = ttk.Separator(top, orient="vertical")
        self.Separator.place(relx=0.299, rely=0.018, relheight=0.969)

#################### EOF MainFrame Class ############################

if __name__ == '__main__':
    create_window()
