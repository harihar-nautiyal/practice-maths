import time
import sys
import os
import json

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.layout import Layout
    from rich.live import Live
    from rich.align import Align
    from rich.table import Table
    from rich import box
except ImportError:
    print("Error: Library 'rich' not found.")
    print("Please run: pip install rich")
    sys.exit()

# --- Cross-Platform Non-Blocking Input Handler ---
class InputListener:
    def __init__(self):
        self.is_windows = sys.platform == 'win32'
        if not self.is_windows:
            import tty
            import termios
            import select
            self.tty = tty
            self.termios = termios
            self.select = select

    def __enter__(self):
        if not self.is_windows:
            self.fd = sys.stdin.fileno()
            self.old_settings = self.termios.tcgetattr(self.fd)
            self.tty.setcbreak(self.fd)
        return self

    def __exit__(self, type, value, traceback):
        if not self.is_windows:
            self.termios.tcsetattr(self.fd, self.termios.TCSADRAIN, self.old_settings)

    def get_key(self):
        if self.is_windows:
            import msvcrt
            if msvcrt.kbhit():
                return msvcrt.getwch().upper()
        else:
            dr, dw, de = self.select.select([sys.stdin], [], [], 0)
            if dr:
                return sys.stdin.read(1).upper()
        return None


console = Console()


class MathApp:
    def __init__(self, data=None):
        self.questions = data if data else []
        self.score = 0
        self.results = []

    def load_from_file(self, filename="questions.json"):
        if os.path.exists(filename):
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    self.questions = json.load(f)
                return True
            except Exception as e:
                console.print(f"[red]Error loading JSON: {e}[/red]")
        else:
            console.print(f"[yellow]questions.json not found. Starting with empty dataset.[/yellow]")
        return False

    def render_layout(self, question, time_left, total_time, current_input):
        percent = (time_left / total_time) * 100
        bar_color = "green" if percent > 50 else ("yellow" if percent > 20 else "red")

        timer_text = f"[{bar_color}]Time Remaining: {time_left:.1f}s[/{bar_color}]"
        filled_blocks = int((time_left / total_time) * 40)
        progress_bar = f"[{bar_color}]{'█' * filled_blocks}{'░' * (40 - filled_blocks)}[/{bar_color}]"

        opt_text = "\n"
        for k, v in question['options'].items():
            opt_text += f"  [bold cyan]{k})[/bold cyan] {v}\n"

        q_panel = Panel(
            f"[bold white]{question['question']}[/bold white]\n{opt_text}",
            title=f"[magenta]{question['chapter']}[/magenta] - {question['topic']}",
            border_style="blue",
            box=box.ROUNDED,
            padding=(1, 2)
        )

        footer = Panel(
            Align.center(f"{timer_text}\n{progress_bar}\n\n[dim]A, B, C, D: Answer | P: Pause | J: Jump | Q: Quit[/dim]"),
            border_style=bar_color,
            box=box.HEAVY
        )

        layout = Layout()
        layout.split_column(
            Layout(q_panel, ratio=3),
            Layout(footer, ratio=1)
        )
        return layout

    def run(self):
        if not self.questions:
            console.print("[red]No questions loaded. Exiting.[/red]")
            return

        console.clear()
        console.print(Panel("[bold cyan]NCERT MATH QUIZ[/bold cyan]\nEngine Loaded Successfully.\nPress Enter to Start...", box=box.DOUBLE))
        input()

        i = 0
        while i < len(self.questions):
            q = self.questions[i]
            result = self.ask_question_realtime(q, i + 1, len(self.questions))
            
            if result.get("action") == "jump":
                target = result.get("target_index")
                if target is not None:
                    i = target
                    continue

            self.results.append(result)

            console.clear()
            if result['correct']:
                console.print(Panel(f"[bold green]CORRECT![/bold green]\n\n{q.get('explanation', 'Good job!')}", style="green"))
            elif result['status'] == "Timeout":
                console.print(Panel(f"[bold red]TIME UP![/bold red]\nAnswer was: {q['answer']}\n\n{q.get('explanation', '')}", style="red"))
            else:
                console.print(Panel(f"[bold red]WRONG![/bold red]\nYou pressed: {result['key_pressed']}\nAnswer was: {q['answer']}\n\n{q.get('explanation', '')}", style="red"))

            time.sleep(2.5)
            i += 1

        self.show_score()

    def ask_question_realtime(self, q, index):
        time_limit = q['time_limit']
        start_time = time.time()

        with InputListener() as listener:
            with Live(refresh_per_second=10) as live:
                while True:
                    elapsed = time.time() - start_time
                    remaining = time_limit - elapsed

                    if remaining <= 0:
                        return {
                            "id": index,
                            "status": "Timeout",
                            "correct": False,
                            "time": time_limit,
                            "chapter": q['chapter'],
                            "key_pressed": None
                        }

                    key = listener.get_key()
                    if key in ['A', 'B', 'C', 'D']:
                        is_correct = (key == q['answer'])
                        if is_correct:
                            self.score += 1
                        return {
                            "id": index,
                            "status": "Correct" if is_correct else "Wrong",
                            "correct": is_correct,
                            "time": round(elapsed, 2),
                            "chapter": q['chapter'],
                            "key_pressed": key
                        }
                    elif key == 'Q':
                        console.clear()
                        console.print("[red]Quiz Aborted.[/red]")
                        sys.exit()

                    live.update(self.render_layout(q, remaining, time_limit, key))
                    time.sleep(0.05)

    def show_score(self):
        console.clear()
        total = len(self.questions)
        percent = (self.score / total) * 100 if total > 0 else 0

        table = Table(title="Quiz Results", box=box.ROUNDED)
        table.add_column("Ch", style="cyan")
        table.add_column("Result", justify="center")
        table.add_column("Time", justify="right")

        for r in self.results:
            if r['correct']:
                res_str = "[green]Correct[/green]"
            elif r['status'] == "Timeout":
                res_str = "[yellow]Timeout[/yellow]"
            else:
                res_str = "[red]Wrong[/red]"

            table.add_row(
                r['chapter'][:3],
                res_str,
                f"{r['time']}s"
            )

        console.print(Panel(f"[bold]Final Score: {self.score}/{len(self.questions)} ({percent:.1f}%)[/bold]", border_style="yellow"))
        console.print(table)


if __name__ == "__main__":
    app = MathApp()
    app.load_from_file("questions.json")
    app.run()
