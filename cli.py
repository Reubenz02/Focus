import time
import json
import os
from datetime import datetime
from rich.console import Console
from rich.progress import Progress, BarColumn, TextColumn, TimeRemainingColumn


console = Console()
DATA_FILE="data.json"

def save_session(task_name,minutes):
    session = []
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            try:
                session=json.load(f)
            except json.JSONDecodeError:
                session=[]

    session.append({
        "task name": task_name,
        "minutes": minutes,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M")
})
    with open(DATA_FILE, 'w') as f:
        json.dump(session, f, indent=4)

def run_timer(minutes, task_name):
    total_seconds = int(minutes * 60)
    console.print(f"\n[bold green]Starting timer for task: {task_name} ({minutes} min)\n")

    with Progress(
        TextColumn("[bold cyan]{task.description}"),
        BarColumn(bar_width=40),
        "[progress.percentage]{task.percentage:>3.0f}%",
        TimeRemainingColumn()
    ) as progress:

        timer_task=progress.add_task("Focusing....", total=total_seconds)

        while not progress.finished:
            time.sleep(1)
            progress.update(timer_task, advance=1)

    console.print(f"\n[bold yellow]Time's up! Great job on completing the task.[/bold yellow] \a")
    save_session(task_name, minutes)
    console.print(f"[dim]Session saved to data.json[/dim]")

if __name__=="__main__":
    console.print("[bold blue]WELCOME TO COZY FOCUS[/bold blue]")
    task=input("What are you working on?")
    mins=float(input("How many minutes will you focus on this task?"))
    run_timer(mins, task)





