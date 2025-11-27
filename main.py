import sys
import os
import shlex
from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel
from rich.markdown import Markdown
from rich.table import Table
from src.chatbot import ChatManager

console = Console()

def main():
    console.print(Panel.fit("Welcome to the Gemini Chatbot (CLI)", style="bold blue"))
    
    try:
        chat_manager = ChatManager()
    except ValueError as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        return

    while True:
        console.print("\n[bold green]Main Menu:[/bold green]")
        console.print("1. New Chat")
        console.print("2. Load Chat")
        console.print("3. Delete Chat")
        console.print("4. Exit")
        
        choice = Prompt.ask("Choose an option", choices=["1", "2", "3", "4"], default="1")

        if choice == "1":
            start_new_chat(chat_manager)
        elif choice == "2":
            load_chat(chat_manager)
        elif choice == "3":
            delete_chat(chat_manager)
        elif choice == "4":
            console.print("Goodbye!")
            sys.exit()

def start_new_chat(chat_manager):
    title = Prompt.ask("Enter chat title", default="New Chat")
    chat_manager.start_new_session(title)
    
    # Dynamic Model Selection
    available_models = chat_manager.get_available_models()
    if not available_models:
        available_models = ["gemini-1.5-flash"] # Fallback
    
    # Default to gemini-1.5-flash if available
    default_model = "gemini-1.5-flash" if "gemini-1.5-flash" in available_models else available_models[0]
    
    console.print(f"[dim]Available models: {', '.join(available_models)}[/dim]")
    chat_model = Prompt.ask("Enter chat model", choices=available_models, default=default_model)
    
    chat_manager.set_model(chat_model)
    run_chat(chat_manager)

def load_chat(chat_manager):
    sessions = chat_manager.list_sessions()
    if not sessions:
        console.print("[yellow]No previous sessions found.[/yellow]")
        return
    
    print_sessions(sessions)
    
    session_id = Prompt.ask("Enter Session ID to load")
    try:
        chat_manager.load_session(int(session_id))
        replay_history(chat_manager, int(session_id))
        run_chat(chat_manager)
    except Exception as e:
        console.print(f"[red]Error loading session: {e}[/red]")

def delete_chat(chat_manager):
    sessions = chat_manager.list_sessions()
    if not sessions:
        console.print("[yellow]No previous sessions found.[/yellow]")
        return

    print_sessions(sessions)
    
    session_id = Prompt.ask("Enter Session ID to delete")
    if Prompt.ask(f"Are you sure you want to delete session {session_id}?", choices=["y", "n"], default="n") == "y":
        try:
            chat_manager.delete_session(int(session_id))
            console.print(f"[green]Session {session_id} deleted.[/green]")
        except Exception as e:
            console.print(f"[red]Error deleting session: {e}[/red]")

def print_sessions(sessions):
    table = Table(title="Available Sessions")
    table.add_column("ID", style="cyan", no_wrap=True)
    table.add_column("Title", style="magenta")
    table.add_column("Created At", style="green")

    for s in sessions:
        table.add_row(str(s['id']), s['title'], s['created_at'])
    
    console.print(table)

def replay_history(chat_manager, session_id):
    history = chat_manager.storage.get_history(session_id)
    for msg in history:
        role = "You" if msg['role'] == "user" else "AI"
        style = "green" if role == "You" else "blue"
        console.print(f"\n[bold {style}]{role}:[/bold {style}]")
        console.print(Markdown(msg['parts'][0]))

def run_chat(chat_manager):
    console.print("\n[bold]Chat started.[/bold]")
    console.print("[dim]Commands: /attach <path>, /clear, /model <name>, /exit[/dim]")
    
    pending_attachment = None

    while True:
        prompt_text = "\n[bold green]You[/bold green]"
        if pending_attachment:
            prompt_text += f" [dim](Attachment: {os.path.basename(pending_attachment)})[/dim]"
        
        user_input = Prompt.ask(prompt_text)
        
        if not user_input.strip():
            continue

        # Command Handling
        if user_input.startswith("/"):
            parts = shlex.split(user_input)
            command = parts[0].lower()
            
            if command in ['/exit', '/quit']:
                break
            
            elif command == '/clear':
                chat_manager.clear_current_session()
                console.print("[yellow]Chat history cleared.[/yellow]")
                continue
            
            elif command == '/attach':
                if len(parts) > 1:
                    file_path = parts[1]
                    if os.path.exists(file_path):
                        pending_attachment = file_path
                        console.print(f"[green]File attached: {file_path}[/green]")
                    else:
                        console.print(f"[red]File not found: {file_path}[/red]")
                else:
                    console.print("[red]Usage: /attach <file_path>[/red]")
                continue
            
            elif command == '/model':
                if len(parts) > 1:
                    model_name = parts[1]
                    try:
                        chat_manager.set_model(model_name)
                        console.print(f"[green]Switched to model: {model_name}[/green]")
                    except Exception as e:
                        console.print(f"[red]Error switching model: {e}[/red]")
                else:
                    console.print("[red]Usage: /model <model_name>[/red]")
                continue
            
            elif command == '/help':
                 console.print("[dim]Commands: /attach <path>, /clear, /model <name>, /exit[/dim]")
                 continue

        # Send Message
        with console.status("[bold green]Thinking...[/bold green]"):
            try:
                response = chat_manager.send_message(user_input, pending_attachment)
                console.print("\n[bold blue]AI:[/bold blue]")
                console.print(Markdown(response))
                
                # Clear attachment after sending
                pending_attachment = None
                
            except Exception as e:
                console.print(f"[bold red]Error:[/bold red] {e}")

if __name__ == "__main__":
    main()
