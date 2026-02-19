from math import floor

def FCFS(processes_count, arrival_time, burst_time):
    one_process_dictionary = {
        'Process ID': 0,
        'Arrival time': 0,
        'Waiting time': 0,
        'Turnaround time': 0,
        'Completion time': 0,
        'Start time': 0,
    }
    special_dictionary = {
        'Process ID': 0,
        'Start time 1': -1,
        'End time 1': 0
    }
    # Create independent copies for each process
    all_processes_list = [one_process_dictionary.copy() for _ in range(processes_count)]
    special_list = [special_dictionary.copy() for _ in range(processes_count)]

    for i in range(processes_count):
        all_processes_list[i]['Process ID'] = i + 1
        all_processes_list[i]['Arrival time'] = arrival_time[i]
        all_processes_list[i]['Burst time'] = burst_time[i]

    all_processes_list.sort(key=lambda x: x['Arrival time'])

    # First process
    all_processes_list[0]['Start time'] = all_processes_list[0]['Arrival time']
    all_processes_list[0]['Completion time'] = all_processes_list[0]['Arrival time'] + all_processes_list[0]['Burst time']
    all_processes_list[0]['Waiting time'] = 0
    all_processes_list[0]['Turnaround time'] = all_processes_list[0]['Burst time']

    waiting_time = [0] * processes_count
    turnaround_time = [0] * processes_count
    total_waiting_time = 0
    total_turnaround_time = 0

    waiting_time[0] = 0

    for i in range(1, processes_count):
        if all_processes_list[i-1]['Completion time'] >= all_processes_list[i]['Arrival time']:
            all_processes_list[i]['Start time'] = all_processes_list[i-1]['Completion time']
        else:
            all_processes_list[i]['Start time'] = all_processes_list[i]['Arrival time']
        waiting_time[i] = all_processes_list[i]['Start time'] - all_processes_list[i]['Arrival time']
        all_processes_list[i]['Completion time'] = all_processes_list[i]['Start time'] + all_processes_list[i]['Burst time']
        all_processes_list[i]['Turnaround time'] = all_processes_list[i]['Burst time'] + waiting_time[i]
        all_processes_list[i]['Waiting time'] = waiting_time[i]

    for i in range(processes_count):
        turnaround_time[i] = burst_time[i] + waiting_time[i]
        total_waiting_time += waiting_time[i]
        total_turnaround_time += turnaround_time[i]

    for i in range(processes_count):
        special_list[i]['Process ID'] = all_processes_list[i]['Process ID']
        special_list[i]['Start time 1'] = all_processes_list[i]['Arrival time'] + waiting_time[i]
        special_list[i]['End time 1'] = all_processes_list[i]['Completion time']
    special_list.sort(key=lambda x: x['Process ID'])

    avg_waiting_time = total_waiting_time / processes_count
    avg_turnaround_time = total_turnaround_time / processes_count
    return avg_waiting_time, avg_turnaround_time, special_list

def Preemptive_Priority(processes_count, arrival_times, burst_times, priority_numbers):
    one_process_dictionary = {
        'Process ID': 0,
        'Arrival time': 0,
        'Burst time': 0,
        'Waiting time': 0,
        'Turnaround time': 0,
        'Completion time': 0,
        'Priority number': 0
    }
    special_dictionary = {
        'Start time 1': -1,
        'End time 1': 0
    }
    all_process_list = [one_process_dictionary.copy() for _ in range(processes_count)]
    special_list = [special_dictionary.copy() for _ in range(processes_count)]
    remaining_time_list = []

    for i in range(processes_count):
        all_process_list[i]['Process ID'] = i + 1
        all_process_list[i]['Arrival time'] = arrival_times[i]
        all_process_list[i]['Burst time'] = burst_times[i]
        remaining_time_list.append(burst_times[i])
        all_process_list[i]['Priority number'] = priority_numbers[i]

    # Choose first process by minimum arrival and then minimum priority
    running_process_index = 0
    for i in range(processes_count):
        if all_process_list[running_process_index]['Arrival time'] > all_process_list[i]['Arrival time']:
            running_process_index = i
        elif all_process_list[running_process_index]['Arrival time'] == all_process_list[i]['Arrival time']:
            if all_process_list[running_process_index]['Priority number'] > all_process_list[i]['Priority number']:
                running_process_index = i

    min_arrival_time = all_process_list[running_process_index]['Arrival time']
    special_list[running_process_index]['Start time 1'] = min_arrival_time
    t = min_arrival_time

    while True:
        remaining_time_list[running_process_index] -= 1
        previous_running_index = running_process_index
        escape = True
        skip = True
        t += 1
        for h in range(processes_count):
            if all_process_list[h]['Arrival time'] <= t and remaining_time_list[h] > 0:
                skip = False
                break

        if remaining_time_list[running_process_index] <= 0:
            for k in range(processes_count):
                if remaining_time_list[k] > 0:
                    escape = False
                    if all_process_list[k]['Arrival time'] <= t:
                        running_process_index = k
                        break
            if escape:
                break

        if skip:
            continue

        for j in range(processes_count):
            if (all_process_list[j]['Arrival time'] <= t and
                all_process_list[j]['Priority number'] < all_process_list[running_process_index]['Priority number'] and
                remaining_time_list[j] > 0):
                running_process_index = j

        if previous_running_index != running_process_index:
            if special_list[running_process_index]['Start time 1'] == -1:
                special_list[running_process_index]['Start time 1'] = t
            else:
                special_list[running_process_index]['Start time ' + str(int((len(special_list[running_process_index]) / 2) + 1))] = t

        if previous_running_index != running_process_index:
            all_process_list[previous_running_index]['Completion time'] = t + remaining_time_list[previous_running_index]
            if remaining_time_list[previous_running_index] > 0:
                if special_list[previous_running_index]['End time 1'] == 0:
                    special_list[previous_running_index]['End time 1'] = t
                else:
                    special_list[previous_running_index]['End time ' + str((floor(len(special_list[previous_running_index]) / 2) + 1))] = t
            else:
                if special_list[previous_running_index]['End time 1'] == 0:
                    special_list[previous_running_index]['End time 1'] = t + remaining_time_list[previous_running_index]
                else:
                    special_list[previous_running_index]['End time ' + str((floor(len(special_list[previous_running_index]) / 2) + 1))] = t + remaining_time_list[previous_running_index]

    all_process_list[running_process_index]['Completion time'] = t
    if special_list[running_process_index]['End time 1'] == 0:
        special_list[running_process_index]['End time 1'] = t
    else:
        special_list[running_process_index]['End time ' + str((floor(len(special_list[running_process_index]) / 2) + 1))] = t

    total_waiting_time = 0
    total_turnaround_time = 0
    for proc in all_process_list:
        proc['Turnaround time'] = proc['Completion time'] - proc['Arrival time']
        proc['Waiting time'] = proc['Turnaround time'] - proc['Burst time']
        total_waiting_time += proc['Waiting time']
        total_turnaround_time += proc['Turnaround time']

    for i in range(processes_count):
        special_list[i]['Process ID'] = all_process_list[i]['Process ID']

    avg_waiting_time = total_waiting_time / processes_count
    avg_turnaround_time = total_turnaround_time / processes_count
    return avg_waiting_time, avg_turnaround_time, special_list

def P_NP(processes_count, arrival_times, burst_times, priority_numbers):
    one_process_dictionary = {
        'Process ID': 0,
        'Arrival time': 0,
        'Waiting time': 0,
        'Turnaround time': 0,
        'Completion time': 0,
        'Start time 1': 0,
        'priority': 0
    }
    special_dictionary = {
        'Process ID': 0,
        'Start time 1': -1,
        'End time 1': 0
    }
    all_processes_list = [one_process_dictionary.copy() for _ in range(processes_count)]
    special_list = [special_dictionary.copy() for _ in range(processes_count)]

    for i in range(processes_count):
        all_processes_list[i]['Process ID'] = i + 1
        all_processes_list[i]['Arrival time'] = arrival_times[i]
        all_processes_list[i]['Burst time'] = burst_times[i]
        all_processes_list[i]['priority'] = priority_numbers[i]

    all_processes_list.sort(key=lambda x: x['Arrival time'])

    for i in range(1, processes_count):
        if all_processes_list[0]['Arrival time'] > all_processes_list[i]['Arrival time']:
            all_processes_list[0], all_processes_list[i] = all_processes_list[i], all_processes_list[0]
        elif all_processes_list[0]['Arrival time'] == all_processes_list[i]['Arrival time']:
            if all_processes_list[0]['priority'] > all_processes_list[i]['priority']:
                all_processes_list[0], all_processes_list[i] = all_processes_list[i], all_processes_list[0]

    all_processes_list[0]['Start time 1'] = all_processes_list[0]['Arrival time']
    all_processes_list[0]['Completion time'] = all_processes_list[0]['Arrival time'] + all_processes_list[0]['Burst time']
    all_processes_list[0]['Turnaround time'] = all_processes_list[0]['Burst time']
    all_processes_list[0]['Waiting time'] = 0

    last_process_completion_time = all_processes_list[0]['Completion time']
    total_waiting_time = 0

    for i in range(1, processes_count):
        for j in range(i+1, processes_count):
            if last_process_completion_time >= all_processes_list[i]['Arrival time']:
                break
            elif last_process_completion_time >= all_processes_list[j]['Arrival time']:
                all_processes_list[i], all_processes_list[j] = all_processes_list[j], all_processes_list[i]
                break

        for j in range(i+1, processes_count):
            if (last_process_completion_time >= all_processes_list[j]['Arrival time'] and
                all_processes_list[i]['priority'] > all_processes_list[j]['priority']):
                all_processes_list[i], all_processes_list[j] = all_processes_list[j], all_processes_list[i]
        if last_process_completion_time < all_processes_list[i]['Arrival time']:
            all_processes_list[i]['Start time 1'] = all_processes_list[i]['Arrival time']
            all_processes_list[i]['Completion time'] = all_processes_list[i]['Arrival time'] + all_processes_list[i]['Burst time']
        else:
            all_processes_list[i]['Start time 1'] = last_process_completion_time
            all_processes_list[i]['Completion time'] = last_process_completion_time + all_processes_list[i]['Burst time']

        last_process_completion_time = all_processes_list[i]['Completion time']
        all_processes_list[i]['Turnaround time'] = all_processes_list[i]['Completion time'] - all_processes_list[i]['Arrival time']
        all_processes_list[i]['Waiting time'] = all_processes_list[i]['Turnaround time'] - all_processes_list[i]['Burst time']
        total_waiting_time += all_processes_list[i]['Waiting time']

    for i in range(processes_count):
        special_list[i]['Process ID'] = all_processes_list[i]['Process ID']
        special_list[i]['Start time 1'] = all_processes_list[i]['Arrival time'] + all_processes_list[i]['Waiting time']
        special_list[i]['End time 1'] = all_processes_list[i]['Completion time']

    special_list.sort(key=lambda x: x['Process ID'])
    avg_waiting_time = total_waiting_time / processes_count
    total_turnaround_time = sum([all_processes_list[i]['Turnaround time'] for i in range(processes_count)])
    avg_turnaround_time = total_turnaround_time / processes_count
    return avg_waiting_time, avg_turnaround_time, special_list

def SJF_Non_Preemptive(processes_count, arrival_times, burst_times):
    one_process_dictionary = {
        'Process ID': 0,
        'Arrival time': 0,
        'Burst time': 0,
        'Waiting time': 0,
        'Turnaround time': 0,
        'Completion time': 0
    }
    special_dictionary = {
        'Process ID': 0,
        'Start time 1': -1,
        'End time 1': 0
    }
    all_processes_list = [one_process_dictionary.copy() for _ in range(processes_count)]
    special_list = [special_dictionary.copy() for _ in range(processes_count)]

    for i in range(processes_count):
        all_processes_list[i]['Process ID'] = i + 1
        all_processes_list[i]['Arrival time'] = arrival_times[i]
        all_processes_list[i]['Burst time'] = burst_times[i]

    for i in range(1, processes_count):
        if all_processes_list[0]['Arrival time'] > all_processes_list[i]['Arrival time']:
            all_processes_list[0], all_processes_list[i] = all_processes_list[i], all_processes_list[0]
        elif all_processes_list[0]['Arrival time'] == all_processes_list[i]['Arrival time']:
            if all_processes_list[0]['Burst time'] > all_processes_list[i]['Burst time']:
                all_processes_list[0], all_processes_list[i] = all_processes_list[i], all_processes_list[0]

    all_processes_list[0]['Completion time'] = all_processes_list[0]['Arrival time'] + all_processes_list[0]['Burst time']
    all_processes_list[0]['Turnaround time'] = all_processes_list[0]['Burst time']
    all_processes_list[0]['Waiting time'] = 0

    last_process_completion_time = all_processes_list[0]['Completion time']
    total_waiting_time = 0
    i = 1
    while True:
        for j in range(i+1, processes_count):
            if last_process_completion_time >= all_processes_list[i]['Arrival time']:
                break
            elif last_process_completion_time >= all_processes_list[j]['Arrival time']:
                all_processes_list[i], all_processes_list[j] = all_processes_list[j], all_processes_list[i]
                break
        if all_processes_list[i]['Arrival time'] > last_process_completion_time:
            last_process_completion_time += 1
            continue
        for j in range(i+1, processes_count):
            if (last_process_completion_time >= all_processes_list[j]['Arrival time'] and
                (all_processes_list[i]['Burst time'] > all_processes_list[j]['Burst time'] or
                 (all_processes_list[i]['Burst time'] == all_processes_list[j]['Burst time'] and
                  all_processes_list[i]['Arrival time'] > all_processes_list[j]['Arrival time']))):
                all_processes_list[i], all_processes_list[j] = all_processes_list[j], all_processes_list[i]
        all_processes_list[i]['Completion time'] = last_process_completion_time + all_processes_list[i]['Burst time']
        last_process_completion_time = all_processes_list[i]['Completion time']
        all_processes_list[i]['Turnaround time'] = all_processes_list[i]['Completion time'] - all_processes_list[i]['Arrival time']
        all_processes_list[i]['Waiting time'] = all_processes_list[i]['Turnaround time'] - all_processes_list[i]['Burst time']
        total_waiting_time += all_processes_list[i]['Waiting time']
        if i == processes_count - 1:
            break
        i += 1

    for i in range(processes_count):
        special_list[i]['Process ID'] = all_processes_list[i]['Process ID']
        special_list[i]['Start time 1'] = all_processes_list[i]['Arrival time'] + all_processes_list[i]['Waiting time']
        special_list[i]['End time 1'] = all_processes_list[i]['Completion time']

    total_turnaround_time = sum([all_processes_list[i]['Turnaround time'] for i in range(processes_count)])
    avg_waiting_time = total_waiting_time / processes_count
    avg_turnaround_time = total_turnaround_time / processes_count
    special_list.sort(key=lambda x: x['Process ID'])
    return avg_waiting_time, avg_turnaround_time, special_list

def SJF_Preemptive(processes_count, arrival_times, burst_times):
    one_process_dictionary = {
        'Process ID': 0,
        'Arrival time': 0,
        'Burst time': 0,
        'Waiting time': 0,
        'Turnaround time': 0,
        'Completion time': 0
    }
    special_dictionary = {
        'Start time 1': -1,
        'End time 1': 0
    }
    all_process_list = [one_process_dictionary.copy() for _ in range(processes_count)]
    special_list = [special_dictionary.copy() for _ in range(processes_count)]
    remaining_time_list = []

    for i in range(processes_count):
        all_process_list[i]['Process ID'] = i + 1
        all_process_list[i]['Arrival time'] = arrival_times[i]
        all_process_list[i]['Burst time'] = burst_times[i]
        remaining_time_list.append(burst_times[i])

    running_process_index = 0
    for i in range(processes_count):
        if all_process_list[running_process_index]['Arrival time'] > all_process_list[i]['Arrival time']:
            running_process_index = i
        elif all_process_list[running_process_index]['Arrival time'] == all_process_list[i]['Arrival time']:
            if all_process_list[running_process_index]['Burst time'] > all_process_list[i]['Burst time']:
                running_process_index = i
    min_arrival_time = all_process_list[running_process_index]['Arrival time']
    special_list[running_process_index]['Start time 1'] = min_arrival_time
    t = min_arrival_time

    while True:
        remaining_time_list[running_process_index] -= 1
        previous_running_index = running_process_index
        escape = True
        skip = True
        t += 1
        for h in range(processes_count):
            if all_process_list[h]['Arrival time'] <= t and remaining_time_list[h] > 0:
                skip = False
                break
        if remaining_time_list[running_process_index] <= 0:
            for k in range(processes_count):
                if remaining_time_list[k] > 0:
                    escape = False
                    if all_process_list[k]['Arrival time'] <= t:
                        running_process_index = k
                        break
            if escape:
                break
        if skip:
            continue
        for j in range(processes_count):
            if (all_process_list[j]['Arrival time'] <= t and remaining_time_list[j] > 0):
                if remaining_time_list[j] < remaining_time_list[running_process_index]:
                    running_process_index = j
                elif (remaining_time_list[j] == remaining_time_list[running_process_index] and
                      all_process_list[j]['Arrival time'] < all_process_list[running_process_index]['Arrival time']):
                    running_process_index = j
        if previous_running_index != running_process_index:
            if special_list[running_process_index]['Start time 1'] == -1:
                special_list[running_process_index]['Start time 1'] = t
            else:
                special_list[running_process_index]['Start time ' + str(int((len(special_list[running_process_index]) / 2) + 1))] = t
        if previous_running_index != running_process_index:
            all_process_list[previous_running_index]['Completion time'] = t + remaining_time_list[previous_running_index]
            if remaining_time_list[previous_running_index] > 0:
                if special_list[previous_running_index]['End time 1'] == 0:
                    special_list[previous_running_index]['End time 1'] = t
                else:
                    special_list[previous_running_index]['End time ' + str((floor(len(special_list[previous_running_index]) / 2) + 1))] = t
            else:
                if special_list[previous_running_index]['End time 1'] == 0:
                    special_list[previous_running_index]['End time 1'] = t + remaining_time_list[previous_running_index]
                else:
                    special_list[previous_running_index]['End time ' + str((floor(len(special_list[previous_running_index]) / 2) + 1))] = t + remaining_time_list[previous_running_index]
    all_process_list[running_process_index]['Completion time'] = t
    if special_list[running_process_index]['End time 1'] == 0:
        special_list[running_process_index]['End time 1'] = t
    else:
        special_list[running_process_index]['End time ' + str((floor(len(special_list[running_process_index]) / 2) + 1))] = t

    total_waiting_time = 0
    total_turnaround_time = 0
    for proc in all_process_list:
        proc['Turnaround time'] = proc['Completion time'] - proc['Arrival time']
        proc['Waiting time'] = proc['Turnaround time'] - proc['Burst time']
        total_waiting_time += proc['Waiting time']
        total_turnaround_time += proc['Turnaround time']
    for i in range(processes_count):
        special_list[i]['Process ID'] = all_process_list[i]['Process ID']

    avg_waiting_time = total_waiting_time / processes_count
    avg_turnaround_time = total_turnaround_time / processes_count
    return avg_waiting_time, avg_turnaround_time, special_list

def RoundRobin(processes_count, arrival_times, burst_times, quantum):
    n = processes_count
    # Copy burst times so we can decrement remaining time.
    remaining = burst_times[:]
    finish_time = [0] * n
    waiting_time = [0] * n
    turnaround_time = [0] * n
    # Start at the minimum arrival time.
    time = min(arrival_times)
    # Execution log to capture each time slice (process index, start, end)
    execution_log = []
    # Ready queue holds process indices.
    queue = []
    # Initially enqueue all processes that have already arrived.
    for i in range(n):
        if arrival_times[i] <= time:
            queue.append(i)
    # Process until no process remains.
    while queue:
        i = queue.pop(0)
        start_time = time
        exec_time = min(quantum, remaining[i])
        time += exec_time
        remaining[i] -= exec_time
        execution_log.append((i, start_time, time))
        # Enqueue any processes that arrive during this time slice.
        for j in range(n):
            if remaining[j] > 0 and arrival_times[j] > start_time and arrival_times[j] <= time:
                if j not in queue:
                    queue.append(j)
        # If the process still has remaining time, add it back.
        if remaining[i] > 0:
            queue.append(i)
        else:
            finish_time[i] = time
        # If the queue becomes empty but processes remain, jump time.
        if not queue and any(r > 0 for r in remaining):
            next_arrival = min(arrival_times[j] for j in range(n) if remaining[j] > 0)
            time = next_arrival
            for j in range(n):
                if remaining[j] > 0 and arrival_times[j] <= time and j not in queue:
                    queue.append(j)
    # Calculate turnaround and waiting times.
    for i in range(n):
        turnaround_time[i] = finish_time[i] - arrival_times[i]
        waiting_time[i] = turnaround_time[i] - burst_times[i]
    avg_waiting_time = sum(waiting_time) / n
    avg_turnaround_time = sum(turnaround_time) / n
    # Build special_list for Gantt chart display.
    special_list = []
    for i in range(n):
        slices = [(s, e) for (proc, s, e) in execution_log if proc == i]
        d = {'Process ID': i + 1}
        for idx, (s, e) in enumerate(slices):
            d[f'Start time {idx+1}'] = s
            d[f'End time {idx+1}'] = e
        special_list.append(d)
    special_list.sort(key=lambda x: x['Process ID'])
    return avg_waiting_time, avg_turnaround_time, special_list
